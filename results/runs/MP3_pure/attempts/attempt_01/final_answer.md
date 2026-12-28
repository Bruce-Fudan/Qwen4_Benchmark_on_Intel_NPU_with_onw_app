以下按 5 个问题作答。

---

## 1. 核心概括（≤150 字）

问题：用矩阵向量积估 PSD 矩阵迹。机制：Nyström 取主谱，残差用方差缩减 Hutchinson。已证明：\(m\gtrsim \varepsilon^{-2}r_s(A)\log(1/\delta)\) 保证相对误差与置信度；秩 \(r\) 时另给 \(r\) 界。实验观察：合成矩阵上平均误差等优于对照。

---

## 2. 数值代入与证据边界

Theorem 1.1 的充分条件为  
\[
m\ge C\,\varepsilon^{-2}\,r_s(A)\log(1/\delta).
\]
代入 \(C=4,\ r_s(A)=25,\ \varepsilon=0.05,\ \delta=0.01\)：

\[
\varepsilon^{-2}=0.05^{-2}=400,
\]
\[
\log(1/\delta)=\ln(100)\approx 4.605170186.
\]

因此
\[
m_{\min}
=4\cdot 400\cdot 25\cdot \ln(100)
=40000\cdot 4.605170186
\approx 184206.807.
\]

由于 \(m\) 是矩阵向量积次数，取整数下界：
\[
\boxed{m\ge 184207.}
\]

与实验设置比较：\(n=10^4,\ m=200\)。

\[
\frac{m_{\min}}{200}\approx \frac{184207}{200}\approx 921.0,
\]
\[
\frac{200}{m_{\min}}\approx 1.085\times 10^{-3}\approx 0.1085\%.
\]

又
\[
\frac{m_{\min}}{n}\approx \frac{184207}{10^4}\approx 18.42,
\]
而实验的
\[
\frac{m}{n}=2\%.
\]

结论：**不能**据此支持“实际中 \(m=200\) 已经足够”的一般性结论。原因：

1. Theorem 1.1 给的是**充分条件**，不是必要条件；计算表明在给定参数下 \(m=200\) 远未达到该充分条件，但并未证明 \(m=200\) 一定失败。
2. 实验只报告 50 次独立试验的**平均相对误差** \(0.041\)，没有报告每次试验误差、失败概率、置信区间或 \(\delta\)。平均值低于 \(0.05\) 不等于高概率 \(|\text{error}|\le 0.05\)。
3. 实验矩阵是特定合成谱：\(n=10^4,\ r_s=25,\ \kappa=10^6\)，含 planted outlier；这不能外推到任意 PSD 矩阵。
4. 在题设 \(C=4\) 下，理论下界约为 \(1.84\times 10^5\)，而实验只用 \(200\)，说明要么常数/分析很松，要么实验并未在检验该定理的概率保证。仅凭摘要无法区分。

---

## 3. 定理 1.2 是否构成实质改进？

设 \(A\) 的非零特征值为
\[
\lambda_1\ge \lambda_2\ge \cdots \ge \lambda_r>0,\qquad \lambda_1=\|A\|_2.
\]
则
\[
r_s(A)=\frac{\operatorname{tr}(A)}{\|A\|_2}
=\frac{\sum_{i=1}^r \lambda_i}{\lambda_1}.
\]
因为每个 \(\lambda_i\le \lambda_1\)，所以
\[
\sum_{i=1}^r \lambda_i\le r\lambda_1,
\]
从而
\[
\boxed{r_s(A)\le r=\operatorname{rank}(A).}
\]
等号成立当且仅当所有非零特征值相等，即 \(\lambda_1=\cdots=\lambda_r\)。

因此，在相同或可比常数意义下，按 \(\operatorname{rank}(A)=r\) 给界通常**不优于**按稳定秩 \(r_s(A)\) 给界。事实上：

