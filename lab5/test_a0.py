import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from a0 import Host,Codec,SOURCE,VECTORS
from demo import exchange

class Tests(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.host=Host(folder.name)
        self.a=self.host.join('alpha')
        self.b=self.host.join('beta')

    def test_newcomers(self):
        for i,(op,expect) in enumerate(zip('snlh',[42,3,8,21])):
            self.assertEqual(exchange(self.host,i,op,[8,13,21])[0],expect)

    def test_version(self):
        self.a.path.write_text('old version')
        self.assertEqual(self.a.send('+ x [1]')['error'],'dictionary_mismatch')
        with self.assertRaisesRegex(ValueError,'dictionary_mismatch'):
            self.host.join('alpha')
        fresh=self.host.join('alpha',refresh=True)
        self.assertEqual(fresh.send('? x')['error'],'missing_memory')

    def test_handshake(self):
        with self.assertRaises((ValueError,KeyError)):
            Codec(SOURCE.read_text().replace('"s":"sum"','"s":"minimum"'))
        for short,long in VECTORS:
            self.assertEqual(self.a.codec.expand(short),long)
            self.assertEqual(self.a.codec.compress(long),short)

    def test_gate(self):
        for command in ['+ a [1,2]','@ t a s','! t']:
            self.assertTrue(self.a.send(command)['ok'])
        self.assertEqual(self.b.send('= t 1 r 3')['error'],'invalid_claim')
        self.assertEqual(self.a.send('= t 1 r 4')['error'],'incorrect_result')
        self.assertEqual(self.a.send('? r')['error'],'missing_memory')
        self.assertTrue(self.a.send('= t 1 r 3')['ok'])
        self.assertEqual(self.a.send('= t 1 r 3')['error'],'invalid_claim')

    def test_expiration(self):
        with patch('pool.time.time',return_value=100):
            for command in ['+ a [1]','@ t a n','! t']:
                self.assertTrue(self.a.send(command)['ok'])
        self.assertEqual(self.a.send('= t 1 r 1')['error'],'invalid_claim')
        self.assertEqual(self.b.send('! t')['data']['ticket'],2)

    def test_extract(self):
        self.a.send('+ x {"nested": {"a": [1, 2]}}')
        self.assertEqual(self.b.send('. x nested.a y')['data']['value'],[1,2])
        self.assertEqual(self.a.send('~ y')['data'],['y'])

    def test_rejections(self):
        for line in ['@ t a bad','? a b','@ a','* x','PUT a 12','+ x NaN','+ x 3\n*']:
            self.assertFalse(self.a.send(line)['ok'])
        self.a.send('+ a [true]')
        self.assertEqual(self.a.send('@ t a s')['error'],'integer_array')
