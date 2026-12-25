import unittest
import numpy as np
import world as w

class ChannelTests(unittest.TestCase):
    def test_initial(self):
        a = [w.Agent() for _ in range(w.N)]
        self.assertIsNot(a[0].write,a[1].write)
        self.assertEqual(w.observe(a)["accuracy"],1/w.K)
        self.assertEqual(w.observe(a)["bits"],0)

    def test_no_channel(self):
        agents, log = w.train(0,True)
        for row in log.values():
            self.assertAlmostEqual(row["accuracy"],1/w.K)
            self.assertEqual(row["bits"],0)

    def test_observer(self):
        agents = [w.Agent() for _ in range(w.N)]
        for a in agents:
            for i in range(w.K):
                a.write[i,i] = a.read[i,i] = 100
        before = agents[0].write.copy()
        row = w.observe(agents)
        self.assertAlmostEqual(row["accuracy"],1)
        self.assertAlmostEqual(row["shuffled"],1/w.K)
        self.assertAlmostEqual(row["bits"],3)
        np.testing.assert_array_equal(agents[0].write,before)

    def test_learns(self):
        _, log = w.train(0)
        self.assertGreater(log[w.STEPS[-1]]["accuracy"],0.9)
