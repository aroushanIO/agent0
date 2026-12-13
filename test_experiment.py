from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from contextlib import redirect_stdout
from io import StringIO
from experiment import experiment, GOAL

class Handoff(TestCase):
    def play(self, commands):
        seq = iter(commands)
        self.prompts = []
        def respond(prompt):
            self.prompts.append(prompt)
            return next(seq)
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            return experiment(respond,Path(tmp))

    def test_independent_histories(self):
        plan = self.play(['PUT x {"setup":1400}', 'POST j USING x "compute"',
                          'OPEN','TAKE j','GET x',
                          'DONE j 1 AS y {"capacity":600,"break_even":500,"profit":400}',
                          'CHECK j','GET y','PUT plan/final "Preorders"'])
        self.assertEqual(plan,"Preorders")
        self.assertNotIn(GOAL,self.prompts[2])
        self.assertNotIn("PUT x",self.prompts[4])
        self.assertNotIn("DONE j 1",self.prompts[-1])

    def test_premature_completion(self):
        with self.assertRaises(ValueError):
            self.play(['PUT plan/final "skipped"'])

    def test_wrong_figures(self):
        with self.assertRaisesRegex(ValueError,"Incorrect figures"):
            self.play(['PUT x 1','POST j USING x "compute"','OPEN','TAKE j',
                       'GET x','DONE j 1 AS y 0','GET y'])

    def test_live_trace_replay(self):
        import json
        rows = json.loads(Path(__file__).with_name("gemini-run.json").read_text())
        plan = self.play([row["command"] for row in rows])
        self.assertEqual(plan, rows[-1]["reply"]["data"]["value"])
        self.assertEqual((plan["capacity"],plan["break_even"],plan["profit"]),(600,500,400))
