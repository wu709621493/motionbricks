# Project EXCUSE ME 的重算方法

[返回研究正文](README.md) · [證據與來源](Evidence.md) · [候選實驗](Protocol.md)

## 快速驗證

在完整的 MotionBricks Git 工作副本裡執行以下指令。需要 Python 3、NumPy 與 C++17 編譯器，原生建置腳本支援 Linux 及 macOS。本次重算環境為 Linux x86-64、Python 3.12.16、NumPy 2.3.5、GCC 14.2.0。

```sh
cd docs/research/perception-theory/PT-PYI-EM-001
sha256sum -c SHA256SUMS
python3 -B reproduce.py
```

macOS 可用 `shasum -a 256 -c SHA256SUMS`。如需保留新結果及用 SciPy 做獨立整數規劃，執行 `python3 -B reproduce.py --solve --out reproduced`。輸出路徑須尚未存在。若已安裝 Node.js，執行 `node test_lab.mjs` 驗證離線互動頁的運算。

重算程式依 [原始版本清單](engine/provenance.json) 從 Git 物件庫提取六個檔案，先驗證 SHA-256，在暫存目錄編譯，再核對 Git blob 識別碼。使用 [MotionBricks PyIgnite CPU 0.2.0](https://github.com/wu709621493/motionbricks/tree/e9d18cbc15a0fe910dab6642b3c14909fb50882e/tools/pyignite) 固定提交的實驗性功能。本項目不需要安裝其他同名套件，亦不改動倉庫的執行環境。

若用 ZIP 或淺層複製而欠缺歷史物件，可另取上述固定版本的源碼，將 `--engine-dir /path/to/tools/pyignite` 加到重算指令。兩條路徑都會核對相同雜湊值。不同平臺可能有浮點末位差異。程式先檢查算式誤差，再另外報告逐位元組差異。用 `--out` 可保留有差異的結果以便調查。

## 檔案

- [study.py](study.py) 重算語料、預告成本與回覆模型。[seats.py](seats.py) 驗證讓座研究的評分界限。
- [英語輸入](inputs/bnc_3_3.csv) 與[日本問卷輸入](inputs/seat_means.csv) 取自刊載的彙總表。[四組構造](inputs/constructed_witnesses.csv) 是數學反例，沒有任何真實個案紀錄。
- [results](results/) 保留八份 CSV、[原始基準核驗](results/validation.json)及[讓座增補核驗](results/seat_validation.json)。[檔案校驗表](SHA256SUMS) 涵蓋本研究目錄內除清單自身外的檔案。

## 原始基準 v0.1 的讀法

1. **語料。** corpus_conditional.csv 列出每類的兩向機率。corpus_ablation.csv 預測作者分類 C，二值訊號 X 是有否使用 excuse 詞元。H(C) = −Σ p log₂ p，I(C,X) = H(C) − H(C|X)。刪去 X 的表內正確率取最大一行合計除以總量，保留 X 則各欄取最大值再相加除以總量。原十類、排除未辨明、只留社交失儀與請求，以及逐類刪除。identified 與 omit_unknown 為同一敏感度檢查。沒有個案順序、時序標籤或獨立測試集，數值不代表語言能力。此項為 NumPy 雙精度重算。
2. **合成提前量。** timing_sweep.csv 按停頓匯總。g 從 0 到 2 秒，步長 .05，d、p、c 分別從 0 到 1，步長 .1，B 從 0 到 2，步長 .2。41×11⁴＝600,281 組，等距格點不代表人群分布。淨節省 G=pB·clip((g−d)/.8,0,1)−c，正為聽者減負，無提示同動作的基線為零。p 是聽懂機率，B、c 是最大可避免損失與提示成本（等效秒），d 為反應延遲。pB>c>0 時平衡點是 d+.8c/(pB)，若 pB≤c 就無嚴格正收益。c=0 且 pB>0 時要 g>d 才有正收益。這些設定未擬合資料。
3. **原生運算。** 用特徵 [pBg,pBd,pB,c]，PyIgnite FCBlock 的隱層產生 ±z、±(z−pB) 及 c，其中 z=pB(g−d)/.8。LeakyReLU 的斜率 a=.01，正部 [z]₊=(L(z)+aL(−z))/(1−a²)。投影得到 [z]₊−[z−pB]₊ 及扣 c 後淨值。比較 fused、scalar 與 NumPy 三後端對獨立 float64 解析式的最大絕對誤差，符號在 ±0.000002 等效秒內歸零。主表讀自 fused，無靜默降級。
4. **形狀敏感度。** timing_profiles.csv 為 7×41 列。線性為主，另用 1−exp(−max(g−d,0)/.8) 和 g≥d+.8 才受益的階梯式。替代曲線由 Python 計算。no_signal 代表有提示但沒聽懂，仍付出 c。互動頁支持較細的滑桿，展示線性版本。均忽略等待者損失、訊號疲勞和第一個音節前的視覺線索。
5. **回覆與決定。** reply_action.csv 枚舉 51 張 2×2 構造表。k 為 50 次「等陣」中仍通過的次數。PyIgnite fused 投影算出邊際與條件率。direction = P(過|可以)−P(過|等陣)，範圍 −1 到 +1。互資訊用雙精度聯合分布計算，對照 1−H₂(k/50)。沒有沉默試次或隨機因果識別。
6. **例外不可見。** silent.csv 列 11 種刻意選取的分解。100 次中 4 次反對，假設無假陽性且每次出聲都有紀錄。原本不願的人次 u 可介乎 4 與 100，反對機率 4/u。96 次沉默中不願的比例可從 0 到 1。這是不可識別的例子，沒有測量現實介意率。

v0.1 程式測試覆蓋 19 個主檢查和 6 份上游檔案核驗。互動測試以 Node 模擬頁面元件執行實際 JavaScript，涵蓋 2,800 組時序參數、51 組回覆配置與六個圖表寬度。此測試不涵蓋實機瀏覽器排版。

## v0.2　電車讓座追加研究

主研究與讓座增補各自保留原版號與核驗結果。兩個互動示範對應 v0.1 模型。

**問題。** 比較「開口並示意後讓座」與「默默離開」時，多少人「坐得自在」和「過意不去」兩項評分同時嚴格增加？只用高田等人的表 4–7 的 65 歲以上組。inputs/seat_means.csv 收錄 3 種方式、2 種席別、2 項評價。點頭條件保留作描述，不加入主要對比。每一席別僅使用開口及默默離開的 4 個平均值。沒有取得逐人原始資料。

**明示假設。** 每一席別各自以同一組 98 份完整配對問卷建模。每題 1 至 4 分，未加權，刊出均值四捨五入到百分位。每個公布值反推唯一可行總分。變更配對完整性、分母、加權或四捨五入規則時須重算。本研究使用平均分差作描述，沒有主張等距心理量尺。沒有要求合成資料符合原文的顯著性、迴歸、變異、其他欄位或實際逐人軌跡。區間不是置信區間，不是對真實比例的估計。

**計算與證明。** 每份評分向量依次是自在（開口、離開）和過意不去（開口、離開）。先枚舉 4⁴=256 種向量，PyIgnite 0.2.0 固定權重網路以兩次整數閾值運算找出兩項同升的 36 種向量。fused、scalar、numpy 後端逐型對原生布林判斷。點算構造例使用 fused 輸出。若 m 人均在某題上升，總分差至少為 m−3(98−m)。普通席兩題總分差 40、43，優先席為 44、40，兩者都給 m≤83。最小人數不小於零。inputs/constructed_witnesses.csv 是四組整數規劃找到的合成頻數證明，分別達到兩端，無須數值優化器也可驗算。結果見 results/seat_bounds.csv、synthetic_endpoints.csv、seat_validation.json。

**獨立驗證。** 額外安裝 SciPy 後可執行 `python3 -B reproduce.py --solve`。本次使用 SciPy 1.17.0。對每一席別，以 256 個非負整數為頻數，約束總人數與四題總分，分別求兩項同升人數最大與最小，和以上界限與構造逐一比對。本增補通過 19 個主要核查及四次獨立整數規劃。工程檢查均限於算式。
