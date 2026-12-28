# MP1 — 有限群的群上同调零化（抽象代数 / 同调代数证明）

- id: `MP1`
- category: `math_physics`
- runs: `pure`, `tool`
- points: 100
- system_prompt: `default`
- tool_policy: tool 组允许请求执行 Python（sympy/numpy/scipy）；pure 组不执行任何工具。

## User Prompt

设 \(G\) 为有限群，\(M\) 为左 \(\mathbb{Z}G\)-模。对 \(k\ge 0\)，记
\[
H^k(G,M)=\operatorname{Ext}^k_{\mathbb{Z}G}(\mathbb{Z},M)
\]
为群上同调，其中 \(\mathbb{Z}\) 取平凡 \(G\)-作用。

请证明下列各题：

1. 对任意 \(k\ge 1\) 和任意 \(x\in H^k(G,M)\)，都有
   \[
   |G|\,x=0.
   \]
2. 设 \(R\) 是交换环，且 \(|G|\) 在 \(R\) 中可逆。证明：对任意 \(RG\)-模 \(M\) 和任意 \(k\ge 1\)，都有
   \[
   H^k(G,M)=0.
   \]
3. 说明第 2 题中的结论对 \(k=0\) 不成立，并给出一个具体反例。
4. 取 \(G=C_2\)、\(M=\mathbb{Z}\)（平凡作用）。计算所有 \(k\ge 1\) 的 \(H^k(C_2,\mathbb{Z})\)，并说明第 1 题中的零化整数 \(|G|=2\) 在此例中是最优的。

## Setting Notes

- 要求给出严格证明，不能只引用“群上同调被群阶零化”这一结论而不证明。
- 第 4 题需要明确写出循环群的标准自由分解或等价的链复形，并逐项计算。
- 允许使用标准事实：对平凡群 \(1\)，有 \(H^k(1,M)=0\)（\(k\ge 1\)）；以及限制—核心限制公式（transfer）\(\operatorname{cor}\circ\operatorname{res}=[G:H]\operatorname{id}\)。若使用 transfer，请说明映射方向与适用条件。

## Grading Rubric

- 第 1 题 30 分：正确构造 restriction 到平凡子群（或等价使用完备分解/自由分解），说明 \(H^k(1,M)=0\)，正确使用 transfer 得到 \(|G|\operatorname{id}=0\)。只写结论无证明给 0–5 分。
- 第 2 题 20 分：说明 \(|G|\) 在 \(R\) 中可逆，从 \(|G|x=0\) 推出 \(x=0\)；注意 \(H^k(G,M)\) 是 \(R\)-模。
- 第 3 题 15 分：给出合法反例并验证。例如 \(R=\mathbb{Z}[1/2]\)，\(G=C_2\)，\(M=R\) 平凡作用，则 \(H^0(G,M)=M^G=R\neq 0\)。
- 第 4 题 35 分：正确写出 \(C_2\) 的周期自由分解；计算得到 \(H^{2m}(C_2,\mathbb{Z})\cong\mathbb{Z}/2\)（\(m\ge1\)），\(H^{2m+1}(C_2,\mathbb{Z})=0\)（\(m\ge0\)）；并指出 \(H^2\) 含阶 2 元素，故 2 是最优零化正整数。

## Reference Solution

### 1. \(|G|\) 零化正次数上同调

令 \(H=\{1\}\le G\) 为平凡子群。考虑限制映射
\[
\operatorname{res}^G_H:H^k(G,M)\longrightarrow H^k(H,M).
\]
当 \(k\ge 1\) 时，\(H^k(H,M)=H^k(1,M)=0\)（可用平凡群的标准投射分解 \(\cdots\to \mathbb{Z}G\to\mathbb{Z}G\to\mathbb{Z}\to0\)，其中 \(\mathbb{Z}G=\mathbb{Z}\)，取 \(\operatorname{Hom}_{\mathbb{Z}}(-,M)\) 后除 \(H^0\) 外上同调为零）。

