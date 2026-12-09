# Settlement and Caps

See [OWNER_APPROVED_RULESET.md](../../docs/OWNER_APPROVED_RULESET.md).

- Payouts are calculated from the board before simultaneous symbol removal.
- Bonus multiplier progression is applied per winning connection, with multiple clusters on one evaluation processed lowest base payout first.
- The overall round cap is 50,000× base bet; a payout exceeding the remaining cap is clipped to the remaining amount and the round ends.
- Chaser has a separate 10,000× cap over Chaser winning payouts only; its 4× purchase cost is excluded. A payout exceeding the remaining Chaser cap is clipped and Chaser ends.
- Stake Engine LUT payout multipliers use integer hundredths of base bet. Mode RTP denominator is the paid mode cost, not a second scaling of the payout.