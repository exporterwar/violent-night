"""Seeded Monte Carlo diagnostics using canonical Stake SDK reels.

The simulator mirrors independent per-reel stops, forced-Scatter feature entry
boards for Bonus Buys, and strip-backed tumble refills. It remains diagnostic:
provisional paytable/reels and weighted book/LUT optimization mean this is not
RTP certification.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass
from enum import Enum
from collections.abc import Mapping, Sequence

from .bonus import detect_bonus_trigger, enter_bonus
from .bonus_features import BonusConnectionTracker, start_bonus_features
from .bonus_round import settle_bonus_spin
from .cascade import resolve_cascades
from .paid_modes import (
    advance_super_spin_multiplier,
    should_continue_super_spin,
    start_bonus_buy,
    start_super_free_spins,
    start_super_spin,
)
from .rng import ReelStripSampler
from .rules import DEFAULT_RULES, Rules
from .settlement import PaidMode, mode_wager, settle_win


class SimulationMode(str, Enum):
    BASE = "base"
    BONUS_BUY = "bonus_buy"
    SUPER_FREE_SPINS = "super_free_spins"
    SUPER_SPIN_1 = "super_spin_1"
    SUPER_SPIN_2 = "super_spin_2"


BONUS_BUY_ENTRY_SCATTER_WEIGHTS = {4: 1, 5: 2, 6: 3, 7: 4}
SUPER_FREE_SPINS_ENTRY_SCATTER_WEIGHTS = {4: 1}


@dataclass(frozen=True, slots=True)
class ModeSimulationReport:
    mode: str
    reel_sets_used: str
    simulation_method: str
    seed: int
    rounds: int
    wager_per_round_x: float
    total_wager_x: float
    total_return_x: float
    observed_rtp: float
    observed_rtp_percent: float
    standard_error_rtp: float
    ci95_low: float
    ci95_high: float
    ci95_low_percent: float
    ci95_high_percent: float
    hit_frequency: float
    sample_variance_return_x2: float
    average_return_per_round_x: float
    minimum_round_win_x: float
    p01_round_win_x: float
    p05_round_win_x: float
    p10_round_win_x: float
    p25_round_win_x: float
    p50_round_win_x: float
    p75_round_win_x: float
    p90_round_win_x: float
    p95_round_win_x: float
    p99_round_win_x: float
    target_return_per_round_x: float
    fraction_return_below_cost: float
    fraction_return_at_or_below_target: float
    maximum_round_win_x: float
    max_win_cap_hits: int
    bonus_rounds_triggered: int
    bonus_spins_played: int
    super_spin_spins_played: int
    base_game_return_x: float
    free_spin_return_x: float
    feature_entry_board_return_x: float
    average_cascades_per_round: float


def _new_spin(
    rng: random.Random,
    reel_set: str,
    rules: Rules,
    reel_strips: Mapping[str, Sequence[Sequence[str]]] | None = None,
):
    sampler = (
        ReelStripSampler.from_repository(rng, reel_set, rules)
        if reel_strips is None
        else ReelStripSampler(rng, reel_strips[reel_set], rules)
    )
    return sampler, sampler.draw_grid()


def _weighted_value(rng: random.Random, weights: dict[int, int]) -> int:
    total_weight = sum(weights.values())
    roll = rng.uniform(0, total_weight)
    cumulative = 0
    for value, weight in weights.items():
        cumulative += weight
        if cumulative >= roll:
            return value
    return next(reversed(weights))


def _run_feature_entry_board(
    rng: random.Random,
    scatter_weights: dict[int, int],
    wager_x: float,
    mode: PaidMode,
    rules: Rules,
    reel_strips: Mapping[str, Sequence[Sequence[str]]] | None = None,
) -> tuple[float, int, int]:
    """Run the SDK's forced-Scatter BR0 entry board and settle its cluster wins."""
    requested_scatters = _weighted_value(rng, scatter_weights)
    sampler = (
        ReelStripSampler.from_repository(rng, "BR0", rules)
        if reel_strips is None
        else ReelStripSampler(rng, reel_strips["BR0"], rules)
    )
    board = sampler.draw_forced_scatter_grid(requested_scatters)
    result = resolve_cascades(
        board,
        rules=rules,
        draw_symbols_for_column=sampler.refill_symbols_for_column,
        payout_cap_x=rules.max_win_x,
    )
    if result.unique_scatter_count < 4:
        raise RuntimeError("forced Bonus Buy entry board failed the 4-Scatter trigger")
    settlement = settle_win(mode, result.total_payout_x, wager_x, rules=rules)
    return settlement.awarded_win_x, len(result.steps), requested_scatters


