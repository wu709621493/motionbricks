# PT-PYI-CPLA-001 | Recursive Reference & Linguistic Asymmetry
## 当引用数量不再等于证据数量：面向科学文献综述的证据溯源与多语种检索审计
2026-12-08 · Perception Theory × PyIgnite · Methods proposal (draft)

### Abstract
Citation visibility, the number of citation paths, and the number of independent observations are distinct quantities. Repeated citations can amplify a scientific claim without generating independent data. Language and database selection may further limit discovery of relevant independent findings, including counterevidence. We propose a claim-level provenance audit and a controlled multilingual retrieval comparison. The accompanying NumPy fixture validates deduplication, uncertainty handling and equal-budget comparisons; it does not estimate real-world bias or establish misconduct.

### 1. 立论与文献证据
文献数量、引用路径数量、独立证据数量是三个不同变量。英语作为科学通用语言可以降低跨语言交流成本；与此同时，语言能力、数据库收录和检索策略的不对称可能导致非英语证据的可见性降低。两种现象可能交互，但不能据此假设任何特定期刊、作者、语种或机构存在故意操纵，更不能将引用链长本身视为学术不端。
- Greenberg (2009), BMJ 339:b2680. 对一个特定生物医学命题追踪242篇论文及220,553条支持性引用路径，发现重复放大、遗漏反证和引用含义变化。该研究检验的是特定命题的传播与权威形成，而非整个学界的不端率。https://doi.org/10.1136/bmj.b2680
- Amano et al. (2021), PLOS Biology 19:e3001296. 保护生物学案例显示非英文文献能增加独特的本地情境证据；不能直接推广效果量到其他学科。https://doi.org/10.1371/journal.pbio.3001296
- Amano et al. (2023), PLOS Biology 21:e3002184. 908名环境科学研究者调查发现非英语母语研究者在多项科研活动中付出更多努力；非随机调查样本及自报时间有局限。https://doi.org/10.1371/journal.pbio.3002184
- Céspedes et al. (2025), Evaluating the linguistic coverage of OpenAlex. 对6836篇文章的人工验证及数据库比较提示索引覆盖与语言元数据质量都需要核验。https://doi.org/10.1002/asi.24979
- Pradier, Céspedes & Larivière (2026), JASIST 77:699–713. 对87,577,942篇出版物及1,480,570,087条参考文献的分析显示：Dimensions所收录出版物的英文占比从1990年的93.86%降至2023年的85.52%，并观察到同语种引用偏好。这既说明语言集中仍明显，也反驳其必然持续加剧的推断。数字的分母是研究使用的数据库及时间窗，而非全部科学出版物。https://doi.org/10.1002/asi.70055

### 2. Claim-level Citation Provenance Audit
以可证伪的命题为单位（对象、干预、比较、指标、时间、条件），不是以作者或期刊声望为单位。每个记录保存 DOI/稳定ID、版本、发表日期、全文语言、索引来源、引用句及被引原文定位、研究设计、数据来源及复用/重叠关系、证据方向（支持、挑战、混合、中性）、证据范围和质量限制。仅将已核实与命题有关的引文建立为图边；未核实边显式标记。同行评审、综述、理论工作可以提供真正的论证价值，但不自动增加独立实证数据。
- 将引用边与数据来源边分开。跨语种翻译、预印本和正式版、共享队列或完全复用数据须映射到经人工核实的证据根。部分样本重叠记录为依赖关系及比例/不确定度，不强行认定独立或完全相同；当前程序不估计部分重叠，应暂列未决。
- 遍历命题相关图，报告可确认根、反证根、未核实边、缺失文献、无根叶节点、方向不一致与循环。正常按版本及时间排列的引用网络通常是有向无环图；传播链或多个综述汇聚到同一数据根即足以形成放大，不需要真正的闭环。循环也可能是版本归并错误，不表示不端。
- Seed-to-root ratio = 去重入口文献数 / 经人工指定的唯一数据根数，仅在本次指定图无未决且分母非零时输出，否则 null。该比值不是独立性的证明，也不是质量分数或支持强度。分子、分母、反证和未决项单独呈现；不把挑战与支持混成净票数。相同数据可有不同解释，需复核命题与分析条件。
- 另建立限定词漂移编码：假说/关联/因果、样本与物种、效应方向、统计不确定性、例外及否定词。两名审阅者独立比对原始语句，裁决冲突；不自动从文本相似度判定真伪。撤稿、修订及数据链接保留版本和核验日期。

### 3. Multilingual Evidence Retrieval Audit
H1: 单语言检索与多语种检索在同样筛查预算下的独立证据召回可能不同；H2: 文献计数与数据根计数的差值可能随语种和索引策略变化。两者均为双向假说，接受零结果、反向结果和学科异质性，不将相互作用当作已证实。
- 冻结命题、日期范围、纳排标准、数据库版本、检索式与记录筛查预算。A组英文检索和英文全文限定；B组预先规定英文及其他语种并采用等量候选记录筛查预算；另外报告相同工时预算下的比较。分层控制数据库覆盖（同数据库改变语言条件；再跨数据库对照），区分检索词语言、元数据语言及全文语言。记录翻译与检索成本，不把英文摘要等同英文全文。
- 各语种使用同行复核的术语表和原文检索式；去重按文章版本及证据根进行。对照臂包括译文重复而不新增独立证据、确有新根、非英文检索遗漏更多证据；同一纳排及质量规则，不因语言改变证据权重。无法获取全文、语义不确定及机器翻译失败显式保留。
- 构建有限且独立审阅的参考证据集合，记录检索来源和盲区；它不是全世界真值。以唯一根召回率及其差（百分点）为主候选终点；辅以新增挑战根、命题结论变化、筛查工时、翻译一致性、全文可获取率。若无可信参考集，只报告确认的新增根及未决，不虚报绝对召回。
- 真实研究以命题为分析单位；预注册学科/年代分层、抽样及功效、主要终点、多重比较及缺失处理；用命题层配对或聚类置信区间，不把同一引用路径视作独立样本。盲评隐藏可识别的作者、期刊、引文数及非必要语言标签；原文质量核验由有相应语言能力的复核者承担，不伪造语句或翻译。公开合成题不能作为正式盲测题。

### 4. PyIgnite independent benchmark
Run: python tools/pyignite/citation_language_benchmark.py (Python + NumPy).
Output: docs/results/pt-pyi-cpla-001.json. Synthetic only. Four入口文献共用一个根（4:1），两个独立数据根对照（2:2）；等量筛查6篇的构造案例中，2/5与5/5的根召回率分别为40%和100%（+60个百分点）；零增益与负增益分别为0及-20个百分点。18项断言全部通过，两次本地输出逐字节一致。图遍历使用迭代算法，计数比较使用NumPy；没有调用生产PyIgnite内核，没有真实检索、效应量估计或硬件性能声明。输入中的根身份、相关性和方向由人工预先判定，算法不能自己证实数据独立性或引用语义。

### 5. OpenIRB boundary and review gate
本次仅公开科学方法学、公开文献来源及人工合成数据；不含任何非公开研究材料、个人指控或个人数据。未招募参与者，未获得正式IRB批准或豁免。若将来进行真人认知盲测，应独立伦理审查、知情同意与数据最小化；若实施真实文献审计，遵守数据库访问与版权条件，记录证据及更正，不发布未经复核的个人不端判定。待审：独立语言复核、证据根标注一致性、抽样与功效、真实数据验证、生产内核适配。Draft PR only; no merge requested.

**科学上的可见性不等于证据上的独立性。没有读到的研究，不等于不存在；被重复引用的研究，也不等于被重复验证。**
