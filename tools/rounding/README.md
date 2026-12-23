# PyIgnite 論文捨入審計 v0.1

問題是按論文展示值判讀，結果與按未捨入數值判讀相差多少。每列對應一項獨立可核對的門檻聲稱。這是規則核驗，沒有訓練模型或推斷意圖。例子全部為合成數據。

## 重跑

從 MotionBricks 倉庫根目錄開始，使用 Linux 或 macOS、Python 3.12、NumPy >=1.26.4 和 C++17 編譯器。使用原生 fused 須先執行第一行，只有 NumPy 時可在兩條 rounding.py 指令後加 --backend numpy 跑示例，完整測試仍需編譯。

```sh
python tools/pyignite/build.py
cd tools/rounding
python -m unittest -v
python rounding.py example.csv > example.json
python rounding.py proteins.csv > proteins.json
python summary.py proteins.json
```

## 從論文整理輸入

複製 example.csv 表頭，保留原文小數末尾的零。建議兩人獨立記錄。id 用 DOI 加頁、表、行及模型定位，在另表保存原句、方法中門檻、分析版本與原值來源。先核對同一估計量、量綱、分析人群與多重檢驗校正。不要將從已捨入的檢驗統計量重算的近似值當成 raw。

|欄位|定義|
|---|---|
|id|唯一識別碼|
|kind|p 限制到 [0,1]，value 為一般數值|
|shown|論文顯示數字，例如 0.050，僅接受固定小數，整數及小數各最多 40 位|
|op, cutoff|預先指定的 <、<=、>、>= 及精確界值|
|claim|論文是否聲稱符合這條規則，yes 或 no，未聲稱留空|
|raw|獨立核實的未捨入數值，缺少則留空|
|mode|half_up 中點遠離零，half_even 中點取偶|
|steps|留空直接捨入，2>1>0 為依次保留兩位、一位、整數，末項須與 shown 位數一致|

僅有 p<0.05 字樣時不要自行填 shown=0.05。未說明捨入模式時應分別試算兩種，註明假設。多步路徑須有紀錄才可列為已知，否則只可作敏感度分析。沒有自動讀取 PDF，亦不處理截斷、有效數字制、複合判定或估計量本身的不確定性。

## 計算與判讀

Decimal 逆推所有能產生 shown 的原值。每步把左右端分別延伸半個捨入單位，再用同一規則正向測試端點是否納入。若前一步仍有限定精度，先取可達網格，再向前展開。括號排除端點，方括號包含。例 B 的 4 對應 [3.445,4.445)，直接取整則為 [3.5,4.5)。

對區間兩端、展示值及原值先精確減門檻。以展示單位縮放，保留零，非零絕對值限於 1e-6 至 100。PyIgnite FCBlock 雙向投影以 LReLU(u)−LReLU(−u) 產生正反判別值，只用符號，逐項驗證與精確差值同號。按嚴格或含等號及端點開閉判斷。

- sensitive 表示反推區間容許兩種決定。無原值時 UNRESOLVED 代表未能裁定，CONSISTENT_IF_ROUNDED 或 INCOMPATIBLE_IF_ROUNDED 僅在指定規則下成立。
- raw 可用時 SUPPORTED 或 CONTRADICTED 只判斷文字聲稱與原值是否一致。NO_CLAIM 無聲稱。chain 顯示每一步，direct 顯示一步結果，path_matches 為該路徑能否重現展示值。
- flip 比較展示值和原值的門檻判決。gain 為新增達標，loss 為失去達標。rounding_explains_conflict 為真僅代表路徑吻合、判決翻轉且聲稱跟展示值一致，不能證明作者曾用該路徑作決策。
- 例 D 的 0.054 和 0.05 都不小於 0.05，錯誤聲稱不能由展示值跨界解釋。例 G 的 3.848 顯示為 4，作者如實說未達標，沒有文字矛盾。

## 群組分析

事先界定同一研究、同類結果、同一方向與規則，逐組輸入所有符合納入條件的結果，勿只挑靠近界值者。summary.py 將缺原值、路徑不符者另列。可配對者的達標率變化為 100 × (gain − loss) / paired 個百分點。contradicted_claims 計全部原值可核對的矛盾。這是反事實描述，不能推斷作者動機、總體偏誤或統計顯著性。即使完全一致地捨入，門檻與比較符號本身亦可造成單向偏移。實際研究須另評估缺失、發表選擇及論文內相關性。

驗證含 17,616 筆合成配對，四種比較、正負值、兩種中點規則及兩種路徑，三後端逐筆比對。另以前向枚舉核對逆向區間。[驗證紀錄](validation.txt) 列出測試結果。尚未做真實文獻標註集驗證。

## 來源

直接使用倉庫內的 [MotionBricks PyIgnite 0.2.0](../pyignite/)，沿用其授權。示例由本包生成。

[返回四篇文章與技術後記](../../docs/essays/rural-china-and-rounding.md)
