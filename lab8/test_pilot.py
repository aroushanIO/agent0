from unittest import TestCase
from score import grade,score,load
from workload import oracle,prompt
from routing import check
from replay import replay

class Pilot(TestCase):
    def test_answers(self):
        rows=score(load())
        self.assertEqual(len(rows),34)
        self.assertEqual(sum(r['hits'] for r in rows),850)

    def test_projection(self):
        for b in range(4):
            self.assertTrue(check(b))

    def test_no_reminder(self):
        self.assertEqual(prompt('persist',0),prompt('repeat',0))
        self.assertNotIn('^1 sum',prompt('persist',1))
        self.assertIn('M2 adds',prompt('persist',2))
        self.assertNotIn('^1 sum',prompt('persist',2))
        self.assertNotIn('M2 adds',prompt('persist',3))
        self.assertEqual(prompt('new',3),prompt('repeat',3))

    def test_reject(self):
        with self.assertRaises(ValueError): grade('[1]',0)
        values=oracle(0)
        values[0]+=1
        self.assertEqual(grade(str(values),0),24)

    def test_pool(self):
        self.assertEqual(replay('g'),100)
        self.assertEqual(replay('c'),100)
