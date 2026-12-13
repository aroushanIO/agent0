import unittest
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from pool import run

class Tests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = tmp.name+"/pool.db"
        self.send('PUT x {"a":{"b":0}}')
        self.send('POST job USING x "inspect"')

    def send(self,line,actor="a"):
        return run(self.db,actor,line)

    def test_race(self):
        with ThreadPoolExecutor(8) as workers:
            replies = list(workers.map(lambda i:self.send("TAKE job",str(i)),range(8)))
        self.assertEqual(sum(r["ok"] for r in replies),1)
        self.assertEqual(sum(r.get("error")=="unavailable" for r in replies),7)

    def test_timeout(self):
        with patch("pool.time.time",return_value=100):
            self.send("TAKE job")
        with patch("pool.time.time",return_value=400):
            self.assertEqual(self.send("OPEN")["data"],["job"])
            self.assertEqual(self.send("TAKE job")["data"]["ticket"],2)
            self.assertFalse(self.send("DONE job 1 AS r 0")["ok"])
            self.assertTrue(self.send("DONE job 2 AS r 0")["ok"])

    def test_owner(self):
        self.send("TAKE job")
        self.assertFalse(self.send("DONE job 1 AS r 0","b")["ok"])
        self.assertFalse(self.send("GET r")["ok"])

    def test_atomic(self):
        self.send("TAKE job")
        self.assertFalse(self.send("DONE job 1 AS x 0")["ok"])
        self.assertTrue(self.send("DONE job 1 AS y 0")["ok"])
        self.assertFalse(self.send("DONE job 1 AS z 0")["ok"])
        self.assertEqual(self.send("CHECK job")["data"]["result"],"y")

    def test_extract(self):
        self.send("EXTRACT x a.b AS y")
        self.assertEqual(self.send("GET y","b")["data"]["value"],0)
        self.assertEqual(self.send("GET y")["data"]["source"],"x")
        self.assertFalse(self.send("EXTRACT x a.c AS z")["ok"])

    def test_validation(self):
        for line in ['PUT x 4','PUT y NaN','PUT y {"a":1,"a":2}','POST j USING z "x"','DELETE x']:
            self.assertFalse(self.send(line)["ok"])
        self.assertEqual(self.send("LIST x")["data"],["x"])
