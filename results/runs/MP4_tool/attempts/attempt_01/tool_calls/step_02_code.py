from mpmath import mp, mpf, exp, quad, nstr
from fractions import Fraction
import math

mp.dps = 80

# H(a) = e^{a(1-2i)} E1(a(1-2i)) = ∫_0^∞ e^{-v}/((a+v)-2ai) dv
def H_parts(a):
    a = mpf(a)
    brk = [mpf(0), mpf(1), mpf(4), mpf(10), mpf(20), mpf(40),
           mpf(80), mpf(150), mpf(300)]
    D  = lambda v: (a + v)**2 + 4*a*a
    Hr = quad(lambda v: exp(-v)*(a + v)/D(v), brk)
    Hi = quad(lambda v: exp(-v)*(2*a)/D(v),   brk)
    return Hr, Hi

def F_closed(a):
    a = mpf(a)
    Hr, Hi = H_parts(a)
    return mpf(-1)/8 - (6*a*Hr - (5 + 8*a)*Hi)/16

def F_direct(a):
    a = mpf(a)
    brk = [mpf(0), mpf(1), mpf(4), mpf(10), mpf(20), mpf(40),
           mpf(80), mpf(150), mpf(300)]
    return quad(lambda x: x*x*exp(-a*x)/(x*x + 2*x + 5)**2, brk)

for a in (1, 2):
    v = F_closed(a)
    d = F_direct(a)
    print(f"F({a}) closed = {nstr(v, 60, strip_zeros=False)}")
    print(f"F({a}) direct = {nstr(d, 60, strip_zeros=False)}")
    print(f"  difference  = {nstr(v - d, 25, strip_zeros=False)}")

# exact asymptotic coefficients
D = [Fraction(25), Fraction(20), Fraction(14), Fraction(4), Fraction(1)]
b = [Fraction(0)]*6
for n in range(2, 6):
    val = Fraction(1) if n == 2 else Fraction(0)
    for k in range(1, min(4, n) + 1):
        val -= D[k]*b[n - k]
    b[n] = val/D[0]
for n in range(2, 6):
    print(f"c_{n+1} = {math.factorial(n)*b[n]}")
