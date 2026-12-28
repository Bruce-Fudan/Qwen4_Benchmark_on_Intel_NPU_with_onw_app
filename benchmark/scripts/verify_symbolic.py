"""Additional symbolic verification of answer keys (SymPy)."""
import sympy as sp

# ---- MP2(a): hydrogen n=2 Stark matrix element ----
r, th, ph, a0 = sp.symbols("r theta phi a0", positive=True)
norm = 1 / (4 * sp.sqrt(2 * sp.pi) * a0 ** sp.Rational(3, 2))
psi200 = norm * (2 - r / a0) * sp.exp(-r / (2 * a0))
psi210 = norm * (r / a0) * sp.exp(-r / (2 * a0)) * sp.cos(th)
z = r * sp.cos(th)
integrand = sp.simplify(psi200 * psi210 * z * r**2 * sp.sin(th))
mat = sp.integrate(sp.integrate(sp.integrate(integrand, (ph, 0, 2 * sp.pi)), (th, 0, sp.pi)), (r, 0, sp.oo))
assert sp.simplify(mat + 3 * a0) == 0, mat
print("MP2(a) <2s|z|2p0> =", sp.simplify(mat))

# ---- MP2(b): Schwarzschild circular orbits / ISCO ----
M, L, E = sp.symbols("M L E", positive=True)
V = (1 - 2 * M / r) * (1 + L**2 / r**2)
Vp = sp.factor(sp.diff(V, r))
L2_sol = sp.solve(sp.Eq(Vp, 0), L**2)[0]
assert sp.simplify(L2_sol - M * r**2 / (r - 3 * M)) == 0
Vpp = sp.simplify(sp.diff(V, r, 2).subs(L**2, L2_sol))
Vpp_expected = 2 * M * (r - 6 * M) / (r**3 * (r - 3 * M))
assert sp.simplify(Vpp - Vpp_expected) == 0, sp.simplify(Vpp - Vpp_expected)
E2_at_6 = sp.simplify(V.subs({r: 6 * M, L**2: L2_sol.subs(r, 6 * M)}))
L2_at_6 = sp.simplify(L2_sol.subs(r, 6 * M))
assert sp.simplify(E2_at_6 - sp.Rational(8, 9)) == 0
assert sp.simplify(L2_at_6 - 12 * M**2) == 0
Omega = sp.sqrt(M / (6 * M) ** 3)
assert sp.simplify(Omega - 1 / (6 * sp.sqrt(6) * M)) == 0
print("MP2(b) OK: L^2=", L2_sol, " V''=", Vpp_expected, " E=", sp.sqrt(E2_at_6), " L/M=", sp.sqrt(L2_at_6) / M)

# ---- MP2(c): Ising self-duality and u_c consistency ----
K = sp.symbols("K", positive=True)
Kc = sp.log(1 + sp.sqrt(2)) / 2
assert sp.simplify((sp.sinh(2 * Kc) - 1).rewrite(sp.exp)) == 0
# Onsager internal energy at Kc: -J * coth(2Kc) * [1 + (2/pi)(2 tanh^2(2Kc)-1) K(k)]
# At Kc: tanh^2(2Kc) = 1/2, so the correction vanishes; coth(2Kc)=sqrt(2)
assert sp.simplify((sp.coth(2 * Kc) - sp.sqrt(2)).rewrite(sp.exp)) == 0
print("MP2(c) Kc=", sp.simplify(Kc), " u_c/J=", -sp.simplify(sp.coth(2 * Kc).rewrite(sp.exp)))

# ---- MP2(d): Berry phase for spin-1/2 ----
# |n+> = (cos(theta/2), exp(i phi) sin(theta/2))^T
amp0 = sp.cos(th / 2)
amp1 = sp.exp(sp.I * ph) * sp.sin(th / 2)
A_phi = sp.simplify(sp.I * (sp.conjugate(amp0) * sp.diff(amp0, ph) + sp.conjugate(amp1) * sp.diff(amp1, ph)))
# simplify assuming theta real; conjugate handled by sympy -> -sin^2(theta/2)
assert sp.simplify(A_phi + sp.sin(th / 2) ** 2) == 0, A_phi
gamma = sp.integrate(A_phi, (ph, 0, 2 * sp.pi))
Omega = 2 * sp.pi * (1 - sp.cos(th))
assert sp.simplify(gamma + Omega / 2) == 0
print("MP2(d) A_phi=", A_phi, " gamma=", gamma, " -Omega/2=", -Omega / 2)

# ---- S2: two-group next generation matrix ----
Mmat = sp.Matrix([[sp.Rational(3, 2), sp.Rational(1, 2)], [1, 1]])
assert Mmat.eigenvals() == {sp.Integer(2): 1, sp.Rational(1, 2): 1}
assert Mmat * sp.Matrix([1, 1]) == 2 * sp.Matrix([1, 1])
assert Mmat.T * sp.Matrix([2, 1]) == 2 * sp.Matrix([2, 1])
Me = sp.diag(sp.Rational(1, 5), sp.Rational(7, 8)) * Mmat
assert Me.eigenvals() == {sp.Integer(1): 1, sp.Rational(7, 40): 1}
print("S2 OK: M eigen=", Mmat.eigenvals(), " Me eigen=", Me.eigenvals())

print("All symbolic verifications passed.")