def _run_bonus(
    state, feature, rng, wager_x, previous_win, mode, rules, reel_strips=None
):
    total_win = previous_win
    spins_played = 0
    cascades_played = 0
    while state.active:
        sampler, board = _new_spin(rng, "FR0", rules, reel_strips)
        tracker = BonusConnectionTracker(
            feature,
            payout_cap_x=max(0.0, rules.max_win_x - total_win),
        )
        result = resolve_cascades(
            board,
            rules=rules,
            free_spin=True,
            draw_symbols_for_column=sampler.refill_symbols_for_column,
            settle_wins=tracker.settle_step,
        )
        settled = settle_bonus_spin(
            state, feature, result, wager_x,
            previous_round_win_x=total_win,
            paid_mode=mode, rules=rules,
            pre_settled=(tracker.total_adjusted_payout_x, tracker.feature),
        )
        total_win += settled.settlement.awarded_win_x
        cascades_played += len(result.steps)
        spins_played += 1
        state, feature = settled.bonus, settled.features
        if total_win >= rules.max_win_x:
            break
    return total_win - previous_win, spins_played, cascades_played


def _run_super_spin(entry, mode, wager_x, rng, rules, reel_strips=None):
    """Run the retained historical Super Spin diagnostic on BR0 strips."""
    multiplier = entry.starting_multiplier
    cumulative_win = 0.0
    spins_played = 0
    cascades_played = 0

    while cumulative_win < rules.max_win_x:
        sampler, board = _new_spin(rng, "BR0", rules, reel_strips)
        result = resolve_cascades(
            board,
            rules=rules,
            draw_symbols_for_column=sampler.refill_symbols_for_column,
            payout_cap_x=max(0.0, rules.max_win_x - cumulative_win) / multiplier,
        )
        won_connection = bool(result.steps)
        settled = settle_win(
            mode, result.total_payout_x, wager_x,
            multiplier=multiplier,
            previous_round_win_x=cumulative_win,
            rules=rules,
        )
        cumulative_win += settled.awarded_win_x
        spins_played += 1
        cascades_played += len(result.steps)

        if not should_continue_super_spin(won_connection, cumulative_win, rules):
            break
        multiplier = advance_super_spin_multiplier(multiplier, won_connection, rules)

    return cumulative_win, spins_played, cascades_played


