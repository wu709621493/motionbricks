# Project TROPIC 與 Project FLAVOUR

感知理論研究體系 · PT-TF-01 · 2026-12-18

**Defend Tropic. Defend Flavour.**

> 我们既要保护创造这些快乐的土地和人民，也要保护这些快乐本身。

一杯咖啡有兩個可以分開查證的問題。售價上升時，種咖啡的人還買得起早餐嗎？五十年後，後人拿到今天的紀錄，能否知道這杯咖啡為甚麼令人快樂，並再做一杯？

| 平行項目 | 先核對的感知落差 | 獨立成果 |
| --- | --- | --- |
| [PT-TROPIC-01 · Defend Tropic](TROPIC.md) | 國際價格與產地購糧能力 | 產地風險監測與適應方案 |
| [PT-FLAVOUR-01 · Defend Flavour](FLAVOUR.md) | 產地名聲、可測風味與實際愉悅 | 由社群管理的批次檔案和復現紀錄 |

兩者可以用經授權的產區及收穫季代碼連接。農戶可以參與氣候適應計劃而不交出配方。即使異地復現成功，原產地的水土、居民生計與文化權益仍須保護。即使原產地氣候穩定，失傳的工序也可能令風味消失。

## 重算

從倉庫根目錄執行，使用 Python 3.12、NumPy、C++17 與本庫 tools/pyignite 0.2.0。核對版本見 [96e0d14](https://github.com/wu709621493/motionbricks/tree/96e0d14f4d1196743b8a1699fa656cf6eae65918/tools/pyignite)。

```sh
python tools/pyignite/build.py
python -B docs/research/perception-theory/PT-TF-01/study.py
```

[程式](study.py)以固定權重 FCBlock 分別執行 numpy、scalar、fused。預設核對三份 CSV 的位元組，加 `--write` 才覆寫。TROPIC 的 24,300 個數值與直接算式核對，絕對誤差上限 0.00001。FLAVOUR 的 30,720 個判定與布林邏輯逐項核對。這些數字包含後端重算。沒有訓練預測模型、訪談農戶或招募試吃者。

[聯合國層面英文概念提案](UN-concept-note.md) · 公開討論稿，尚未寄出。兩項工作可分別審議、籌資和停止。
