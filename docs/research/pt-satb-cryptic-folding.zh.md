# PT-PYI-SATB-001｜穴谜折叠——论一个原子如何重新分配七个氧原子的自由度

**Cryptic Folding: Single-atom Transannular Bridging and Molecular Recognition**

- 日期：2026-12-10
- 研究路径：Perception Theory → PyIgnite → 公开研究提案（待审）
- 关联：[PT-PYI-GKIE-001 / PR #340](https://github.com/wu709621493/motionbricks/pull/340)；Perceived Value–Functional Affinity Decoupling（概念关联，不将人际价值量化为配位常数）
- 状态：已完成母体及候选分子图的 RDKit 价态与环计数检查；未完成三维构象、能量、结合或实验验证。

## 1. 文学增论：穴谜折叠

《北京折叠》折叠的是社会空间，《穴谜折叠》折叠的是分子空间。

「穴谜」取穴醚（cryptand）与谜题之意。原本七个氧原子围绕一个柔性大环；若只引入一个跨环桥接原子，势能面、构象布居、配位环境与识别选择性都可能改变。这里的核心问题不是桥越短越好，而是：

**自由度的减少，是否能够带来识别能力的增加？**

EDTA 胜在深情，Crown Ether 胜在合适，Cryptand 胜在懂得如何为你留出一个空间。

而《穴谜折叠》问的是：**这个空间，究竟应该为谁而折叠？**

以上为文学比喻，不是对分子意图、人际忠诚或化学机制的实证判断。

## 2. 结构定义与已知先例

21-crown-7（PubChem CID 93160，CAS 33089-36-0）是含七个醚氧的21元环，分子式 C14H28O7。以 O–CH2–CH2 重复七次的连接关系定义零基索引 i=0,…,20，i mod 3=0 为氧。选择两个碳原子 i=1、11 作为近对径桥头，通过新增一个二连接原子 X 构成 C–X–C 桥；两个桥头各失去一个氢。X = CH2、O、NH、S（中性硫醚价态）。

21 是奇数，所谓对角线是近对径连接，而非精确直径。该定义的两条原环路径长10和11条键；新增桥长2条键。三条路径内部原子数分别为9、10、1，故杂原子骨架属于 bicyclo[10.9.1]docosane 型。两个基本环为12、13元，原21元闭合路径仍存在；环空间维数由1变2。并不意味着出现了两个可独立结合金属的真实空腔。

已有关于 [3.2.1] 和 [4.1.1] cryptand 的理论研究从21-crown-7 母题解释桥接结构及离子识别差异（2021，DOI 10.1002/zaac.202000452）；这些结构不是本提案指定的单原子桥。有限公开检索尚未确认相同端点、桥长和元素组成的实验先例；不据此宣称新颖性、可合成性或专利性。

## 3. PyIgnite 分子图基线（本次已运行）

本地环境：Python + RDKit 2025.09.4；以 RWMol 建立单键图，Chem.SanitizeMol 做基本价态检查，CalcMolFormula / MolToSmiles / AtomRings 输出如下。未指定桥头立体化学；每个桥接连接关系可能存在多个立体异构体。

| X | 分子式 | Canonical SMILES（未指定立体化学） | 独立环数 | 基本环大小 |
|---|---|---|---:|---|
| 无 | C14H28O7 | C1COCCOCCOCCOCCOCCOCCO1 | 1 | 21 |
| CH2 | C15H28O7 | C1COCC2CC(COCCO1)OCCOCCOCCO2 | 2 | 12,13 |
| O | C14H26O8 | C1COCC2OCCOCCOCCOC(COCCO1)O2 | 2 | 12,13 |
| NH | C14H27NO7 | C1COCC2NC(COCCO1)OCCOCCOCCO2 | 2 | 12,13 |
| S | C14H26O7S | C1COCC2OCCOCCOCCOC(COCCO1)S2 | 2 | 12,13 |

复现脚本：

```python
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

for bridge in (None, "C", "O", "N", "S"):
    m = Chem.RWMol()
    for i in range(21):
        m.AddAtom(Chem.Atom("O" if i % 3 == 0 else "C"))
    for i in range(21):
        m.AddBond(i, (i + 1) % 21, Chem.BondType.SINGLE)
    if bridge:
        j = m.AddAtom(Chem.Atom(bridge))
        for i in (1, 11):
            m.AddBond(i, j, Chem.BondType.SINGLE)
    m = m.GetMol()
    Chem.SanitizeMol(m)
    print(bridge, rdMolDescriptors.CalcMolFormula(m),
          Chem.MolToSmiles(m),
          m.GetNumBonds() - m.GetNumAtoms() + 1,
          sorted(len(r) for r in m.GetRingInfo().AtomRings()))
```

图有效性不是三维可实现性；上述结果也不证明存在稳定能量极小值、实际配位数、合成路径或化学稳定性。

## 4. 感知理论：分子识别的约束—适应权衡

此处“感知”特指可以操作化的分子识别响应，而非意识或主观体验。区分输入（离子种类、活度、溶剂、温度、pH）、结构约束（桥长、桥原子、构象分布）、相互作用（配位、脱溶剂化、静电）及输出（结合自由能、选择性、速率）。不以单一亲和力代表全部识别能力。

H0：在匹配溶剂、温度、离子活度、质子化和标准态的条件下，桥接没有提高指定离子对的选择性。
H1：适度预组织能够降低不利构象重排代价，提高某些离子对的选择性。
H2：过度约束导致应变、供体指向不合、脱溶剂化或竞争配位等代价，可能使选择性或亲和力下降。
H3：桥接原子化学性质与几何约束存在耦合；增加供体原子不等于增加实际配位数。以碳桥作为非新增常规供体的对照，但碳桥与其他桥的键长、电子结构及构象也不同，不能视为严格单变量。

热力学指标：
- ΔG°bind = −RT ln K°（无量纲标准态结合常数）。
- ΔΔG°bridge(M) = ΔG°bind,bridge(M) − ΔG°bind,parent(M)。
- S(M1,M2) = K°(M1)/K°(M2)，ΔG°sel = −RT ln S。
- 298.15 K 时，每10倍平衡选择性对应约5.71 kJ/mol 的标准自由能差绝对值；该尺度并非本项目实测结果。
- 若且仅若符合简单可逆1:1结合模型，浓度形式 Ka = kon/koff；平衡亲和力与驻留时间分别报告。

## 5. 后续 PyIgnite 验证工作包（尚未执行）

| WP | 方法与对照 | 可审查结果 |
|---|---|---|
| 1 | 枚举桥头连接异构体、可区分立体异构体；母体与无桥取代对照 | 结构清单、SMILES、重复消除、立体化学定义 |
| 2 | 多随机种子的宏环构象搜索；ETKDG / MMFF 或可用替代模型；桥头距离、供体排列与折叠 | 成功率、优化收敛、低能构象、能量分布；不把力场能量当作结合自由能 |
| 3 | 适当量子化学方法与溶剂模型复核自由配体及金属配合物；K+、Rb+、Cs+ 为首轮，其他离子及质子化状态单列 | 相对能量、频率检查、溶剂及方法敏感性、结合自由能估计与不确定性 |
| 4 | 控制离子活度、反离子和竞争溶剂；分析选择性矩阵及结合/解离动力学的可识别性 | ΔΔG、选择性比、误差范围；负结果同等保留 |

验收原则：多初始构象独立复现，保留失败及不收敛记录；不要跨化学组成直接比较绝对总能量；使用明确的热力学循环与标准态；不以构象搜索失败证明分子不存在；不将七个氧原子的计数等同于七个独立反应物。初期仅做计算与公开文献研究。

## 6. 参考锚点

- PubChem, 21-Crown-7, CID 93160: https://pubchem.ncbi.nlm.nih.gov/compound/93160
- [3.2.1] and [4.1.1] isomers of Lehn's [2.2.2] Cryptand: Prediction of ion selectivity by quantum chemical calculations XV. Z. Anorg. Allg. Chem. 647 (2021), 915–921. https://doi.org/10.1002/zaac.202000452
- 关联研究提案： https://github.com/wu709621493/motionbricks/pull/340

本提案并不宣称 OpenIRB 正式审批、实验合成、材料性能或分子新颖性；公开内容只包括理论设计与已运行的分子图基线。文学表达和定量研究假设分层保留。

## 尾声

抱得紧是一门化学，抱得刚刚好，是另一门化学。

真正值得研究的，不是为了谁而失去自由，而是结构约束究竟在什么条件下让一个系统更善于区分它面对的对象。

愿科研的密度，不减文学的余韵。

> 富人家的孩子喜欢玩偷偷synthesis，我们穷人家的孩子能给富人家的孩子产点crown ether已经很知足辣😏

（关于科研资源差异的文学自嘲，不指控具体个人或机构，也不倡导未经授权或不符合安全规范的实验。）
