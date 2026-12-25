import unittest
import numpy as np
from contact import Contact,settle,lexicons,TRAIN,TEST,MODES

class ContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pop,cls.plan,cls.stream=settle(0)

    def sim(self,mode):
        return Contact(self.pop,mode,self.stream)

    def test_schedule(self):
        self.assertFalse(np.isin(self.plan[:,2],TEST).any())
        self.assertFalse((self.plan[:,0]==self.plan[:,1]).any())
        self.assertEqual(set(self.plan[:,2]),set(TRAIN))

    def test_probe(self):
        sim=self.sim('mix')
        before=lexicons(sim.pop)
        self.assertEqual(sim.probe(),sim.probe())
        np.testing.assert_array_equal(lexicons(sim.pop),before)
        self.assertEqual(sim.attempts,0)

    def test_initial_and_cost(self):
        for mode,bits in zip(MODES,[4,8,8,12,12]):
            s=self.sim(mode)
            self.assertEqual(s.probe()['cross'],self.sim('frozen').probe()['cross'])
            s.visit(0,1,2)
            s.visit(2,4,3)
            self.assertEqual((s.bits,s.attempts),(bits,1))

    def test_relay_observes_word_pair(self):
        sim=self.sim('relay')
        src,dst=lexicons(self.pop)[[0,4],1]
        sim.visit(0,4,1)
        np.testing.assert_array_equal(sim.banks[0,1].mem[0],[src,dst//4,dst%4])
        self.assertNotIn((1,0),sim.banks)

    def test_preservation(self):
        for mode in ('listen','relay','frozen','unpaired'):
            sim=self.sim(mode)
            for row in self.plan[:240]:
                sim.visit(*row)
            self.assertEqual(sim.probe()['retained'],1)
            if mode in ('listen','relay'):
                self.assertGreater(sim.probe()['cross'],.5)

    def test_mix(self):
        sim=self.sim('mix')
        for row in self.plan:
            sim.visit(*row)
        self.assertEqual(sim.probe()['dialects'],1)
        self.assertFalse(sim.banks)
        np.testing.assert_array_equal(lexicons(self.pop),sim.origin)
