# 敦促 Python 改进参数术语与命名惯例：从 kwargs 到 specifications

**English title:** A Call for Immediate Improvement of Python Parameter Terminology and Naming Conventions

日期：2026-12-12  
性质：公开倡议；感知理论（Perception Theory）下的递归式语言偏置（RLB）与隐式语义参数展开（ISS）候选案例。

## 1. 问题

英语中的 argument 可以表示争论、论证或函数调用中传入的实参。Python 中的 keyword argument 有明确的技术定义，但对于尚未接受编程训练的人而言，尤其是非英语母语者，这种多义性及其缩写 kwargs 增加了理解术语的步骤。是否增加学习成本、增加多少，需要通过实验验证。

Python 的 **kwargs 是惯用命名，而不是关键字。真正具有语法意义的是函数定义中的 **name；它将未绑定到其他正式参数的关键字实参收集为字典。调用中的 **mapping 则是解包操作。改用领域相关的名字无需修改解释器。

例如：

```python
def manufacture(product, **kwargs):
    return product, kwargs

def manufacture_with_specifications(product, **specifications):
    return product, specifications

assert manufacture("高精度铣床", positioning_accuracy_um=2) == (
    manufacture_with_specifications("高精度铣床", positioning_accuracy_um=2)
)
```

这里的 2 μm 只是示例目标，不是已达到的精度，也不是完整的机床验收标准。两个函数仅返回请求数据，不控制设备。

## 2. 从“制造”到“智造”

“麻烦你制造一台高精度铣床”与“麻烦你智造一台高精度铣床”相差一个汉字，却未必有相同的任务定义。

“智造”可能表示智能设计、生产过程自适应、自动质检或产品本身具备智能功能。如果不声明额外规格及验收方法，接收者无法从动词本身确定交付要求。

```python
def manufacture(product, **specifications):
    return {"product": product, "specifications": specifications}

def smart_manufacture(product, **specifications):
    return manufacture(product, **specifications)

assert smart_manufacture("高精度铣床") == manufacture("高精度铣床")
```

在此反例中，改名没有改变行为。真实的智能制造可以有实质技术内容；本倡议要求将其内容显式化，而非否定智能制造。

如果是工程规格，应列出单位、允许误差、测量环境、测试方法与通过阈值，并验证必填字段及未知字段。对稳定且明确的接口，优先采用显式的具名参数或经过验证的结构化规格，而不是用开放字典掩盖交付条件。

## 3. 敦促 Python 社区立即采取的行动

1. 在面向初学者的教程中，解释 argument 在日常英语和编程术语中的区别，区分 parameter（形参）与 argument（实参）。
2. 在介绍 **kwargs 时明确 kwargs 不是保留字，并展示按用途选择名称的例子。
3. 在工程、科学、教育等领域的示例中，优先采用能表达实际用途的名称，如 **specifications、**options、**metadata；对通用包装器或转发函数，保留 **kwargs 等通用名称。
4. 在官方教程、教学材料及多语言翻译中，鼓励解释传参机制与业务语义的区别；评估 named inputs 等通俗辅助表达，而不把不同的正式概念混为一谈。
5. 保持既有 Python 语法和 API 的向后兼容性。不强制全局重命名，不废弃 **kwargs，也不主张所有关键字实参都是规格。

建议首先修改教学与示例，而不是增加新语法。

## 4. 可证伪的研究设计

将同一语义、同一行为的工程示例随机分配给参与者，仅改变收集额外关键字实参的名称：kwargs、keyword_arguments、specifications、requirements。另设通用转发任务作为反例，检验 specifications 在非规格语境中是否反而产生误导。

按编程经验及英语熟练度分层，记录用途理解率、参数机制理解率、答题时间与误解类型。任务和正确答案预先确定；独立记录命名偏好，不将偏好等同于理解。公开结果应报告不确定性、反例和无效结果。涉及参与者的数据收集须事先取得适当伦理审查与知情同意。

当前仅提出研究设计，不宣称已完成参与者实验、统计检验或官方采纳。

## 5. 结论

编程语言的可读性不应该仅由已经学会编程的人来认证。

kwargs 表示一种参数收集机制；specifications 表示一类业务含义。两者并非普遍同义，但在规格驱动的工程任务中，后者有望减少无关的术语学习成本。

一个词汇声称增加了智能，就应明确它新增了哪些可验证的要求。

## References

- Python Tutorial, More Control Flow Tools, Keyword Arguments and Unpacking Argument Lists: https://docs.python.org/3/tutorial/controlflow.html
- PEP 8, Style Guide for Python Code, Naming Conventions: https://peps.python.org/pep-0008/

本文件是独立公开倡议，不是 Python 官方 PEP，亦不代表 Python 核心开发团队的意见。
