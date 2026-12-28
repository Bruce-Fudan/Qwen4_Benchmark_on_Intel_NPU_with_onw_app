"""Self-check answer-key numbers for non-coding questions (no endpoint calls)."""
import math

# S1
F = 96485.0
R = 8.31446261815324
T = 298.15
n = 2
E0 = 0.22233
dEdT = -6.45e-4
dG = -n * F * E0
dS = n * F * dEdT
dH = dG + T * dS
K = math.exp(-dG / (R * T))
E2 = E0 + dEdT * 20
En = E0 - (R * T / (n * F)) * math.log(1 / 32)
assert abs(dG - (-42903.0201)) < 1e-3
assert abs(dS - (-124.46565)) < 1e-5
assert abs(dH - (-80012.4536)) < 1e-2
assert abs(K - 3.2831e7) / 3.2831e7 < 1e-4
assert abs(E2 - 0.20943) < 1e-12
assert abs(En - 0.266852) < 1e-5

# S2
M = [[1.5, 0.5], [1.0, 1.0]]
tr, det = M[0][0] + M[1][1], M[0][0] * M[1][1] - M[0][1] * M[1][0]
disc = tr * tr - 4 * det
eigs = sorted([(tr + math.sqrt(disc)) / 2, (tr - math.sqrt(disc)) / 2], reverse=True)
assert abs(eigs[0] - 2.0) < 1e-12 and abs(eigs[1] - 0.5) < 1e-12
# check right eigenvector (1,1), left (2,1)
assert abs(1.5 * 1 + 0.5 * 1 - 2) < 1e-12
assert abs(1.0 * 1 + 1.0 * 1 - 2) < 1e-12
assert abs(2 * 1.5 + 1 * 1.0 - 2 * 2) < 1e-12
assert abs(2 * 0.5 + 1 * 1.0 - 2 * 1) < 1e-12
# 80% efficacy optimum
s1, s2 = 0.2, 0.875
Me = [[1.5 * s1, 0.5 * s1], [s2, s2]]
detI = (1 - Me[0][0]) * (1 - Me[1][1]) - Me[0][1] * Me[1][0]
assert abs(detI) < 1e-12
assert abs(1000 * (1 - s1) / 0.8 + 2000 * (1 - s2) / 0.8 - 1312.5) < 1e-9
assert abs(3000 * (0.5 / 0.8) - 1875) < 1e-9

# S3
itt = (300 + 160) / 1000 - (40 + 400) / 1000
first = 600 / 1000 - 100 / 1000
wald = itt / first
assert abs(itt - 0.02) < 1e-12 and abs(first - 0.5) < 1e-12 and abs(wald - 0.04) < 1e-12
assert abs((300 - 40) / 500 - 0.52) < 1e-12
assert abs((400 - 160) / 500 - 0.48) < 1e-12

# MP2 Berry phase s=1/2 theta=pi/2
s, theta = 0.5, math.pi / 2
gamma = -2 * math.pi * s * (1 - math.cos(theta))
assert abs(((gamma + math.pi) % (2 * math.pi)) - 0.0) < 1e-12

# MP2 Ising
Kc = 0.5 * math.log(1 + math.sqrt(2))
assert abs(math.sinh(2 * Kc) - 1) < 1e-12
print("All non-coding answer-key numeric checks passed.")
