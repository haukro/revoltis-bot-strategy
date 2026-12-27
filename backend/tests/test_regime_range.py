import unittest

from app.regime import _candidate, range_context, classify, validate, WINDOW, DAY


class RangeV2Test(unittest.TestCase):
    def test_weak_adx_in_drift_is_not_a_range(self):
        self.assertEqual(_candidate(list(range(100,160)), "sideways", 17), "unclear")

    def test_failed_breakout_and_drift_checks(self):
        series = [100,102,101,99,98] * 12
        self.assertEqual(_candidate(series, "unclear", 24), "sideways")
        self.assertEqual(_candidate(series[:-1]+[110], "sideways", 17), "unclear")
        self.assertEqual(_candidate(series, "bull", 38), "bull")
        self.assertEqual(range_context([100]*60),(True,0,False))

    def test_scale_invariance(self):
        values = [100+i%7 for i in range(WINDOW)]
        def scaled(m):
            rows = [[i*DAY,v*m,(v+1)*m,(v-1)*m,v*m,12,0,0,"1"] for i,v in enumerate(values)]
            return classify(validate(rows,WINDOW*DAY))["state"]
        self.assertEqual(scaled(1),scaled(100))
