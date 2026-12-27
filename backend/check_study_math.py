"""Run separately with numpy. Uses only synthetic cases."""
from datetime import date,timedelta
import unittest
import numpy as np
from regime_study import path_factors, metrics, apply, schedule, resample


class StudyTests(unittest.TestCase):
    def test_round_trip_fee(self):
        f = path_factors(np.ones((1,7)),slip=0)
        self.assertAlmostEqual(metrics(f)[0],50*(0.998**2-1))
        self.assertAlmostEqual(metrics(f)[1],50*(1-0.998**2))

    def test_drawdown_before_exit(self):
        f = path_factors(np.array([[1.,0.6,1.,1.,1.,1.,1.2]]),slip=0,fee=0)
        net,dd = metrics(f)
        self.assertAlmostEqual(net,10)
        self.assertAlmostEqual(dd,20)
        self.assertEqual(metrics(apply(f,np.array([False]))),(0.,0.))

    def test_all_or_no_positions(self):
        f = np.array([[1.,1.2],[1.,0.8],[1.,1.25]])
        net, dd = metrics(f)
        self.assertAlmostEqual(net,20)
        self.assertAlmostEqual(dd,20)
        result = resample(f,np.ones(3,bool),repeats=50)
        self.assertEqual(result["ci95_delta_net_and_dd"],[[0.,0.],[0.,0.]])

    def test_calendar_and_exclusion(self):
        first = date(2026,1,4)
        rows = [[i,100+i,0,0,100+i] for i in range(15)]
        signals = {first:("bull","sideways","bull"),first+timedelta(days=7):("bear","bull","bear")}
        p,m = schedule(rows,first,signals,first,first+timedelta(days=13))
        self.assertEqual(len(p),1)
        self.assertAlmostEqual(p[0,-1],107/102)
        self.assertFalse(m["v2_no_side"][0])
        self.assertTrue(m["v1_bull"][0])
        self.assertFalse(m["v2_bull"][0])


if __name__=="__main__":
    unittest.main()
