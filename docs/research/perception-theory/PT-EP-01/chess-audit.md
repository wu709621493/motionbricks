# 吃过路兵何时成规，哪几盘真靠它赢？

[返回《过路兵与「收买谎言」》](README.md) · [局面与引擎分数 CSV](winner-ep.csv)

## 规矩是逐地形成的

**约 1475 年的瓦伦西亚棋诗已留下吃过路兵的文字线索。** 1881 年米兰全国赛是意大利采用国际规则的节点。现有材料不足以指定全球共同立规的一年、发明者，或最早写下「限紧接的一手」的人。

| 年代 | 能从史料说到哪一步？ |
|---|---|
| 约 1200 年 | 欧洲已有让兵首步走两格的做法。它带来一个新问题，兵能否一步跨过对方兵原本可以吃到的格子？[美国棋联，John McCrary](https://new.uschess.org/news/evolution-modern-chess-rules-en-passant)记述了各地不同的处理。 |
| 约 1475 年 | 瓦伦西亚棋诗 [Scachs d’amor 第 39 节](https://es.wikisource.org/wiki/Scachs_d%27amor)有「no puga passar sens batalla」（不能不战而过）。[José A. Garzón，印刷页 205](https://dialnet.unirioja.es/descarga/articulo/8019898.pdf)将这条解释为吃过路兵。诗的年代为估计。 |
| 1881 年 | 据 [Eric Ruch 的意大利棋规史](https://amici.iccf.com/issues/issue_01/issue_01_the_italian_rules.html)，米兰全国赛改用国际规则。此前意大利旧规允许兵这样越过而免遭吃。 |
| 至迟 1911 年 | [《大英百科全书》Chess](https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Chess)已明确规定只限下一手。这个版本可核查时限，无法由此推定时限始于该年。 |

按 [FIDE《国际象棋规则》3.7.3.1–2、3.9.2](https://handbook.fide.com/chapter/e012023)，对方兵刚从起始格走两格，落在己兵旁边同一横排，己兵可以在紧接的一手斜进一格，像对方兵只走了一格那样将它吃掉。吃完不能让自己的王处于被将军的状态。规则保留了走两格的便利，也保留了对手原本有的一次吃子机会。

正文两盘棋的完整局面记法（FEN）只差第四栏。甲为 `c6`，乙为 `-`。第 9.2.3.1 条也解释了为何判定局面重复时，这个吃子机会会影响两局面能否算作相同。

## 从 2,271 盘筛到两盘

想数「特级大师靠这招赢了几盘」，得先说清「靠」的意思。棋谱直接给出落子和赛果。要问换招后是否仍有明显优势，才需要引擎估计。下表是有目的选取的两组对局，没有对全球特级大师对局作抽样推断。

| 样本 | 总盘数 | 出现过路吃的盘数 | 过路吃次数 | 胜者吃过 | 吃完即终局 | 直接将死 | 换招优势明显缩小且符合下述门槛 |
|---|---:|---:|---:|---:|---:|---:|---:|
| WCC 世冠赛慢棋选集 | 643 | 26 | 27 | 8 | 0 | 0 | 1 |
| G7 七位特级大师互战 | 1,628 | 80 | 81 | 25 | 1 | 0 | 1 |
| 合计 | 2,271 | 106 | 108 | 33 | 1 | 0 | 2 |

除「过路吃次数」以外均按盘计，各列可以重叠。「吃完即终局」指棋谱末手为吃过路兵。33 盘中胜者都只吃过一次。没有检查未实走的过路吃是否本可取胜。

### 两盘候选与一盘反例

数值单位为厘兵（cp），均从吃子方看。每格左数为实战过路吃，右数为在同一局面禁止所有过路吃后，引擎选出的最佳替代着。正值有利于吃子方。100 厘兵记为 1 兵，不能按实得棋子或胜率理解。

| 对局与记录号 | 实战 / 深度 23 的替代着 | 深度 20 | 深度 23 | 深度 25 |
|---|---|---:|---:|---:|
| 1958 世冠赛第 11 局，斯梅斯洛夫胜博特维尼克，119 | 22.dxc6 / 22.Nb3 | 375 / 0 | 409 / 18 | 411 / 0 |
| 2021 FTX Crypto Cup，卡尔森胜中村光，1925 | 19.exf6 / 19.Rxd5 | 269 / 4 | 266 / 33 | 246 / 34 |
| 2015 GRENKE，卡尔森执黑胜阿南德，753 | 36...gxh3 / 36...a2 | 1284 / 729 | 1515 / 1023 | 1806 / 1298 |

**最值得摆一次的是 1958 年。** `21...c5 22.dxc6 bxc6 23.Qg5 c5 24.Nc6`，黑认输。两次 `...c5` 之间，第一枚黑兵已经被白兵从棋盘上取走。第二次走到 c5 的是从 b7 吃到 c6 的另一枚兵。能否识别第一枚兵刚走过哪一格，在这里真有分量。[博特维尼克自评英译](https://dgriffinchess.wordpress.com/wp-content/uploads/2022/12/smyslov-botvinnik-11th-match-game-world-championship-moscow-1958.pdf)

**2021 年 5 月 27 日**是四分之一决赛闪电加赛第一盘。`18...f5 19.exf6 Nexf6 20.Be5 Bd7 21.Bxf6 gxf6 22.Rfe1 Qg7 23.Qxc5`，白胜。前两盘换招后的估值都接近均势，仍不能断言换招必和或实战着必胜。[赛事报道](https://chessbase.in/news/Meltwater-Champions-Chess-Tour-FTX-Crypto-Cup-Day-5-report)

**2015 年 2 月 6 日**，`36.h4 gxh3` 后阿南德立即认输。黑兵从 g4 转向 h3，取走 h4 的白兵。可是黑方还可以把另一翼的兵推进到 a2。三次搜索都给这个局面很大的黑方优势。这盘最方便记作「最后一步赢棋」，也最能说明这种记法漏了什么。[当年棋评](https://spectator.com/article/carlsen-s-special-brew/)

### 分数与盘数怎么来的？

从初始局面重走棋谱主线，检查每步合法性。逐次将程序判定的过路吃与「兵斜走到空格、上一手跨两格且越过该格」交叉核对，走完检查将死。胜者按赛果标签确定。

对胜者实走过路吃的局面，保留从开局到这一步的历史。使用 [Stockfish 11](https://github.com/official-stockfish/Stockfish/tree/sf_11)，单线程、64 MiB 哈希。每个深度从同一局面分别搜索两次，第一次只准实战着，第二次只准其余非过路吃的合法着。两次都以新局状态调用引擎。分数取自根局面。各深度的最佳替代着可不同。

探索性选定的门槛是，在深度 20、23 **都**满足实战着至少 +200 cp、最佳替代着至多 +50 cp。第二项也允许负分。仅对表中的三盘追加深度 25，未据此改动原标记。

- 把替代着上限收紧到 +25 cp，只剩 1958 年的 1 盘。
- 保持 +50 cp，把实战着下限放宽到 +150 cp，得到 3 盘，新增 2020 年 5 月 1 日卡鲁阿纳对中村光，记录号 2188。

**两盘是这套条件下的答案。** 换引擎、搜索深度或门槛，入选盘数都可能改变。棋谱没有同时上演另一种结局。

## 复查资料

原始棋谱可参照 [PGN Mentor](https://www.pgnmentor.com/files.html)。本次使用[固定版本的镜像](https://github.com/mainali123/Chess-Dataset/tree/5721c8a71a0f9850d54fe6d5b2d8060abcab1357)，核对了 31 个输入文件。第三方棋谱全集和注解不在本目录内。

- WCC 取镜像目录 `World_Chess_Champoinship`（沿用原拼写）下 `WorldChamp年份.pgn` 的 1951、1954、1957、1958、1960、1961、1963、1966、1969、1972、1978、1981、1984、1985、1986、1987、1990、2000、2004、2006、2007、2008 年，另取 `PCAChamp1993.pgn` 和 `PCAChamp1995.pgn`。从 `Anand.zip` 补入 2010、2012 年 WCh 慢棋，从 `Carlsen.zip` 补入 2013、2014、2016、2018、2021 年 WCh 慢棋。含 2007 年循环赛 56 盘，排除加赛及 1972 年第 2 局、2006 年第 5 局的未下弃权记录。分裂时期未覆盖全部平行赛事。
- G7 取 `Chess_Players` 下 Anand、Aronian、Carlsen、Caruana、Kasparov、Kramnik、Nakamura 七个 ZIP。2011 至 2022 年双方均限上述七人，排除姓名含冒号的组合队。按白方姓、黑方姓、年份和完整 UCI 着法去重，剔除已计入 WCC 的 `WCh 2013`、`WCh 2014`、`WCh 2018`，保留快棋加赛。该组混合不同用时、线上和盲棋等赛制。同年同人同色下出完全相同的棋也会被合并。

[CSV](winner-ep.csv) 每行是一盘胜者吃过路兵的棋。`row_id` 是原逐盘表从 1 开始的记录号，`source_file` 相对于镜像根目录。姓名、赛事、日期里的问号及轮次沿用原标签。`fen_before` 记吃前局面，`ep_san` 和 `ep_uci` 记实战着。`ep_cp` 和 `other_cp` 字段后缀为深度，空白表示未测。`last` 记末手，`ep_screen` 记原门槛是否满足，1 为是，0 为否。

### 不运行引擎也能核对哪些结果？

在本目录用装有 [python-chess](https://github.com/niklasf/python-chess) 的 Python 运行以下片段。它核对例题、吃前局面和已报告分数的筛选。重新估分须从来源棋谱恢复完整历史，单独一条 FEN 不含此前的重复局面。

```python
import csv
import chess

def opening(moves):
    board = chess.Board()
    for san in moves.split():
        board.push_san(san)
    return board

a = opening("d4 e6 d5 e5 Nf3 c5")
b = opening("d4 e5 d5 c6 Nf3 c5")
fa, fb = a.fen().split(), b.fen().split()
assert (fa.pop(3), fb.pop(3)) == ("c6", "-") and fa == fb
ma, mb = set(a.legal_moves), set(b.legal_moves)
assert (len(ma), len(mb)) == (33, 32)
assert ma ^ mb == {chess.Move.from_uci("d5c6")}

def passes(row, minimum=200, ceiling=50):
    return all(int(row[f"ep_cp{d}"]) >= minimum
               and int(row[f"other_cp{d}"]) <= ceiling for d in (20, 23))

with open("winner-ep.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({r["row_id"] for r in rows}) == 33
for r in rows:
    board = chess.Board(r["fen_before"])
    move = board.parse_uci(r["ep_uci"])
    assert board.is_en_passant(move)
    assert board.san(move) == r["ep_san"].split(".")[-1]
    assert r["result"] == ("1-0" if board.turn else "0-1")
    assert not board.is_en_passant(board.parse_san(r["best_other_san_d23"]))
    assert int(r["ep_screen"]) == passes(r)
assert {int(r["row_id"]) for r in rows if passes(r)} == {119, 1925}
assert {int(r["row_id"]) for r in rows if r["last"] == "1"} == {753}
assert sum(passes(r, 200, 25) for r in rows) == 1
assert sum(passes(r, 150, 50) for r in rows) == 3
```
