# PT-PYI-IGFM-001 v0.1 — 公开复现说明

[主文、历史资料与研究边界](../igfm-entropy-ablation-20261214.md)

本地独立 Python/NumPy 匿名合成验证，非生产 PyIgnite C++ 内核；不包含真实族群、人类个体数据或历史参数拟合。2026-12-14 对原研究包解压、校验、独立重跑，9/9受校验文件均与原包一致。14/14程序检查通过。

## 运行

原实验使用 NumPy 2.3.5。在本目录执行：

```sh
python -m pip install numpy==2.3.5
python igfm.py
sha256sum -c SHA256SUMS
```

源码保持原包字节内容不变。此公开目录提交源码、原始 validation.json、复现说明及输出校验清单。6份CSV不单独提交静态副本，运行脚本即可生成。哈希是原实验环境输出的字节级参考，不保证不同操作系统或 NumPy 版本浮点结果、换行符完全一致。

| 生成文件 | 内容 |
|---|---|
| factorial.csv | 四个开关的16种全因子组合 |
| ablation.csv | 全模型减去关闭单变量的有符号差值 |
| shapley.csv | 16组合计算平均边际贡献 |
| sensitivity.csv | 75组预设参数网格 |
| status_counterfactual.csv | 身份随父/随母及对应独立分配基线 |
| monte_carlo.csv | 每组30万次抽样的理论联合概率误差 |
| validation.json | 14项程序自检、数值误差、版本 |

公开 SHA256SUMS 保留原源码、6个数值输出CSV及验证报告的8条原始哈希。内部 README.md 已改为公开复现说明，其原始归档 SHA-256 为 072399ddaad10dc7a21c53e9b02b8dfa66742874d9d70f43f44b87389a158fb5，不作为公开 README 的校验值。

验证仅涉及模型实现和概率计算，不验证历史因果关系。不曾运行生产PyIgnite内核或全仓CI，也无正式IRB审批。尊重人的自主、尊严和权利；不作人口排序、生育建议或祖源身份预测。

**Disclaimer：我们仅以此分析历史，并不以此揣测人类的未来。**
