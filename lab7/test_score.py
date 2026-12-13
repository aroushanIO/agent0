from unittest import TestCase
from score import load,score,commands,block,reference,data,replay

class Pilot(TestCase):
    def setUp(self):
        self.t=load()
    def test_all_directions(self):
        rows=score(self.t)
        self.assertEqual(len(rows),8)
        self.assertEqual(sum(row[2] for row in rows),64)
    def test_independent_oracle(self):
        self.assertEqual(list(reference(data(self.t['rows'])).values()),[50,0,5,53,3,35,-9,50])
    def test_wrong_macro(self):
        value=block(self.t['dispatch']['m1']['c']).replace('^1 41','^2 41')
        with self.assertRaises(ValueError):
            commands('m1',value)
    def test_bad_answer(self):
        inputs=data(self.t['rows'])
        answers=reference(inputs)
        answers['74']=52
        cmds=commands('a0',block(self.t['dispatch']['a0']['g']))
        self.assertEqual(replay(inputs,cmds,answers),7)
    def test_relay_fidelity(self):
        self.t['worker_prompts']['english']['c']+=' changed'
        with self.assertRaises(ValueError):
            score(self.t)
