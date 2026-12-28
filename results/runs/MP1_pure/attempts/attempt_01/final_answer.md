# 记号与所用标准事实

设 $G$ 为有限群，$n=|G|$，并记**范元素**
$$N=\sum_{g\in G}g\in \mathbb{Z}G .$$
对交换环 $R$，记群代数为 $RG$，$R\hookrightarrow Z(RG)$。平凡 $RG$-模记为 $R$（第 1 题中即 $R=\mathbb{Z}$，$G$ 作用平凡）。于是
$$H^k(G,M)=\operatorname{Ext}^k_{RG}(R,M).$$

下面只用以下标准事实（均可在同调代数教材中查到）：

* **(F1)** 若 $P$ 是投射（特别地自由）$RG$-模，则 $\operatorname{Ext}^k_{RG}(P,M)=0$ 对一切 $k\ge 1$；特别地 $\operatorname{Ext}^k_{RG}(RG,M)=0$。
* **(F2)** 固定 $M$ 时，$\operatorname{Ext}^k_{RG}(-,M)$ 是**加性反变函子**：对 $\varphi:A\to B$ 有 $\varphi^*:\operatorname{Ext}^k(B,M)\to\operatorname{Ext}^k(A,M)$，且 $(\varphi+\psi)^*=\varphi^*+\psi^*$，复合对应复合（反序）。因此 $(m\cdot\mathrm{id}_A)^*=m\cdot\mathrm{id}$（在 $\operatorname{Ext}^k(A,M)$ 上）。
* **(F3)** $\operatorname{Ext}^k_{RG}(A,M)$ 典范地是 $R$-模（$R$ 在 $RG$ 中心里），且由 $r\cdot\mathrm{id}_A$ 诱导的自乘 $r$ 恰为 $R$-模数乘 $r$。（理由：取投射消解 $P_*\to A$，$r\cdot\mathrm{id}_{P_*}$ 与 $r\cdot\mathrm{id}_A$ 的任意提升均链同伦，而 $r\cdot\mathrm{id}_{P_*}$ 在 $\operatorname{Hom}(P_*,M)$ 上就是数乘 $r$。）

---

# 1. 关键引理（范元素技巧）

**引理.** 定义
$$\iota:R\longrightarrow RG,\quad r\mapsto rN,\qquad \varepsilon:RG\longrightarrow R,\quad \textstyle\sum_g r_g g\mapsto \sum_g r_g .$$
则 $\iota,\varepsilon$ 都是 $RG$-模同态，且
$$\varepsilon\circ\iota=n\cdot\mathrm{id}_R .$$

