import unittest
import numpy as np
import grove as g

class Grove(unittest.TestCase):
    def test_physics(self):
        mask,profit,hit = g.step(14,2,0,False)
        self.assertEqual((mask,profit,hit),(12,.12,False))
        self.assertEqual(g.step(mask,2,0,True),(12,0,False))
        self.assertEqual(g.step(mask,5,0,False),(12,0,False))
        self.assertEqual(g.step(mask,5,0,True),(12,1,True))
        self.assertEqual(g.step(mask,5,1,True),(12,0,False))

    def test_no_dig_trace(self):
        for cue in range(2):
            for move in [0,5,6]:
                self.assertEqual(g.step(14,move,cue,False),(14,0,False))

    def test_observer(self):
        p = np.zeros((g.N,24,7))
        before = p.copy()
        self.assertAlmostEqual(g.observe(p)[0],1/7)
        np.testing.assert_array_equal(before,p)

    def test_information_cut(self):
        p,log = g.train(0)
        hit,shuffled,_,_ = log[g.CHECKS[-1]]
        self.assertGreater(hit,.95)
        self.assertLessEqual(g.observe(p,disturbance=15)[0],.5000001)
        self.assertLessEqual(shuffled,.5000001)
        self.assertLessEqual(g.observe(p,"restore")[0],.5000001)

    def test_private_and_restored(self):
        for mode in ("private","restore"):
            _,log = g.train(0,mode)
            self.assertAlmostEqual(log[g.CHECKS[-1]][0],.5,delta=.02)
