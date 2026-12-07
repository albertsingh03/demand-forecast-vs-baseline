import sys, unittest
sys.path.insert(0, "src")
from models import naive, seasonal_naive, moving_average, holt_winters
from evaluate import wape, bias, backtest, choose
from data import series


class T(unittest.TestCase):
    def test_naive(self):
        self.assertEqual(naive([1, 2, 3], 2), [3, 3])

    def test_seasonal_naive_repeats_last_cycle(self):
        h = list(range(1, 105))  # two cycles of 52
        self.assertEqual(seasonal_naive(h, 3), [h[-52], h[-51], h[-50]])

    def test_wape_and_zero_guard(self):
        self.assertAlmostEqual(wape([10, 10], [8, 12]), 0.2)
        self.assertIsNone(wape([0, 0], [1, 1]))

    def test_bias_sign(self):
        self.assertGreater(bias([10, 10], [12, 12]), 0)

    def test_perfect_seasonal_series_is_forecast_exactly(self):
        h = [10 + (i % 52) for i in range(156)]
        a, f = backtest(h, seasonal_naive)
        self.assertEqual(wape(a, f), 0)

    def test_backtest_never_sees_the_future(self):
        h = list(range(156))
        seen = []
        def spy(hist, n):
            seen.append(len(hist)); return [0] * n
        a, _ = backtest(h, spy, first_origin=104, horizon=4, step=4)
        self.assertEqual(seen[0], 104)
        self.assertEqual(a[:4], [104, 105, 106, 107])
        self.assertTrue(all(s <= 152 for s in seen))

    def test_holt_winters_needs_two_seasons(self):
        self.assertEqual(len(holt_winters([5] * 60, 4)), 4)

    def test_choose_keeps_baseline_unless_clearly_better(self):
        sc = {"seasonal naive": (0.20, 0), "holt-winters": (0.195, 0), "naive": (0.5, 0)}
        self.assertEqual(choose(sc), "seasonal naive")
        sc["holt-winters"] = (0.15, 0)
        self.assertEqual(choose(sc), "holt-winters")

    def test_data_deterministic(self):
        self.assertEqual(series(), series())


if __name__ == "__main__":
    unittest.main()