**证明.** 对任意 $h\in G$，$hN=\sum_{g}hg=\sum_{g'}g'=N$（左乘 $h$ 置换 $G$）。故对 $r\in R$（$R$ 上 $G$ 作用平凡，$hr=r$）：
$$\iota(hr)=rN=r(hN)=h\iota(r),$$
加上显然的加性，$\iota$ 是 $RG$-线性。同理 $\varepsilon(hx)=\varepsilon(x)$，$\varepsilon$ 也是 $RG$-线性。又 $\varepsilon(\iota(1))=\varepsilon(N)=n\cdot 1_R$，故 $\varepsilon\iota=n\,\mathrm{id}_R$。$\square$

**定理（$|G|$ 零化正次上同调）.** 对任意 $k\ge 1$ 及任意 $RG$-模 $M$，有
$$n\cdot x=0\qquad\forall x\in H^k(G,M).$$

**证明.** 把 (F2) 用于 $\varepsilon\iota=n\,\mathrm{id}_R$：
$$n\cdot\mathrm{id}_{H^k(G,M)}=(n\,\mathrm{id}_R)^*=\iota^*\circ\varepsilon^* :
\operatorname{Ext}^k_{RG}(R,M)\xrightarrow{\ \varepsilon^*\ }\operatorname{Ext}^k_{RG}(RG,M)\xrightarrow{\ \iota^*\ }\operatorname{Ext}^k_{RG}(R,M).$$
由 (F1)，中间项 $\operatorname{Ext}^k_{RG}(RG,M)=0$（$k\ge1$），故复合为零算子，即 $nx=0$。$\square$

**第 1 题**即取 $R=\mathbb{Z}$（此时 $n=|G|$）：对任意 $k\ge1$ 与 $x\in H^k(G,M)$，$|G|\,x=0$。

（注：这正是"有限群的正次上同调是 $|G|$-零化挠群"的链层证明，等价于 $\operatorname{cor}\circ\operatorname{res}=[G:1]$ 的转移公式。）

---

# 2. $|G|$ 可逆时正次上同调全为零

设 $R$ 交换且 $n=|G|$ 在 $R$ 中可逆。

**证法一（由第 1 题的定理）.** 上面的定理对任意交换环 $R$ 成立（证明只用 (F1)(F2)，与 $R$ 无关）：$n\cdot x=0$ 对所有 $x\in H^k(G,M)$，$k\ge1$。而 $H^k(G,M)$ 是 $R$-模，$n$ 可逆，故
$$x=n^{-1}(nx)=0 .$$
所以 $H^k(G,M)=0$ 对一切 $k\ge1$。

**证法二（$R$ 是投射模）.** 令 $e=n^{-1}N\in RG$。由 $ge=N$ 知 $ge=e$，故 $r\mapsto re$ 是 $RG$-线性映射 $R\to RG$，且 $\varepsilon(e)=n^{-1}\varepsilon(N)=1$，即 $\varepsilon\circ(r\mapsto re)=\mathrm{id}_R$。于是平凡模 $R$ 是自由模 $RG$ 的直和项，从而是投射 $RG$-模。由 (F1)，$\operatorname{Ext}^k_{RG}(R,M)=0$ 对一切 $k\ge1$，即 $H^k(G,M)=0$。$\square$

---

# 3. $k=0$ 时结论不成立

$$H^0(G,M)=\operatorname{Hom}_{RG}(R,M)=M^G=\{m\in M: gm=m\ \forall g\in G\},$$
即不变子模，一般非零；上面的论证只用到 $\operatorname{Ext}^{>0}$ 的消失，对 $\operatorname{Ext}^0=\operatorname{Hom}$ 无能为力。

**具体反例.** 取 $R=\mathbb{Q}$（或 $\mathbb{Z}[\tfrac12]$，$|G|=2$ 在其中可逆），$G=C_2=\{1,\sigma\}$，$M=\mathbb{Q}$ 取平凡 $G$-作用。则 $M$ 是 $RG$-模，且
$$H^0(C_2,\mathbb{Q})=\mathbb{Q}^{C_2}=\mathbb{Q}\neq 0,$$
而由第 2 题 $H^k(C_2,\mathbb{Q})=0$ 对一切 $k\ge1$。故第 2 题的结论对 $k=0$ 不成立。

---

# 4. 计算 $H^k(C_2,\mathbb{Z})$

设 $G=C_2=\langle\sigma\mid\sigma^2=1\rangle$，$M=\mathbb{Z}$ 平凡作用，$n=2$，$N=1+\sigma$。

**(a) 周期自由消解.** 取 $P_i=\mathbb{Z}C_2$（秩 1 自由）对一切 $i\ge0$，微分交替为
$$d_1(1)=\sigma-1,\qquad d_2(1)=1+\sigma=N,\qquad d_3=d_1,\ d_4=d_2,\dots$$
即 $\cdots\xrightarrow{\ \sigma-1\ }\mathbb{Z}C_2\xrightarrow{\ N\ }\mathbb{Z}C_2\xrightarrow{\ \sigma-1\ }\mathbb{Z}C_2\to\mathbb{Z}\to0$。

验证正合性：$d_1(a+b\sigma)=(a-b)(\sigma-1)$，故 $\ker d_1=\mathbb{Z}(1+\sigma)=\operatorname{im}d_2$；又 $d_2(a+b\sigma)=(a+b)(1+\sigma)$，故 $\ker d_2=\mathbb{Z}(\sigma-1)=\operatorname{im}d_1$。于是这是 $\mathbb{Z}$ 的自由消解（周期 2）。

**(b) 对偶复形.** $\operatorname{Hom}_{\mathbb{Z}C_2}(\mathbb{Z}C_2,\mathbb{Z})\cong\mathbb{Z}$（$f$ 由 $f(1)$ 决定，且 $f(\sigma)=f(1)$，因目标平凡）。记 $f\leftrightarrow a=f(1)$：
* $d_1^*(f)(1)=f(\sigma-1)=f(\sigma)-f(1)=0$，故 $d^0=0$；
* $d_2^*(f)(1)=f(1+\sigma)=f(1)+f(\sigma)=2a$，故 $d^1=\times 2$；
* 由周期性，$d^2=0,\ d^3=\times2,\ \dots$

于是上同调复形为
$$\mathbb{Z}\xrightarrow{\ 0\ }\mathbb{Z}\xrightarrow{\ \times 2\ }\mathbb{Z}\xrightarrow{\ 0\ }\mathbb{Z}\xrightarrow{\ \times 2\ }\mathbb{Z}\to\cdots$$

**(c) 结果.**
$$H^1=\ker(\times2)/\operatorname{im}0=0,\quad H^2=\ker 0/\operatorname{im}(\times2)=\mathbb{Z}/2\mathbb{Z},$$
$$H^3=\ker(\times2)/0=0,\quad H^4=0/2\mathbb{Z}=\mathbb{Z}/2\mathbb{Z},\ \dots$$

$$\boxed{\,H^k(C_2,\mathbb{Z})\cong\begin{cases}\mathbb{Z}/2\mathbb{Z}, & k\ \text{偶},\ k\ge 2,\\[2pt] 0,& k\ \text{奇}.\end{cases}}$$

（核对：$H^1=\operatorname{Hom}(C_2,\mathbb{Z})=0$；$H^2$ 由泛系数定理 $\operatorname{Ext}(H_1,\mathbb{Z})\oplus\operatorname{Hom}(H_2,\mathbb{Z})=\operatorname{Ext}(C_2,\mathbb{Z})=\mathbb{Z}/2$，与上法一致。）

**(d) $|G|=2$ 的最优性.** 对每个偶数 $k\ge2$，$H^k(C_2,\mathbb{Z})\cong\mathbb{Z}/2\mathbb{Z}\neq0$，其指数（所有元素阶的最小公倍数）恰为 $2$。故零化整数不能小于 $2$：任何 $d<2$ 的正整数（即 $d=1$）都不能零化这些非零类。换言之，第 1 题中 $|G|$ 作为普适零化因子在此例中是**最优（最小可能）**的；对奇数 $k$ 群为零，任何整数都零化它，故最坏情形由偶次给出。

（附注：一般地，对 $m$ 阶循环群 $C_m$ 用同样的周期消解可得 $H^{2i-1}(C_m,\mathbb{Z})=0$、$H^{2i}(C_m,\mathbb{Z})\cong\mathbb{Z}/m$（$i\ge1$），$m=2$ 即上式。）