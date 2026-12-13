#!/usr/bin/env python3
"""Independent algebraic smoke tests of the fixed-response and recourse identities."""
from fractions import Fraction as F
from itertools import product
import random
import sympy as s

def check():
    rng=random.Random(6213); fixed=0; common=0; richer=0
    for _ in range(120):
        # Four coarse types, each split into two rich types, each with two states.
        h=[F(rng.randrange(-20,21),2) for i in range(16)]
        p=[F(rng.randrange(1,8)) for i in h];p=[w/sum(p) for w in p]
        old=[i//4 for i in range(16)];new=[i//2 for i in range(16)];other=[rng.randrange(4) for i in h]
        E=lambda v:sum(w*x for w,x in zip(p,v))
        def post(groups):
            return [sum(p[j]*h[j] for j in range(16) if groups[j]==g)/sum(p[j] for j in range(16) if groups[j]==g) for g in groups]
        m,n=post(old),post(new);delta=[b-a for a,b in zip(m,n)];G=E([z*z for z in delta])
        assert E([a*z for a,z in zip(m,delta)])==0 and E([a*z for a,z in zip(h,delta)])==G
        for key,mb in [('coarse',m),('refined',n),('nonnested',post(other))]:
            C=E([a*z for a,z in zip(mb,delta)])
            if key=='coarse':assert C==0
            if key=='refined':assert C==G
            for a,b in product((F(0),F(1,4),F(1,2),F(1)),repeat=2):
                y=[a*(v-t) for v,t in zip(m,h)];yn=[a*(v-t) for v,t in zip(n,h)];z=[b*(v-t) for v,t in zip(mb,h)]
                assert E([v*v-u*u for u,v in zip(y,yn)])==-a*a*G
                assert E([(v-w)**2-(u-w)**2 for u,v,w in zip(y,yn,z)])==a*(2*b-a)*G-2*a*b*C;fixed+=1
        prev=None
        for bound in map(F,range(-12,13)):
            u=[max(bound,v) for v in m];v=[max(bound,z) for z in n];d=[b-a for a,b in zip(u,v)]
            gap=E([z*z for z in d]);gain=E([(a-t)**2-(b-t)**2 for a,b,t in zip(u,v,h)])
            assert gain==E([z*z+2*z*(t-b) for z,t,b in zip(d,n,v)]) and gain>=gap>=0
            if prev is not None:assert gap<=prev[0] and gain<=prev[1]
            prev=gap,gain;common+=1
            # For the quartic-plus-quadratic convex loss, Jensen on the positive
            # part of the posterior derivative (no optimizer fitted).
            dr=[4*(bound-t)**3+2*(bound-t) for t in h]
            def pm(groups):return [sum(p[j]*dr[j] for j in range(16) if groups[j]==g)/sum(p[j] for j in range(16) if groups[j]==g) for g in groups]
            assert E([max(0,x) for x in pm(new)])>=E([max(0,x) for x in pm(old)]);richer+=1
    ca,cb,ka,kb=s.symbols('c_A c_B k_A k_B');Da=1+ca+ka;Db=1+cb+kb;D=Da*Db-ka*kb;a=ca*Db;b=ka*cb;d=kb*ca;e=cb*Da
    # Clear D² denominators before polynomial expansion; no expensive simplify.
    A=a*a+ka*(a-d)**2+ca*(a-D)**2;B=a*b+ka*(a-d)*(b-e)+ca*(a-D)*b
    assert s.expand(B+ca*ka*cb*(D-kb*(1+ca)))==0
    assert s.expand(A+B-ca*((Db+ka)*D-ka*kb*(ca-cb)))==0
    assert s.expand(a-d-ca*(1+cb))==0
    assert s.expand(a+b-d-e-(ca-cb))==0
    print(f'PASS fixed={fixed}, common_bound={common}, convex_derivative={richer}, polynomial_identities=4')
if __name__=='__main__':check()
