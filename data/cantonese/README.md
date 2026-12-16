# 點心粵語語料與 CRS-Bench

2026-12-17 核對。[點心實驗室](https://aidimsum.com/)的公開樣本可離線使用。應用程式另以 Git 子模組固定版本。CRS-Bench 僅有來源紀錄，沒有匯入評測資料或計分程式。

## 本地資料

| 入口 | 內容 | 來源與授權 |
| --- | --- | --- |
| [目錄](catalog.tsv) | 44 個標題、識別碼與詳情頁，保留原文 | [AI-DimSum 公開目錄](https://search.aidimsum.com/en/library)的索引。各項有獨立的取得條件，未鏡像整站。 |
| [HKCanCor 詞例](dim-sum-cantonese-corpus/hkcancor/exapmle.csv) | 9 條詞例，含詞性及粵拼。檔名沿用上游拼寫。 | [Yue Lab / NonceGeek](https://github.com/NonceGeek/dim-sum-cantonese-corpus/tree/8c87639f841446b57ade58177878a5e22312f31f) · [CC BY 4.0](dim-sum-cantonese-corpus/LICENSE) |
| [情景對話](dim-sum-example-audio-corpus/examples.csv) · [錄音](dim-sum-example-audio-corpus/audio/) | 15 列文字、15 段 WAV，總長 54.87 秒。另附 [70 列場景分類](dim-sum-example-audio-corpus/scenarioes.csv)。 | [NonceGeek / Dim Sum Example Audio Corpus](https://github.com/NonceGeek/dim-sum-example-audio-corpus/tree/56baf14481529034f6d2e35ae5c3b1c957c80654) · [Apache 2.0](dim-sum-example-audio-corpus/LICENSE) |

兩組樣本、原始說明和授權檔均按上游位元組保存，略去 Git 管理與空白佔位檔。HKCanCor 原作者為 Luke Kang Kwong，參見 [HKCanCor](https://github.com/fcbond/hkcancor) 及 K. K. Luke 與 May L. Y. Wong（2015），*The Hong Kong Cantonese Corpus: Design and Uses*。[上游說明](dim-sum-cantonese-corpus/hkcancor/README.md)中的其他語料、論文及錄音連結指向原計劃，並未隨此樣本提供。

## 離線核對與匯出

在倉庫根目錄執行，使用 Python 3.12 或以上的標準庫。第一行核對 [SHA-256](SHA256SUMS)、目錄、音訊與標註，第二行將 14 組編號相符的資料寫到標準輸出。

```sh
python3 -S data/cantonese/verify.py
python3 -S data/cantonese/verify.py --pairs
```

每行 JSON 保留原表欄位，另加相對於本目錄的 `wav` 路徑和從檔頭讀取的 `sample_rate`。3 段為 22,050 Hz，12 段為 44,100 Hz，均為單聲道 16-bit PCM。沒有重採樣。

文字編號 `3563` 缺少同號錄音，錄音 `03565.wav` 缺少同號文字。兩者保留在原始目錄，匯出時均略過。編號相符只表示可依 ID 連接，未逐句人工聽寫核實。場景分類中的條目數屬上游統計。

## 應用程式與基準

[AI-DimSum 網頁應用](https://github.com/NonceGeek/dim-sum-app/tree/b6bd0787759cbef73ebd40da15fee63992b35fd5)採用上游 main 的固定提交。需要另取原始碼時，在已簽出此分支的 Git 倉庫執行下列指令。這一步不會安裝依賴或取得線上資料庫。樣本授權僅涵蓋各自的資料。

```sh
git submodule update --init -- third_party/ai-dimsum
```

[廣州大學公告](https://news.gzhu.edu.cn/info/1002/49697.htm)所指的 **CRS-Bench** 是實驗室與 GOMAX LAB 合作的粵語真實語音上下文交互能力評測基準。「2.0」指點心的搜尋功能。核對公開目錄及 [GOMAX LAB 評測項目](https://www.gomaxai.cn/leaderboards)時，未找到可核實的粵語版發行檔、版本和授權。[來源清單](sources.json)記為 `no_verified_download`。現有對話樣本不屬於該基準，不應用來報告 CRS-Bench 分數。
