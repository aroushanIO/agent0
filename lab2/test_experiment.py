from unittest import TestCase
from experiment import FIXED, UNIFORM, SKEW, train, cost, huffman, mutate, evaluate
from random import Random

def unpack(code,bits):
    rev={s:i for i,s in enumerate(code)}
    buf=''
    result=[]
    for b in bits:
        buf+=b
        if buf in rev:
            result.append(rev[buf])
            buf=''
    if buf: raise ValueError('truncated stream')
    return result

class Protocol(TestCase):
    def test_mutations(self):
        rng=Random(7)
        c=FIXED
        for _ in range(1000):
            c=mutate(c,rng)
            self.assertEqual(len(set(c)),8)
            self.assertTrue(all(not a.startswith(b) for a in c for b in c if a!=b))
            self.assertEqual(sum(2**-len(x) for x in c),1)

    def test_stream(self):
        for w in [UNIFORM,SKEW]:
            for seed in range(20):
                r=train(seed,w)
                self.assertEqual(r['accuracy'],1)
                self.assertGreaterEqual(r['bits'],cost(huffman(w),w))
                seq=[k for k,n in enumerate(w) for _ in range(n)]
                for sender in r['agents']:
                    bits=''.join(r['code'][sender[k]] for k in seq)
                    self.assertAlmostEqual(len(bits)/len(seq),r['bits'])
                    for receiver in r['agents']:
                        self.assertEqual(unpack([r['code'][i] for i in receiver],bits),seq)

    def test_misalignment(self):
        agents=[[(k+i)%8 for k in range(8)] for i in range(4)]
        self.assertEqual(evaluate(agents,FIXED,UNIFORM),(0,288,96))

    def test_known_costs(self):
        self.assertEqual(cost(huffman(UNIFORM),UNIFORM),3)
        self.assertEqual(cost(huffman(SKEW),SKEW),2.38)
        self.assertEqual(cost(FIXED,SKEW),3)

    def test_repeatability(self):
        self.assertEqual(train(3,SKEW),train(3,SKEW))
