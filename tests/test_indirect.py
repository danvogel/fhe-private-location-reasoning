import random
import unittest
from indirect.reference import fixture, oracle, packed, pack

class IndirectTests(unittest.TestCase):
    def test_controls(self):
        for case,n in [('aligned',8),('staggered',0),('alternate',8),('withheld',0)]:
            rows=fixture(case)
            self.assertEqual(oracle(rows),n)
            self.assertEqual(packed(rows),[n]*8)
            self.assertEqual(packed(rows[::-1]),[n]*8)
            self.assertFalse(any(a and c for phone in rows for a,b,c,p,q in phone))
    def test_equal_daily_edges(self):
        def daily(case):
            v=[0]*8
            for row in fixture(case):
                for i,(a,b,p) in enumerate(zip(*pack(row))):
                    v[i]+=a*b*p
            return [v[i]+v[i+2] for i in (0,1,4,5)]
        self.assertEqual(daily('aligned'),[2]*4)
        self.assertEqual(daily('staggered'),daily('aligned'))
    def test_no_self_support(self):
        both=[(1,1,1,1,1)]*4
        self.assertEqual(packed([both]),[0]*8)
        self.assertEqual(packed([both,both]),[8]*8)
    def test_window_and_bridge_must_match(self):
        empty=(0,0,0,0,0)
        left=[(1,1,0,1,0)]+[empty]*3
        for k in range(4):
            right=[empty]*4
            right[k]=(0,1,1,0,1)
            self.assertEqual(packed([left,right]),[int(k==0)]*8)
    def test_against_independent_enumeration(self):
        rng=random.Random(42)
        for _ in range(100):
            rows=[[tuple(rng.randrange(2) for _ in range(5)) for _ in range(4)]
                  for _ in range(rng.randrange(1,17))]
            self.assertEqual(packed(rows),[oracle(rows)]*8)

class ScaleTests(unittest.TestCase):
    def test_eighty(self):
        for case, expected in [('aligned',800), ('staggered',0), ('alternate',800), ('withheld',0)]:
            with self.subTest(case=case):
                phones=fixture(case,80)
                self.assertEqual(len(phones),80)
                self.assertEqual(oracle(phones),expected)
                self.assertEqual(packed(phones),[expected]*8)
                random.Random(80).shuffle(phones)
                self.assertEqual(packed(phones),[expected]*8)

    def test_maximum_and_one_withdrawal(self):
        self.assertEqual(packed([[(1,1,1,1,1)]*4]*80),[25280]*8)
        phones=fixture('aligned',80)
        phones[40]=fixture('withheld',80)[40]
        self.assertEqual(oracle(phones),780)
        self.assertEqual(packed(phones),[780]*8)

    def test_default_and_invalid_sizes(self):
        self.assertEqual(fixture('aligned'),fixture('aligned',8))
        for n in (0,7,79,81):
            with self.assertRaises(ValueError):
                fixture('aligned',n)
