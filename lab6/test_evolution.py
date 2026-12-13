import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from evolve import Adapter,Registry,pair,validate
from experiment import tasks,trial

class Tests(unittest.TestCase):
    def registry(self,root=None):
        reg=Registry('evolving',root)
        reg.join('a')
        reg.join('b')
        return reg

    def populate(self,reg):
        for i in range(100):
            reg.encode('ab'[i%2],pair('sales.daily.net','s',i),i)
        reg.update(100)

    def test_quorum(self):
        r=self.registry()
        for i in range(100):
            r.encode('a',pair('sales.daily.net','s',i),i)
        r.update(100)
        self.assertFalse(r.rules)

    def test_newcomer_and_edit(self):
        with TemporaryDirectory() as folder:
            r=self.registry(Path(folder))
            self.populate(r)
            r.join('new')
            a=r.agents['new']
            self.assertEqual(a.expand('^1 42',1),pair('sales.daily.net','s',42))
            (a.folder/'language.md').write_text('edited')
            with self.assertRaisesRegex(ValueError,'dictionary_mismatch'):
                a.expand('^1 42',1)

    def test_retire(self):
        r=self.registry()
        self.populate(r)
        old=Adapter()
        old.install(1,r.rules)
        r.update(200)
        r.update(300)
        self.assertFalse(r.rules)
        with self.assertRaisesRegex(ValueError,'stale_dictionary'):
            old.expand('^1 42',r.version)
        self.populate(r)
        self.assertEqual(list(r.rules),['^2'])
        with self.assertRaisesRegex(ValueError,'unknown_macro'):
            r.agents['a'].expand('^1 42',r.version)

    def test_reject(self):
        for bad in [('. a$ k v$','= t$ 1 r$ 5'),('! t$','@ t$ v$ s'),
                    ('. a$ k v$','@ t$ v$ z')]:
            with self.assertRaises(ValueError): validate(bad)

    def test_stop_at_first_failure(self):
        from experiment import execute
        class Fake:
            calls=[]
            def send(self,line):
                self.calls.append(line)
                return dict(ok=False)
        fake=Fake()
        with self.assertRaises(RuntimeError):
            execute(fake,pair('missing','s',42))
        self.assertEqual(len(fake.calls),1)

    def test_novel_stream(self):
        r,_=trial(tasks(0,'unique'),'evolving')
        self.assertFalse(r.events)
        self.assertEqual(r.cost['uses'],0)

    def test_replay(self):
        with TemporaryDirectory() as folder:
            r,_=trial(list(tasks(0,'shift'))[:120],'evolving',Path(folder))
            self.assertGreater(r.cost['uses'],0)
            self.assertEqual(r.cost['verified'],120)