- 若 \(r_s(A)=r\)，两者同阶；
- 若谱衰减，\(r_s(A)<r\)，Theorem 1.1 的 \(r_s\) 界更小；
- Theorem 1.2 的 \(r\) 界要成为改进，需要
  \[
  C' r < C r_s(A),
  \]
  即
  \[
  \frac{C'}{C}<\frac{r_s(A)}{r}\le 1.
  \]
  摘要没有给出 \(C,C'\) 的可比大小，也没有说明该类低秩矩阵中 \(r_s(A)/r\) 的下界，因此不能从给定关系推出 Theorem 1.2 实质更优。

结论：**仅凭 \(r_s(A)\le \operatorname{rank}(A)\)，Theorem 1.2 不构成相对 Theorem 1.1 的实质样本复杂度改进。** 它至多在某些特定矩阵类或常数显著更小时才可能改善；摘要本身不足以支持这一点。

---

## 4. “Dimension-free” 的含义与边界

“Dimension-free” 在这里应理解为：**样本复杂度公式中没有显式因子 \(n\)**。它不等于对 \(n\) 完全无关，因为量
\[
r_s(A)=\frac{\operatorname{tr}(A)}{\|A\|_2}
\]
本身可以随 \(n\) 增长，且
\[
r_s(A)\le \operatorname{rank}(A)\le n.
\]

例如取固定 \(\varepsilon,\delta\)，令
\[
A_n=I_n.
\]
则
\[
\operatorname{tr}(A_n)=n,\qquad \|A_n\|_2=1,\qquad r_s(A_n)=n.
\]
于是 Theorem 1.1 要求
\[
m\ge C\varepsilon^{-2} n\log(1/\delta)=\Theta(n).
\]
所以所需 \(m\) 可以与 \(n\) 同阶。更一般地，取
\[
A_n=\operatorname{diag}(\underbrace{1,\dots,1}_{\lfloor \alpha n\rfloor},0,\dots,0)
\]
也有 \(r_s(A_n)=\lfloor \alpha n\rfloor\)，从而 \(m=\Theta(n)\)。

因此，“dimension-free” 只是说**没有显式 \(n\) 因子**；最坏情况下仍可通过 \(r_s(A)\) 或 rank 获得 \(\Theta(n)\) 依赖。

“不显式依赖 \(\kappa(A)\)”也**不等于**“对任意病态矩阵都容易估计”。原因：

- 该保证是相对于 \(\operatorname{tr}(A)\) 的相对误差。极小特征值若对迹几乎没有贡献，确实不需要被分辨；此时即使 \(\kappa\) 很大，\(r_s\) 也可能很小。
- 但若病态来自许多仍对迹有贡献的特征值，\(r_s(A)\) 会很大，所需 \(m\) 也会大。

例如令 \(M\) 很大，
\[
A=\operatorname{diag}(\underbrace{M,\dots,M}_{n/2},\underbrace{1,\dots,1}_{n/2}).
\]
则
\[
\lambda_{\max}=M,\qquad \lambda_{\min}=1,\qquad \kappa(A)=M,
\]
而
\[
\operatorname{tr}(A)=\frac n2(M+1),\qquad
r_s(A)=\frac{(n/2)(M+1)}{M}
=\frac n2\left(1+\frac1M\right)\sim \frac n2.
\]
所以当 \(M\to\infty\) 时，\(\kappa(A)\) 任意大而所需 \(m\) 仍为 \(\Theta(n)\)。这说明“无显式 \(\kappa\)”不等价于“任意病态都容易”。

---

## 5. 实验与外推的批判；稳健性对照实验设计

仅凭摘要，至少有以下无法判断或影响可靠性的点：

1. **理论与实验数量级不一致。** 在题设 \(C=4\) 下，Theorem 1.1 对 \(r_s=25,\varepsilon=0.05,\delta=0.01\) 给出 \(m\ge184207\)，而实验只用 \(m=200\)。摘要未说明实验对应哪个 \(\varepsilon,\delta\)，也未解释这一巨大差距。
2. **只报告平均相对误差。** 50 次试验的平均误差 \(0.041\) 不能给出高概率保证；没有失败概率、分位数、置信区间或逐次误差，无法判断尾部风险。
3. **谱生成细节不足。** “power-law decaying spectra with a planted outlier” 未给出具体指数、尺度、outlier 间隔、随机正交基分布等；这些会显著影响 Nyström 阶段效果。
4. **算法拆分未说明。** 总 \(m=200\) 中 \(m_1,m_2,k\) 如何分配不清楚；Nyström 秩 \(k\) 与残差 Hutchinson 的预算比例可能决定结论。
5. **计算成本未被实验验证。** 摘要称额外成本 \(O(nm\log n+m^3)\)，但没有报告墙钟时间、内存或 \(m_1,m_2\) 对常数的影响。

一个检验 NHS 对病态谱是否稳健的对照实验可这样设计：

### 矩阵谱

固定 \(n=10^4\)，取随机正交矩阵 \(Q\)，令
\[
A=Q\Lambda Q^\top.
\]

第一组：固定有效维数、改变 \(\kappa\)。取 \(s=25\)，对
\[
p\in\{6,8,10,12\}
\]
设
\[
\lambda_i=
\begin{cases}
1,& i\le s,\\
10^{-p},& i>s.
\end{cases}
\]
则
\[
\kappa(A)=10^p,
\]
且尾部对迹的贡献为
\[
(n-s)10^{-p}.
\]
例如 \(p=6\) 时约为 \(9975\cdot 10^{-6}\approx 0.009975\)，故
\[
r_s(A)=s+(n-s)10^{-p}\approx 25.01,
\]
基本保持 \(r_s\approx25\)。

第二组：病态且高稳定秩。取 \(M=10^6\)，
\[
\lambda_i=
\begin{cases}
M,& i\le n/2,\\
1,& i>n/2.
\end{cases}
\]
此时
\[
\kappa(A)=M,\qquad r_s(A)\approx n/2,
\]
用于检验“大 \(\kappa\) 且 \(r_s\) 大”时是否仍需大量矩阵向量积。

第三组：幂律谱 \(\lambda_i\propto i^{-\alpha}\)，取 \(\alpha\in\{0,0.5,1,2\}\)，记录对应的 \(r_s(A)\) 与 \(\kappa(A)\)。

### 对比算法

在完全相同的矩阵向量积预算下比较：

1. NHS；
2. Hutch++；
3. 标准 Hutchinson estimator，最好分别用 Gaussian 和 Rademacher 向量；
4. 如可能，加一个只用 Nyström 不加残差修正的 baseline，以分离两阶段贡献。

对 NHS 额外测试不同 \(m_1:m_2\) 拆分，例如 \(1:1,1:3,3:1\)。

### \(m\) 的取值

取共同预算网格
\[
m\in\{50,100,200,400,800,1600,3200\},
\]
并对一个设置追加 \(m=184207\)，对应 \(r_s=25,\varepsilon=0.05,\delta=0.01,C=4\) 的理论充分条件。若检验维度依赖，再取
\[
n\in\{10^3,10^4,10^5\},
\]
分别保持 \(r_s\) 固定为 25，以及令 \(r_s=\Theta(n)\)。

### 评价指标

用精确 \(\operatorname{tr}(A)=\sum_i\lambda_i\) 作为基准，报告：

1. 平均相对误差；
2. 中位数和 95 分位相对误差；
3. 相对误差标准差，以及相对 Hutch++ 的方差降低倍数；
4. 失败概率
   \[
   \Pr\left(\frac{|\widehat{\operatorname{tr}}(A)-\operatorname{tr}(A)|}{\operatorname{tr}(A)}>0.05\right);
   \]
5. 误差随 \(m\) 的经验衰减斜率；
6. 墙钟时间、内存和总矩阵向量积次数；
7. 对每个谱族同时记录 \(r_s(A)\) 与 \(\kappa(A)\)，检验失效是否随 \(\kappa\) 出现，还是随 \(r_s(A)\) 出现。

这样可以把“病态程度 \(\kappa\)”与“需要分辨的谱质量 \(r_s(A)\)”分开，从而检验 NHS 的稳健性来源。