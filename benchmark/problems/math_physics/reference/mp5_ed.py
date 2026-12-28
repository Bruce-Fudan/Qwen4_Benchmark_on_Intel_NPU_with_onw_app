"""Reference exact-diagonalization check for MP5 (test venv, local only)."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh


def build_hamiltonian(N=10, J=1.0, h=1.0, hz=0.3):
    dim = 1 << N
    states = np.arange(dim)
    z = [1 - 2 * ((states >> i) & 1) for i in range(N)]
    zz = sum(z[i] * z[i + 1] for i in range(N - 1))
    mz = sum(z)
    diag = -J * zz - hz * mz
    rows = list(range(dim))
    cols = list(range(dim))
    data = list(diag.astype(float))
    for i in range(N):
        tgt = states ^ (1 << i)
        rows.extend(tgt.tolist())
        cols.extend(states.tolist())
        data.extend([-h] * dim)
    H = csr_matrix((np.array(data), (np.array(rows), np.array(cols))), shape=(dim, dim))
    return H, mz, zz


def solve(N=10, hz=0.0):
    H, mz, zz = build_hamiltonian(N=N, hz=hz)
    vals, vecs = eigsh(H, k=4, which="SA", tol=1e-13, maxiter=100000)
    order = np.argsort(vals)
    vals = vals[order]
    vecs = vecs[:, order]
    psi = vecs[:, 0]
    Mz = float(np.sum(np.abs(psi) ** 2 * mz) / N)
    resid = float(np.linalg.norm(H @ psi - vals[0] * psi))
    return vals, Mz, resid


if __name__ == "__main__":
    for hz in (0.0, 0.3):
        vals, mz, resid = solve(10, hz)
        print(f"hz={hz}")
        print("  E0=%.15f E1=%.15f gap=%.15f Mz=%.15f resid=%.3e" % (
            vals[0], vals[1], vals[1] - vals[0], mz, resid
        ))
        dense = np.linalg.eigvalsh(build_hamiltonian(10, hz=hz)[0].toarray())
        print("  dense E0/E1/gap:", "%.15f %.15f %.15f" % (dense[0], dense[1], dense[1] - dense[0]))
