# PT-PYI-001 — 跨体系感知与表现迁移：PyIgnite 探索性基准实验

2026-12-07 | Perception Theory × PyIgnite | OpenIRB 证据边界记录（非正式伦理审批）

## 研究问题

由姚明、易建联跨联赛案例启发：区分主体能力、体系兼容性、资源约束及评价方式。篮球部分仅为启发性类比，未收集球员个人资料，未做人体实验；本实验不能解释任何运动员的表现或识别因果效应。既不把兼容性问题草率诊断为能力问题，也不把能力问题全部归咎于兼容性。

## 方法与证据

- 源码基线 commit 1d02ac9a6e70df22dc336bb6c567169ee467bf15；kernels.cpp 与 kernels.h 的 Git blob 分别为 dcd39d0fa916ab59cae2298cb24b114203e42d8d、7bf50909cfb881337bcef43c028b594ef3e696d3。本地无法解析 GitHub 网络地址，故从连接器获取源文本，手工复原并核对 Git blob 后编译，未更改生产内核。
- Linux x86_64，GCC 14.2，Python 3.13.5，NumPy 2.3.5，PyTorch 2.10.0+cpu。编译标志与现有 host 库一致。线程环境设为 1，PyTorch intra/inter-op 均为 1；未验证 BLAS 线程实际配置、CPU 频率/亲和性或独占性。
- 固定种子 20261207；每一形状的同一有限 FP32 输入与权重，比较 Torch、NumPy 数学等价实现及真实 private C ABI scalar/fused，另测试 fused 每 8 行分块。参考为 Torch functional 等价实现，另以相同 FP32 输入权重转换 FP64 计算核对 FC；非完整 public API 或 G1 权重验证。
- atol=rtol=2e-5，逐元素比较；每路径 3 次预热、15 次顺序计时，报告中位数和全部样本。速度比 R=Torch 中位耗时/目标中位耗时。不能把速度与数值通过率合并成单一分数。
- timing 包含各路径不同的 Python、ctypes、验证与分配开销，NumPy 数学实现不是 PyIgnite public NumPy API；无随机交错测量或独立进程重复，不可用于精确生产速度排名。小形状/大形状同时改变行数和层宽，不可将差异仅归于 batch size。

## 已观察结果

| FC 路径 | 1×32 / 64 / 64 / 16 (μs) | 64×128 / 256 / 256 / 64 (μs) |
| --- | ---: | ---: |
| Torch | 13.066 | 109.773 |
| NumPy | 12.335 | 364.201 |
| Native scalar | 49.301 | 4383.992 |
| Native fused | 12.304 | 4155.200 |
| Native fused chunk8 | 12.440 | 4587.552 |

FC 全部 10 行通过（其中 2 行是 Torch 自比较，实际 8 个迁移对照均通过），对 FP64 也全部通过；最大 native 对 Torch 绝对差 1.1920928955078125e-6。大形状 fused 速度比 0.026418，而小形状 1.061931；小规模差异约 6%，不足以证明普遍加速。大形状分块使显式 scratch 从 131072 字节降到 16384 字节（8倍缩减），中位耗时增加约 10.4%，误差指标不变；scratch 是按分配形状计算的字节数，不是实测 RSS 或总内存。

| PE (n,d) | 最大绝对差 | Torch μs | Native μs | 本地判定 |
| --- | ---: | ---: | ---: | --- |
| 17,32 | 5.960464477539063e-8 | 27.378 | 4.112 | PASS |
| 256,512 | 7.621943950653076e-6 | 168.675 | 386.396 | PASS |
| 4096,64 | 1.52587890625e-5 | 406.238 | 770.230 | PASS |

长序列 PE 本地通过，但旧环境的严格失败是独立证据，见 docs/pyignite.md、docs/results/pyignite_legacy_20261112/strict-parity.json 与 PR #97。此次没有修改容差或 generator，也未重跑历史失败环境，不能宣称问题已修复。未执行整套 PyIgnite 单元测试或硬件跨平台测试。

## 感知理论结论与下一轮设计

仅对本次合成工作负载：数值一致与资源/性能迁移是不同评价维度。固定同一权重输入时，分块体现 scratch 与耗时取舍。下一轮应固定层宽分别扫描 rows=1,8,32,64,128，再固定行数扫描层宽；控制 dtype、编译器、BLAS、CPU 频率和线程，随机交错顺序、独立进程复现，并测 RSS 与公有 API。不同架构/版本应分别记录，不以总体 PASS 覆盖历史 FAIL。保持原始结果与失败证据不覆盖。不得由工程结果反推球员能力、媒体影响或球队决策的因果关系。

## 复现

从仓库根目录在安装 NumPy、PyTorch 与 C++17 编译器的 Linux/macOS 环境运行：

    python tools/pyignite/transfer_benchmark.py --output /tmp/pt-pyi-001.json

原始结果：[pt-pyi-001.json](../results/pt-pyi-001.json)。脚本在临时目录构建库，不覆盖原有 PyIgnite 库，不安装依赖或更改生产路径；它是探索性记录而非 CI gate。
