from unittest import TestCase
from corpus import build,solve
from benchmark import Index
from adapter import route
from stress import cut

class Tests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs,cls.jobs=build()
        cls.index=Index(cls.docs)

    @classmethod
    def tearDownClass(cls):
        cls.index.db.close()

    def test_size(self):
        self.assertEqual(len(set(r['id'] for r in self.docs)),1000)
        self.assertEqual(len(self.jobs),400)
        self.assertEqual(sum(j.gold is None for j in self.jobs),30)

    def test_complete(self):
        for j in self.jobs:
            for m in ['full','sql','sql-small','checked']:
                self.assertEqual(solve(j,self.index.retrieve(j,m)),j.gold)

    def test_adapter(self):
        for j in self.jobs:
            out=route(self.index,f'R {j.case} {j.op}')
            self.assertEqual(out['answer'],j.gold)
            self.assertEqual(set(out['sources']),j.evidence)
            self.assertEqual(bool(out['issues']),j.gold is None)

    def test_reject(self):
        for cmd in ['R C0000 bill','R C1013 ?','R C1133 allow extra']:
            with self.assertRaises(ValueError): route(self.index,cmd)

    def test_broken_pointers(self):
        lost=[j for j in self.jobs if solve(j,self.index.retrieve(j,'links'))!=j.gold]
        self.assertEqual(len(lost),20)
        self.assertEqual({j.issue for j in lost},{'broken'})

    def test_silent_omissions(self):
        docs,jobs=cut()
        idx=Index(docs)
        self.addCleanup(idx.db.close)
        self.assertEqual(len(jobs),10)
        for j in jobs:
            self.assertIsNotNone(solve(j,idx.retrieve(j,'checked')))
            self.assertEqual(route(idx,'R '+j.case+' allow')['issues'],{'decision':'conflict'})

    def test_retrieval_depth(self):
        for m in ('case5','lsa5'):
            for j in self.jobs[:25]:
                rows=self.index.retrieve(j,m)
                self.assertEqual(len(rows),5)
                if m=='case5':
                    self.assertTrue(all(r['case']==j.case for r in rows))
