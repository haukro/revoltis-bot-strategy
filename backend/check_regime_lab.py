"""Run with python check_regime_lab.py from backend/."""
import unittest
from dataclasses import replace
import numpy as np
from regime_lab import Bar, CASH, enter, fill, interval, metrics, replay, decision


def bar(d, rule="", o=100., h=101., l=99., c=100., atr=2.):
    return Bar(str(d), o, h, l, c, "bull", atr, 90., rule, 95., 105.)


class Lab(unittest.TestCase):
    def test_roundtrip(self):
        v, trades = replay([bar(0), bar(1, "B"), bar(2)], "B")
        self.assertAlmostEqual(v[-1], CASH-2*.0025*(5/.065))
        self.assertAlmostEqual(trades[0]["cost"], CASH-v[-1])
        self.assertEqual(trades[0]["reason"], "end")

    def test_lag_and_cash(self):
        bars = [bar(0), bar(1, "M"), bar(2), bar(3), bar(4)]
        self.assertEqual(replay(bars, "M", lag=2)[1][0]["bought"], "3")
        self.assertEqual(replay(bars, "M")[1][0]["bought"], "2")
        self.assertTrue((replay(bars, "")[0] == CASH).all())

    def test_risk_cap(self):
        t = enter(CASH, bar(1,"B",atr=.01), bar(2), .01, .0025)
        self.assertAlmostEqual(t.units*t.price, 250.)

    def test_overlap_gap(self):
        t = enter(CASH, bar(1,"M"), bar(2), .005, .0025)
        self.assertEqual(fill(t, bar(2,h=105,l=96), False), (97., "stop"))
        self.assertEqual(fill(t, bar(3,o=94,l=90), True), (94, "gap"))
        self.assertEqual(fill(t, bar(3,o=107,h=110,l=92), False), (104., "target_open"))
        self.assertEqual(fill(t, bar(3,h=105,l=92), True), (100., "signal"))

    def test_trailing_next_bar(self):
        bars = [bar(0), bar(1,"B"), bar(2,h=115,l=95,c=110), bar(3,o=110,h=111,l=103,c=107)]
        t = replay(bars, "B")[1][0]
        self.assertEqual((t["sold"], t["exit"]), ("3",104.))

    def test_duration_and_no_same_day_reentry(self):
        bars = [bar(i, "M") for i in range(7)]
        ts = replay(bars, "M")[1]
        self.assertEqual([(t["bought"], t["sold"]) for t in ts], [("2","5"),("6","6")])

    def test_sideways(self):
        self.assertIsNone(enter(CASH, bar(0,"S"), bar(1,o=104.5,h=105), .005, .0025))
        self.assertIsNone(enter(CASH, bar(0,"S"), bar(1,o=94,l=94), .005, .0025))
        t = enter(CASH, bar(0,"S"), bar(1), .005, .0025)
        self.assertTrue(decision(t, bar(2,c=94,l=94), bar(1)))
        self.assertEqual(fill(t,bar(2,h=106),False),(105.,"target"))

    def test_bull_exit(self):
        t = enter(CASH, bar(0,"B"), bar(1), .005, .0025)
        b = replace(bar(2), state="unclear")
        self.assertFalse(decision(t,b,bar(1)))
        self.assertTrue(decision(t,b,b))

    def test_mark_to_market(self):
        v, ts = replay([bar(0),bar(1,"B"),bar(2,l=95,c=95),bar(3)],"B")
        m = metrics(v, ts)
        self.assertGreater(m["dd"], -m["ret"])
        self.assertAlmostEqual(m["dd"],100*(1-v[1]/CASH))

    def test_bootstrap(self):
        v = 1000*1.001**np.arange(730)
        self.assertTrue(np.allclose(interval(v),100*(1.001**729-1)))
        self.assertEqual(interval(np.ones(400)), [0.,0.])


if __name__ == "__main__":
    unittest.main()
