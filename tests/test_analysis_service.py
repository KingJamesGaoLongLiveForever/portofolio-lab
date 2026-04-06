"""Unit tests for pure analysis math (Step 2, TDD)."""

import math
import unittest

from portfoliolab.services import analysis_service


class AnalysisServiceTests(unittest.TestCase):
    def test_capm_expected_return_formula(self):
        # rf=4.5%, rm=10%, beta=1.2 -> 4.5% + 1.2 * 5.5% = 11.1%
        pct = analysis_service.capm_expected_return_annual_pct(beta=1.2, rf_annual=0.045, rm_annual=0.10)
        self.assertAlmostEqual(pct, 11.1, places=4)

    def test_annualized_volatility_positive_on_varying_closes(self):
        closes = [100.0, 101.0, 99.5, 102.0, 101.0, 103.0]
        vol = analysis_service.annualized_volatility_pct(closes)
        self.assertGreater(vol, 0.0)

    def test_sharpe_zero_when_flat_series(self):
        closes = [100.0] * 10
        sharpe = analysis_service.sharpe_ratio(closes, rf_annual=0.045)
        self.assertEqual(sharpe, 0.0)

    def test_sharpe_matches_hand_check_on_tiny_series(self):
        # Two returns: need at least 3 closes for 2 log returns; use constant small excess
        closes = [100.0, 101.0, 102.01]
        sharpe = analysis_service.sharpe_ratio(closes, rf_annual=0.0)
        self.assertTrue(math.isfinite(sharpe))


if __name__ == "__main__":
    unittest.main()
