import json
import tempfile
import unittest
from pathlib import Path

from violent_night.lut_audit import (
    BookRow,
    LutRow,
    audit_rows,
    read_book_jsonl,
    read_lut_csv,
)


class ExactLutAuditTests(unittest.TestCase):
    def _book(self, rows):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False)
        for simulation_id, payout in rows:
            handle.write(json.dumps({
                "id": simulation_id,
                "payoutMultiplier": payout,
                "events": [],
            }) + "\n")
        handle.close()
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return Path(handle.name)

    def _lut(self, rows):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".csv", delete=False)
        for simulation_id, weight, payout in rows:
            handle.write(f"{simulation_id},{weight},{payout}\n")
        handle.close()
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return Path(handle.name)

    def test_exact_96_5_percent_base_mode(self):
        lut = (LutRow(1, 7, 90), LutRow(2, 13, 100))
        book = (BookRow(1, 90), BookRow(2, 100))
        result = audit_rows(lut, book, mode_cost=1)
        self.assertTrue(result.exact_96_5_percent)
        self.assertTrue(result.within_stake_rtp_band)
        self.assertEqual(result.rtp.numerator, 193)
        self.assertEqual(result.rtp.denominator, 200)

    def test_exact_96_5_percent_bonus_buy_mode(self):
        lut = (LutRow(1, 1, 4820), LutRow(2, 1, 4830))
        book = (BookRow(1, 4820), BookRow(2, 4830))
        result = audit_rows(lut, book, mode_cost=50)
        self.assertTrue(result.exact_96_5_percent)
        self.assertEqual(result.rtp.numerator, 193)
        self.assertEqual(result.rtp.denominator, 200)

    def test_exact_96_5_percent_super_free_spins_mode(self):
        lut = (LutRow(9, 1, 9650),)
        book = (BookRow(9, 9650),)
        result = audit_rows(lut, book, mode_cost=100)
        self.assertTrue(result.exact_96_5_percent)
        self.assertEqual(result.rtp.numerator, 193)
        self.assertEqual(result.rtp.denominator, 200)

    def test_row_id_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "simulation id mismatch"):
            audit_rows((LutRow(1, 1, 100),), (BookRow(2, 100),), 1)

    def test_row_payout_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "payout mismatch"):
            audit_rows((LutRow(1, 1, 100),), (BookRow(1, 110),), 1)

    def test_book_lut_row_count_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "row-count mismatch"):
            audit_rows((LutRow(1, 1, 100),), (), 1)

    def test_lut_reader_accepts_exact_integer_hundredths(self):
        path = self._lut([(1, 1, 25), (2, 1, 75), (3, 1, 125)])
        self.assertEqual(
            tuple(row.payout_hundredths for row in read_lut_csv(path)),
            (25, 75, 125),
        )

    def test_book_reader_accepts_exact_integer_hundredths(self):
        path = self._book([(1, 25), (2, 75), (3, 125)])
        self.assertEqual(
            tuple(row.payout_hundredths for row in read_book_jsonl(path)),
            (25, 75, 125),
        )

    def test_lut_reader_rejects_uint64_total_overflow(self):
        path = self._lut([(1, (1 << 64) - 1, 0), (2, 1, 0)])
        with self.assertRaisesRegex(ValueError, "total weight exceeds uint64"):
            read_lut_csv(path)

    def test_book_reader_rejects_missing_required_key(self):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False)
        handle.write(json.dumps({"id": 1, "events": []}) + "\n")
        handle.close()
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        with self.assertRaisesRegex(ValueError, "missing 'payoutMultiplier'"):
            read_book_jsonl(handle.name)


if __name__ == "__main__":
    unittest.main()
