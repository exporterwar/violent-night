"""Independent exact-integer audit for Stake Engine lookup tables and books.

This module does not generate math or change probabilities. It verifies that
published integer LUT weights and payouts align with the corresponding book
rows, then calculates the exact weighted RTP for one paid mode.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Iterable, TextIO


UINT64_MAX = (1 << 64) - 1
RTP_MIN = Decimal("0.960")
RTP_MAX = Decimal("0.967")


@dataclass(frozen=True, slots=True)
class LutRow:
    simulation_id: int
    weight: int
    payout_hundredths: int


@dataclass(frozen=True, slots=True)
class BookRow:
    simulation_id: int
    payout_hundredths: int


@dataclass(frozen=True, slots=True)
class ExactRtpAudit:
    mode_cost: int
    row_count: int
    total_weight: int
    weighted_payout_sum: int
    expected_payout_base_bet: Fraction
    rtp: Fraction
    exact_96_5_percent: bool
    within_stake_rtp_band: bool
    zero_weight_rows: int
    zero_payout_weight: int
    positive_payout_weight: int

    def to_dict(self) -> dict:
        from fractions import Fraction

        return {
            "mode_cost": self.mode_cost,
            "row_count": self.row_count,
            "total_weight": self.total_weight,
            "weighted_payout_sum_hundredths_times_weight": self.weighted_payout_sum,
            "expected_payout_base_bet": str(self.expected_payout_base),
            "rtp_fraction": str(self.rtp),
            "rtp_percent": float(self.rtp * 100),
            "exact_96_5_percent": self.exact_96_5_percent,
            "within_stake_rtp_band_96_0_to_96_7_percent": self.within_stake_rtp_band,
            "zero_weight_rows": self.zero_weight_rows,
            "zero_payout_weight": self.zero_payout_weight,
            "positive_payout_weight": self.positive_payout_weight,
            "integer_target_lhs": 2 * self.weighted_payout_sum,
            "integer_target_rhs": 193 * self.mode_cost * self.total_weight,
        }


def _parse_uint(value: str, field: str) -> int:
    if not re.fullmatch(r"[0-9]+", value):
        raise ValueError(f"{field} must be an unsigned base-10 integer: {value!r}")
    parsed = int(value)
    if parsed > UINT64_MAX:
        raise ValueError(f"{field} exceeds uint64: {parsed}")
    return parsed


def read_lut_csv(path: str | Path) -> tuple[LutRow, ...]:
    rows: list[LutRow] = []
    seen_ids: set[int] = set()
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        for line_number, values in enumerate(csv.reader(handle), start=1):
            if not values:
                continue
            if len(values) != 3:
                raise ValueError(f"LUT line {line_number} must contain exactly 3 columns")
            simulation_id = _parse_uint(values[0].strip(), f"LUT line {line_number} simulation id")
            weight = _parse_uint(values[1].strip(), f"LUT line {line_number} weight")
            payout = _parse_uint(values[2].strip(), f"LUT line {line_number} payout")
            if simulation_id in seen_ids:
                raise ValueError(f"duplicate simulation id in LUT: {simulation_id}")
            seen_ids.add(simulation_id)
            if payout % 10 != 0:
                raise ValueError(
                    f"LUT line {line_number} payout must be a 0.10x increment in hundredths"
                )
            rows.append(LutRow(simulation_id, weight, payout))
    if not rows:
        raise ValueError("LUT contains no outcome rows")
    total_weight = sum(row.weight for row in rows)
    if total_weight <= 0:
        raise ValueError("LUT total weight must be greater than zero")
    if total_weight > UINT64_MAX:
        raise ValueError("LUT total weight exceeds uint64")
    return tuple(rows)


def _iter_book_lines(path: Path) -> Iterable[str]:
    suffix = path.name.lower()
    if suffix.endswith((".jsonl.zst", ".jsonl.zstd")):
        try:
            import zstandard
        except ImportError as exc:
            raise RuntimeError(
                "Reading compressed Stake books requires the zstandard package"
            ) from exc
        with path.open("rb") as raw:
            with zstandard.ZstdDecompressor().stream_reader(raw) as reader:
                import io
                text_stream = io.TextIOWrapper(reader, encoding="utf-8")
                yield from text_stream
        return
    if suffix.endswith(".jsonl"):
        with path.open("r", encoding="utf-8") as handle:
            yield from handle
        return
    raise ValueError("Book must be .jsonl, .jsonl.zst or .jsonl.zstd")


def read_book_jsonl(path: str | Path) -> tuple[BookRow, ...]:
    book_path = Path(path)
    rows: list[BookRow] = []
    seen_ids: set[int] = set()
    for line_number, line in enumerate(_iter_book_lines(book_path), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON in book line {line_number}") from exc
        for required in ("id", "payoutMultiplier", "events"):
            if required not in record:
                raise ValueError(f"book line {line_number} is missing {required!r}")
        simulation_id = record["id"]
        payout = record["payoutMultiplier"]
        if isinstance(simulation_id, bool) or not isinstance(simulation_id, int):
            raise ValueError(f"book line {line_number} id must be an integer")
        if isinstance(payout, bool) or not isinstance(payout, int):
            raise ValueError(f"book line {line_number} payoutMultiplier must be an integer")
        if not 0 <= simulation_id <= UINT64_MAX:
            raise ValueError(f"book line {line_number} id is outside uint64")
        if not 0 <= payout <= UINT64_MAX:
            raise ValueError(f"book line {line_number} payoutMultiplier is outside uint64")
        if payout % 10 != 0:
            raise ValueError(f"book line {line_number} payoutMultiplier is not a 0.10x increment")
        if not isinstance(record["events"], list):
            raise ValueError(f"book line {line_number} events must be a list")
        if simulation_id in seen_ids:
            raise ValueError(f"duplicate simulation id in book: {simulation_id}")
        seen_ids.add(simulation_id)
        rows.append(BookRow(simulation_id, payout))
    if not rows:
        raise ValueError("book contains no outcome rows")
    return tuple(rows)


def audit_rows(
    lut_rows: tuple[LutRow, ...],
    book_rows: tuple[BookRow, ...],
    mode_cost: int,
) -> ExactRtpAudit:
    from fractions import Fraction

    if isinstance(mode_cost, bool) or not isinstance(mode_cost, int) or mode_cost <= 0:
        raise ValueError("mode_cost must be a positive integer")
    if len(lut_rows) != len(book_rows):
        raise ValueError(
            f"book/LUT row-count mismatch: book={len(book_rows)}, LUT={len(lut_rows)}"
        )

    total_weight = 0
    weighted_payout_sum = 0
    zero_weight_rows = 0
    zero_payout_weight = 0
    positive_payout_weight = 0

    for index, (lut, book) in enumerate(zip(lut_rows, book_rows), start=1):
        if lut.simulation_id != book.simulation_id:
            raise ValueError(
                f"simulation id mismatch at row {index}: "
                f"LUT={lut.simulation_id}, book={book.simulation_id}"
            )
        if lut.payout_hundredths != book.payout_hundredths:
            raise ValueError(
                f"payout mismatch at row {index} (simulation {lut.simulation_id}): "
                f"LUT={lut.payout_hundredths}, book={book.payout_hundredths}"
            )
        total_weight += lut.weight
        weighted_payout_sum += lut.weight * lut.payout_hundredths
        if lut.weight == 0:
            zero_weight_rows += 1
        elif lut.payout_hundredths == 0:
            zero_payout_weight += lut.weight
        else:
            positive_payout_weight += lut.weight

    if total_weight <= 0 or total_weight > UINT64_MAX:
        raise ValueError("LUT total weight must be in the range 1..uint64_max")

    rtp = Fraction(weighted_payout_sum, 100 * mode_cost * total_weight)
    expected_payout = Fraction(weighted_payout_sum, 100 * total_weight)
    exact_target = 2 * weighted_payout_sum == 193 * mode_cost * total_weight
    within_band = (
        Fraction(960, 1000) <= rtp <= Fraction(967, 1000)
    )
    return ExactRtpAudit(
        mode_cost=mode_cost,
        row_count=len(lut_rows),
        total_weight=total_weight,
        weighted_payout_sum=weighted_payout_sum,
        expected_payout_base_bet=expected_payout,
        rtp=rtp,
        exact_96_5_percent=exact_target,
        within_stake_rtp_band=within_band,
        zero_weight_rows=zero_weight_rows,
        zero_payout_weight=zero_payout_weight,
        positive_payout_weight=positive_payout_weight,
    )


def audit_files(lut_path: str | Path, book_path: str | Path, mode_cost: int) -> ExactRtpAudit:
    return audit_rows(read_lut_csv(lut_path), read_book_jsonl(book_path), mode_cost)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Independently audit exact weighted RTP and Stake book/LUT alignment"
    )
    parser.add_argument("--lut", required=True, help="Headerless mode LUT CSV")
    parser.add_argument("--book", required=True, help="Mode book .jsonl.zst/.jsonl.zstd")
    parser.add_argument("--mode-cost", required=True, type=int, help="Paid-mode cost in base-bet units")
    args = parser.parse_args()
    result = audit_files(args.lut, args.book, args.mode_cost)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    if not result.exact_96_5_percent:
        raise SystemExit("FAIL: exact weighted RTP is not 96.5%")
    if not result.within_stake_rtp_band:
        raise SystemExit("FAIL: weighted RTP is outside Stake Engine's 96.0%-96.7% band")
    print("PASS: exact 96.5% weighted RTP and row-for-row book/LUT payout alignment")


if __name__ == "__main__":
    main()
