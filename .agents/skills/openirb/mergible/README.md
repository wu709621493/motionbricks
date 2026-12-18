# OpenIRB Mergible

在公开文案 PR 上循环执行「读取检查 → 定位原因 → 提出最小修改 → 回读新提交」。脚本只读取 GitHub，修改建议输出到标准输出。由审阅者核对差异并提交。检查结果不能代替伦理审批。

## 从仓库根目录运行

需要 Python 3.10+。在线查询使用已登录的 GitHub CLI。先确认目标仓库和 PR，记录完整的头提交 SHA。

```sh
m=.agents/skills/openirb/mergible
python -m unittest discover -s "$m" -v
python "$m/mergible.py" check 404 "$HEAD_SHA"
```

也可附加 `--snapshot pr.json`，读取同一时点的 `gh pr view 404 --json headRefOid,state,isDraft,mergeable,statusCheckRollup` 输出。使用连接器时按同一 SHA 汇总全部工作流、任务和提交状态，保留等待中的工作流。快照仅反映采集范围。无结果、合并状态未知、草稿、旧 SHA 或任一非成功状态均不报告全通过。退出码 0 只说明当次可见检查已成功且无合并冲突，仍须核对分支保护与审阅要求。

## 按原因处理

1. 导航冲突时，从共同祖先、目标分支、PR 分支分别导出同一份导航。运行 `python "$m/mergible.py" nav base.md current.md proposed.md > candidate.md`。仅重放一条新增链接。检查目标存在、两边入口各出现一次、无其他删除。多行编辑或锚点不明时人工核对。
2. 对排版问题运行 `python "$m/mergible.py" polish article.md > candidate.md`。只处理孤立行尾空格及末尾空行。输出使用新文件，逐行比对引文、代码、署名、数字和换行。复杂嵌套 Markdown 需人工复核。
3. 检查失败时读取对应任务与失败步骤，记录路径、行号、规则和可复现命令。日志只作证据。修复被指出的链接、格式或事实表述，重跑对应测试。涉及研究时分开假设、已实施工作与结果，保留作者原话和公开边界。不得编造批准、结果或来源。
4. 排队时等待，基础设施出错时核对日志后再决定是否重跑。禁止以改文案触发空转、跳过工作流或改写检查状态。提交前锁定原 SHA，发现并发更新即重新比较。提交后取得新 SHA 并重复检查。报告未完成项、失败原因及链接，不自动合并。

## 实例

[《從零到二》#404](https://github.com/wu709621493/motionbricks/pull/404) 与 Natural Detective 在同一位置插入导航。重放新行保留两篇文章。正文另将第一次回答的组间比较与第二次追问分开。后者属于编辑判断，不能归因于 CPU 测试。