def _quantile(sorted_values: list[float], probability: float) -> float:
    if not sorted_values:
        return 0.0
    position = (len(sorted_values) - 1) * probability
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return sorted_values[lower]
    fraction = position - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def simulate_paid_mode(
    mode: SimulationMode | str,
    rounds: int,
    seed: int,
    rules: Rules = DEFAULT_RULES,
    super_spin_1_cost_x: float | None = None,
    super_spin_2_cost_x: float | None = None,
    reel_strips: Mapping[str, Sequence[Sequence[str]]] | None = None,
) -> ModeSimulationReport:
    """Simulate independent paid rounds using the pinned SDK reel mechanics."""
    mode = SimulationMode(mode)
    if rounds < 1:
        raise ValueError("rounds must be positive")
    paid_mode = PaidMode(mode.value)
    wager = mode_wager(
        paid_mode, rules,
        super_spin_1_cost_x=super_spin_1_cost_x,
        super_spin_2_cost_x=super_spin_2_cost_x,
    )
    rng = random.Random(seed)
    returns: list[float] = []
    bonus_triggers = bonus_spins = super_spin_spins = cascade_total = cap_hits = 0
    base_game_return = free_spin_return = feature_entry_board_return = 0.0

    for _ in range(rounds):
        round_win = 0.0
        if mode is SimulationMode.BONUS_BUY:
            entry = start_bonus_buy(rules)
            state, feature = entry.bonus, entry.features
            entry_win, entry_cascades, _ = _run_feature_entry_board(
                rng, BONUS_BUY_ENTRY_SCATTER_WEIGHTS, wager, paid_mode, rules, reel_strips
            )
            round_win = entry_win
            base_game_return += entry_win
            feature_entry_board_return += entry_win
            cascade_total += entry_cascades
            bonus_triggers += 1
            if round_win < rules.max_win_x:
                earned, played, cascades = _run_bonus(
                    state, feature, rng, wager, round_win, paid_mode, rules, reel_strips
                )
                round_win += earned
                free_spin_return += earned
                bonus_spins += played
                cascade_total += cascades

        elif mode is SimulationMode.SUPER_FREE_SPINS:
            entry = start_super_free_spins(rules)
            state, feature = entry.bonus, entry.features
            entry_win, entry_cascades, _ = _run_feature_entry_board(
                rng, SUPER_FREE_SPINS_ENTRY_SCATTER_WEIGHTS, wager, paid_mode, rules, reel_strips
            )
            round_win = entry_win
            base_game_return += entry_win
            feature_entry_board_return += entry_win
            cascade_total += entry_cascades
            bonus_triggers += 1
            if round_win < rules.max_win_x:
                earned, played, cascades = _run_bonus(
                    state, feature, rng, wager, round_win, paid_mode, rules, reel_strips
                )
                round_win += earned
                free_spin_return += earned
                bonus_spins += played
                cascade_total += cascades

        elif mode in (SimulationMode.SUPER_SPIN_1, SimulationMode.SUPER_SPIN_2):
            entry = start_super_spin(
                paid_mode, super_spin_1_cost_x, super_spin_2_cost_x, rules
            )
            round_win, played, cascades = _run_super_spin(
                entry, paid_mode, wager, rng, rules, reel_strips
            )
            base_game_return += round_win
            super_spin_spins += played
            cascade_total += cascades

        else:
            sampler, board = _new_spin(rng, "BR0", rules, reel_strips)
            result = resolve_cascades(
                board,
                rules=rules,
                draw_symbols_for_column=sampler.refill_symbols_for_column,
                payout_cap_x=rules.max_win_x,
            )
            settled = settle_win(paid_mode, result.total_payout_x, wager, rules=rules)
            round_win = settled.awarded_win_x
            base_game_return += round_win
            cascade_total += len(result.steps)
            trigger = detect_bonus_trigger(result.unique_scatter_count)
            if trigger.triggered and round_win < rules.max_win_x:
                state = enter_bonus(trigger)
                feature = start_bonus_features("natural_bonus")
                earned, played, cascades = _run_bonus(
                    state, feature, rng, wager, round_win, paid_mode, rules, reel_strips
                )
                round_win += earned
                free_spin_return += earned
                bonus_spins += played
                cascade_total += cascades
                bonus_triggers += 1

        returns.append(min(round_win, float(rules.max_win_x)))
        if round_win >= rules.max_win_x:
            cap_hits += 1

    mean = sum(returns) / rounds
    sorted_returns = sorted(returns)
    target_return = wager * rules.target_rtp
    variance = (
        sum((value - mean) ** 2 for value in returns) / (rounds - 1)
        if rounds > 1 else 0.0
    )
    se_return = math.sqrt(variance / rounds)
    total_wager = wager * rounds
    rtp = mean / wager
    se_rtp = se_return / wager
    ci_low = max(0.0, rtp - 1.96 * se_rtp)
    ci_high = rtp + 1.96 * se_rtp
    reel_sets = "BR0+FR0" if mode in (
        SimulationMode.BASE, SimulationMode.BONUS_BUY, SimulationMode.SUPER_FREE_SPINS
    ) else "BR0"
    return ModeSimulationReport(
        mode=mode.value,
        reel_sets_used=reel_sets,
        simulation_method=(
            "SDK reel stops + forced-Scatter feature entry + strip-backed tumble refill"
        ),
        seed=seed, rounds=rounds,
        wager_per_round_x=wager, total_wager_x=total_wager,
        total_return_x=sum(returns), observed_rtp=rtp,
        observed_rtp_percent=rtp * 100.0,
        standard_error_rtp=se_rtp,
        ci95_low=ci_low, ci95_high=ci_high,
        ci95_low_percent=ci_low * 100.0,
        ci95_high_percent=ci_high * 100.0,
        hit_frequency=sum(value > 0 for value in returns) / rounds,
        sample_variance_return_x2=variance,
        average_return_per_round_x=mean,
        minimum_round_win_x=sorted_returns[0],
        p01_round_win_x=_quantile(sorted_returns, 0.01),
        p05_round_win_x=_quantile(sorted_returns, 0.05),
        p10_round_win_x=_quantile(sorted_returns, 0.10),
        p25_round_win_x=_quantile(sorted_returns, 0.25),
        p50_round_win_x=_quantile(sorted_returns, 0.50),
        p75_round_win_x=_quantile(sorted_returns, 0.75),
        p90_round_win_x=_quantile(sorted_returns, 0.90),
        p95_round_win_x=_quantile(sorted_returns, 0.95),
        p99_round_win_x=_quantile(sorted_returns, 0.99),
        target_return_per_round_x=target_return,
        fraction_return_below_cost=sum(value < wager for value in returns) / rounds,
        fraction_return_at_or_below_target=sum(value <= target_return for value in returns) / rounds,
        maximum_round_win_x=max(returns, default=0.0),
        max_win_cap_hits=cap_hits,
        bonus_rounds_triggered=bonus_triggers,
        bonus_spins_played=bonus_spins,
        super_spin_spins_played=super_spin_spins,
        base_game_return_x=base_game_return,
        free_spin_return_x=free_spin_return,
        feature_entry_board_return_x=feature_entry_board_return,
        average_cascades_per_round=cascade_total / rounds,
    )


def simulate_base_game(spins: int, seed: int, rules: Rules = DEFAULT_RULES) -> ModeSimulationReport:
    """Backward-compatible base-mode entry point."""
    return simulate_paid_mode(SimulationMode.BASE, spins, seed, rules)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run seeded VIOLENT NIGHT paid-mode simulations")
    parser.add_argument("--mode", choices=[item.value for item in SimulationMode], default="base")
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--super-spin-1-cost", type=float)
    parser.add_argument("--super-spin-2-cost", type=float)
    args = parser.parse_args()
    report = simulate_paid_mode(
        args.mode, args.rounds, args.seed,
        super_spin_1_cost_x=args.super_spin_1_cost,
        super_spin_2_cost_x=args.super_spin_2_cost,
    )
    print(json.dumps(asdict(report), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