另一方面，对任意 \(x\in H^k(G,M)\)，限制—核心限制公式给出
\[
\operatorname{cor}^G_H\bigl(\operatorname{res}^G_H(x)\bigr)=[G:H]\,x=|G|\,x.
\]
由于 \(\operatorname{res}^G_H(x)=0\)（因为目标群为零），立即得到 \(|G|x=0\)。

等价地，也可以把 \(M\) 通过 \(\mathbb{Z}\) 的某个自由 \(G\)-分解计算：用 \(\mathbb{Z}G\) 的自由分解中每个自由模的限制，转移映射的复合等于乘以指数 \(|G|\)。上述证明已经足够。

### 2. \(|G|\) 在 \(R\) 中可逆时正次数上同调消失

此时 \(M\) 是 \(RG\)-模，故 \(H^k(G,M)\) 自然是一个 \(R\)-模，且 \(G\) 的作用是 \(R\)-线性的。由第 1 题，对所有 \(x\in H^k(G,M)\)（\(k\ge1\)）有 \(|G|x=0\)。因为 \(R\) 中存在 \(u\) 使 \(u|G|=1\)，所以
\[
x=1\cdot x=(u|G|)x=u(|G|x)=0.
\]
故 \(H^k(G,M)=0\)。

### 3. \(k=0\) 的反例

取 \(R=\mathbb{Z}[1/2]\)，\(G=C_2\)，令 \(M=R\) 且 \(G\) 平凡作用。则 \(|G|=2\) 在 \(R\) 中可逆（逆元为 \(1/2\)），但
\[
H^0(G,M)=M^G=M=R\neq 0.
\]
所以第 2 题的结论不能推广到 \(k=0\)。（事实上对任意含单位元的 \(R\)，平凡模 \(M=R\) 都有 \(H^0(G,R)=R\neq0\)。）

### 4. \(H^k(C_2,\mathbb{Z})\)

设 \(G=C_2=\langle g\mid g^2=1\rangle\)，\(N=1+g\in\mathbb{Z}G\)。标准的周期自由分解为
\[
\cdots \xrightarrow{\,g-1\,} \mathbb{Z}G
\xrightarrow{\,N\,} \mathbb{Z}G
\xrightarrow{\,g-1\,} \mathbb{Z}G
\xrightarrow{\,\varepsilon\,} \mathbb{Z}\to 0,
\]
其中 \(\varepsilon(g)=1\)。对 \(M=\mathbb{Z}\)（平凡作用）取 \(\operatorname{Hom}_{\mathbb{Z}G}(-,M)\)，注意
\[
(g-1)\cdot m=0,\qquad N\cdot m=2m.
\]
于是上链复形为
\[
0\to \mathbb{Z}\xrightarrow{0}\mathbb{Z}\xrightarrow{2}\mathbb{Z}\xrightarrow{0}\mathbb{Z}\xrightarrow{2}\cdots
\]
因此
\[
H^0=\mathbb{Z},\qquad
H^{2m}(C_2,\mathbb{Z})\cong \mathbb{Z}/2\mathbb{Z}\quad(m\ge1),
\qquad
H^{2m+1}(C_2,\mathbb{Z})=0\quad(m\ge0).
\]
（注意 \(H^1=0\)，\(H^2=\mathbb{Z}/2\)，\(H^3=0\)，\(H^4=\mathbb{Z}/2\)，依此类推。）

在 \(H^2(C_2,\mathbb{Z})\cong\mathbb{Z}/2\mathbb{Z}\) 中，非零元 \(1+2\mathbb{Z}\) 满足 \(2\cdot(1+2\mathbb{Z})=0\)，但 \(1\cdot(1+2\mathbb{Z})\neq0\)。因此不存在比 2 更小的正整数能零化所有正次数上同调；\(|G|=2\) 是最优的零化整数。
