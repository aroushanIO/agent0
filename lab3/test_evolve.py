import unittest
import numpy as np
from evolve import Agent,run,TEST,NEW,GRID,probe
from report import repeat_cost

class Evolution(unittest.TestCase):
    def test_targets_and_noise(self):
        _,r,_=run(2,'distinct')
        self.assertFalse(np.isin(r[:,2],TEST).any())
        self.assertFalse(np.isin(r[:900,2],NEW).any())
        self.assertTrue(np.all(r[:,0]!=r[:,1]))
        flips=(r[:,3:5]!=r[:,5:7]).sum(1)
        self.assertFalse(flips[:2400].any())
        self.assertTrue(0<flips.max()<=1)

    def test_local_forgetting(self):
        a=Agent(np.random.default_rng(5),'distinct',2)
        for k in range(3):
            a.learn(k,GRID[k])
        self.assertEqual(a.counts.sum(),4)
        self.assertFalse(a.counts[0].any())
        self.assertEqual(len(set(map(tuple,a.words))),16)

    def test_feedback_boundary(self):
        log,r,pop=run(0,'distinct')
        clean,s,_=run(0,'distinct',noise=0)
        np.testing.assert_array_equal(r[:2400],s[:2400])
        np.testing.assert_array_equal(r[:,:3],s[:,:3])
        self.assertEqual(log['2400'][3],1)
        self.assertEqual(sum(a.i for a in pop),3000-(r[:1800,1]==3).sum())
        self.assertEqual(pop[3].i,(r[1800:,1]==3).sum())

    def test_probe_read_only(self):
        pop=[Agent(np.random.default_rng(i),'table',3) for i in range(4)]
        before=np.array([a.words.copy() for a in pop])
        probe(pop)
        np.testing.assert_array_equal(before,[a.words for a in pop])
        self.assertTrue(all(a.i==0 for a in pop))

    def test_link_cost(self):
        self.assertEqual(repeat_cost([(1,0,0,2,3),(1,0,0,2,3),(0,1,0,2,3)]),11/3)
