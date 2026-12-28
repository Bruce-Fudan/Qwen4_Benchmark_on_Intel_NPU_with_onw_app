设 \(o=|G|\)。

**1.** 取包含映射 \(i:\{1\}\hookrightarrow G\)。群上同调中的限制—转移公式给出
\[
\operatorname{cor}_G^{\{1\}}\circ \operatorname{res}_G^{\{1\}}
= o\cdot \mathrm{id}
\quad\text{on }H^k(G,M).
\]
但当 \(k\ge 1\) 时，平凡群的上同调
\[
H^k(\{1\},M)=0
\]
因为 \(\mathbb Z\) 已经是平凡群的投射分辨。于是对任意 \(x\in H^k(G,M)\)，\(k\ge1\)，有
\[
o\,x=\operatorname{cor}(\operatorname{res}(x))=0.
\]

**2.** 令 \(\eta=\sum_{g\in G} g\)，并令
\[
e=\frac1o\eta\in RG.
\]
由于 \(o\) 在 \(R\) 中可逆，\(e\in RG\)。对任意 \(h\in G\)，有 \(h e=e\)。因此映射
\[
s:R\longrightarrow RG,\qquad s(r)=re
\]
是 \(RG\)-模同态，其中 \(R\) 取平凡 \(RG\)-作用。又增广映射 \(\varepsilon:RG\to R\) 满足
\[
\varepsilon(s(1))=\varepsilon(e)=1.
\]
所以 \(s\) 分裂 \(\varepsilon\)，即 \(R\) 是 \(RG\)-模 \(RG\) 的直接和项，从而 \(R\) 是投射 \(RG\)-模。故对任意 \(RG\)-模 \(M\) 与 \(k\ge1\)，
\[
H^k(G,M)=\operatorname{Ext}^k_{RG}(R,M)=0.
\]

**3.** \(k=0\) 时
\[
H^0(G,M)=M^G,
\]
一般不为零。反例：取 \(G=C_2\)，\(R=\mathbb F_3\)，则 \(|G|=2\) 在 \(\mathbb F_3\) 中可逆。令 \(M=\mathbb F_3\) 为平凡 \(RG\)-模。此时
\[
H^0(G,M)=M^G=\mathbb F_3\neq 0.
\]
所以第 2 题的消失结论不能推广到 \(k=0\)。

**4.** 设 \(G=\langle t\rangle\cong C_2\)，记
\[
N=1+t.
\]
有标准周期分辨
\[
\cdots \xrightarrow{\,t-1\,} \mathbb ZG
\xrightarrow{\,N\,} \mathbb ZG
\xrightarrow{\,t-1\,} \mathbb ZG
\xrightarrow{\,\varepsilon\,} \mathbb Z\to 0,
\]
其中从右往左依次是 \(P_0=P_1=P_2=\cdots=\mathbb ZG\)，且微分交替为 \(t-1\) 与 \(N\)。其正合性由
\[
(t-1)\mathbb ZG=\ker\varepsilon,\qquad
\ker(t-1)=(1+t)\mathbb ZG=\operatorname{im}N,\qquad
\ker N=(1-t)\mathbb ZG=\operatorname{im}(t-1)
\]
给出。

应用 \(\operatorname{Hom}_{\mathbb ZG}(-,\mathbb Z)\)。因
\[
\operatorname{Hom}_{\mathbb ZG}(\mathbb ZG,\mathbb Z)\cong \mathbb Z
\]
由 \(1\mapsto c\) 给出，而 \(t-1\) 对应零映射、\(N=1+t\) 对应乘以 \(2\)，所以余链复形为
\[
\mathbb Z \xrightarrow{0} \mathbb Z
\xrightarrow{\times 2} \mathbb Z
\xrightarrow{0} \mathbb Z
\xrightarrow{\times 2} \mathbb Z\to\cdots .
\]
于是
\[
H^{2r-1}(C_2,\mathbb Z)=0\quad(r\ge1),
\]
且
\[
H^{2r}(C_2,\mathbb Z)\cong \mathbb Z/2\mathbb Z\quad(r\ge1).
\]
也就是说，对所有 \(k\ge1\)，
\[
H^k(C_2,\mathbb Z)\cong
\begin{cases}
\mathbb Z/2\mathbb Z,& k\ \text{为正偶数},\\[2mm]
0,& k\ \text{为奇数}.
\end{cases}
\]
作为对照，\(H^0(C_2,\mathbb Z)=\mathbb Z\)。

取 \(x\in H^2(C_2,\mathbb Z)\cong\mathbb Z/2\mathbb Z\) 的非零元。第 1 题给出 \(2x=0\)，但 \(x\) 的阶恰为 \(2\)，所以不能把零化整数改进为 \(1\)。因此在此例中第 1 题的零化整数 \(|G|=2\) 是最优的。