# 從入行資格到職業率

[返回總覽](README.md) · 2026-12-18 核對。以下是制度比較，個案須另查行為地、業務內容和現行法。開業、受僱、無償自選題和強制取證分開看。

| 地區 | 針對哪個環節 | 可核來源與限制 |
| --- | --- | --- |
| 中國內地 | 錄用人民警察須公開考試與考核。未找到國家私家偵探執照考試。 | [人民警察法第27條](https://ga.sz.gov.cn/ZT/XZZFXXGS/QT/content/post_8721465.html)只回答招警。[檢察機關案例](https://www.spp.gov.cn/spp/sp/202310/t20231018_630979.shtml)說明非法獲取行蹤等風險，無法推算民間調查人數。 |
| 日本 | 按營業所最遲開業前一日申報，有欠格限制和教育義務。 | [警察廳「定義」「届出」「實施原則」](https://www.npa.go.jp/bureau/safetylife/tanteigyou/index.html)列受託、特定人行蹤實地調查、報告。自行讀舊案缺少這個委託鏈；法列方法仍受其他法令約束。 |
| 美國加州 | 經驗、筆試和背景審查。通常三年共 6,000 小時有償調查，FAQ 列合資格學士可抵 2,000 小時。 | [BSIS 領照問答](https://www.bsis.ca.gov/consumers/faqs/pi)不保證特定學歷或科研工作獲認可。領牌不帶來警察權。 |
| 美國紐約州 | 經營申請人至少 25 歲，考試及通常三年全職相關經驗或規定替代條件。 | [申請說明](https://dos.ny.gov/private-investigator-application)及[州法 §71](https://www.nysenate.gov/legislation/laws/GBS/71)特別涉及有對價的調查。不可把州例外推全美。 |
| 英國 | 一般私人調查未列為須另領 SIA 牌照的活動，兼做保安須逐項查。 | [SIA 活動清單](https://www.gov.uk/guidance/find-out-if-you-need-an-sia-licence)及[ICO 收錄的業界資料保護守則](https://ico.org.uk/media2/ineak105/abi-data-protection-code-of-conduct-v1_0.pdf)。守則有適用範圍。 |
| 德國 | 一般偵探業登記後審查經營者可靠性，兼營警衛另看。 | [工商會說明，GewO §38](https://www.ihk.de/blueprint/servlet/resource/blob/5924930/ca0b8985226184559db0de3850e315e0/bewachung-merkblatt-detekteien-und-auskunfteien-data.pdf)。 |
| 法國 | 調查人員職業卡、負責人核准、營業授權分層。 | [CNAPS 審核指引](https://www.cnaps.interieur.gouv.fr/content/download/5668/46082/file/R%C3%A9f%C3%A9rentiel%20de%20contr%C3%B4le%20-%20Agent%20de%20recherches%20priv%C3%A9es.pdf)分角色核對，三種文件不可相加當人數。 |
| 西班牙 | 特定教育途徑，接案須證明正當利益；不得以私探身分調查依法主動追訴的犯罪，知悉須即時通報移交。 | [內政部培訓要求](https://www.interior.gob.es/opencms/es/servicios-al-ciudadano/tramites-y-gestiones/personal-de-seguridad-privada/detectives-privados/formacion/)、[第5/2014號法 §§10、37、48](https://www.boe.es/buscar/act.php?id=BOE-A-2014-3649)。 |

## 兩個實際分母

[美國 BLS 2025 National Employment Matrix](https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm)的 33-9021 與 00-0000 行以千個崗位表示。39.5 ÷ 170,280.8 = 0.023197%，約每十萬崗位 23.2 個。按 9.8% 自僱比例折算約 3,871 個自僱崗位，約每 4.4 萬個崗位一個，自僱不等於獨立查懸案。19-2031 化學家 84.9 千個，約為前者 2.15 倍。[職業手冊](https://www.bls.gov/ooh/protective-service/private-detectives-and-investigators.htm)預計 2025–35 年均約 3,200 個空缺，包含替補，不能當首次入行人數。

[日本警察白書，令和8年，圖表2-68前註](https://www.npa.go.jp/hakusyo/r08/honbun/html/cc2217000.html)報告 2025 年末 7,354 個申報營業所。一人可涉多個所，一所可有多人。缺同口徑從業崗位，故不算日美職業率排名。其餘法域同樣留空，未取得可比數字不填零。

## 一生會遇見幾個？

若獨立有放回抽取 n 個美國崗位，至少一次命中機率為 1−(1−p)ⁿ。用未四捨五入的 p，[試算](jobs.csv)在 2,988 次首次過半，3,000 次約 50.14%。同一辦公室反覆見到同事不增加獨立抽樣次數。真實相識還受地域、職業群聚與是否透露身分影響。

若要估「我會不會入行」，建議跟進同一出生群體至指定年齡，從無經驗者首次有償任職算起，另記首次領牌與開業。記錄失訪、死亡、轉職與兼職，按年齡估首次入行累積發生率。若要估「沒受訓也會查嗎」，則改用[獨立行為樣本](natural.md)。
