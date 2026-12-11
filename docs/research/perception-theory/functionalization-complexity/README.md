# 函數化複雜度：從普遍可表示性到高效可驗證性

Functionalization Complexity: From Universal Representability to Efficient Verifiability

日期：2026-12-11；案例：FLC-01；狀態：研究假設與數學示例，未經人體研究驗證。

## 研究假設

對機器而言最簡單的函數表示，未必是對人類而言最容易理解的函數表示；對人類最容易理解的表示，也未必是最容易證明正確的表示。在計算語義等價的前提下，構造、執行、驗證與感知的成本可能具有不同的排序。

本研究屬於感知理論（Perception Theory）及計算能力與語言能力解耦（Computational–Linguistic Decoupling, CLD）的候選子課題。以下四個名稱是研究測量維度，不是新建立的形式複雜度類別。

| 維度 | 定義與候選測量方式 |
| --- | --- |
| Functionalization Complexity（函數化複雜度） | 在指定來源與目標表示下，構造語義等價表示所需的時間、空間及表示大小。 |
| Execution Complexity（執行複雜度） | 在指定計算模型下，執行表示所需的時間與空間。 |
| Verification Complexity（驗證複雜度） | 在指定驗證方式下，判定或證明表示之間語義等價所需的資源；應分別記錄證明構造及證明檢查成本。 |
| Perceptual Complexity（感知複雜度） | 人類理解、預測、組合或修改該表示的認知成本；以正確率、理解時間及遷移表現等指標操作化。 |

## FLC-01：三十盞虛擬燈

給定 n 盞僅有開、關狀態的虛擬燈。以 1 表示開，以 0 表示關。判斷亮燈數量是否為奇數，奇數輸出 1，偶數輸出 0。沒有真實設備、外部操作或個人資料。

三種等價的表示為：

1. 求和後對 2 取餘數：`sum(lights) % 2`。
2. 對全部輸入做異或（XOR）組合：`x1 XOR x2 XOR ... XOR xn`。
3. 完整真值表：對所有 2^n 種輸入分別存放對應輸出。

對 n=30，串行 XOR 需要 29 次二元 XOR 運算；完整真值表有 1,073,741,824 個輸出項。如果只以固定索引存儲一位輸出，最低原始輸出數據大小是 128 MiB（不計索引、元數據及實作開銷）。若明確列出每個 n 位輸入鍵，表示大小為 Θ(n·2^n) 位。完整真值表的生成至少需要寫出 2^n 個輸出；這不意味著已建立的表每次查詢都需要指數級時間。

在基本算術／布林運算單位成本模型下，前兩種方法均可用 O(n) 次基本操作計算。異或也可以使用平衡二元樹降低理想並行深度，這不改變串行操作總數的線性量級。

## 等價性與本地核驗

對布林值 a、b，有 `(a+b) % 2 = a XOR b`。以空序列的奇偶性為 0 作基底，再利用上述等式進行歸納，可證明對任意有限布林序列：

`sum(x_i) % 2 = x_1 XOR ... XOR x_n`。

完整真值表按這個目標函數生成，因此也具有相同輸出。這一證明不要求逐項檢查全部 2^n 種輸入，但不表示任意布林電路都能高效驗證等價。

本次使用 Python 標準庫進行本地檢查：n=1 至 12 共 8,190 個輸入，三種方法逐項比較均通過；另外用固定隨機種子 0 生成 1,000 個 30 位輸入，求和與 XOR 方法比較均通過。沒有實際生成 30 位完整真值表。數學證明與有限測試分開記錄。

重現程式：

```python
from functools import reduce
from itertools import product
from operator import xor
from random import Random

def parity_sum(xs):
    return sum(xs) % 2

def parity_xor(xs):
    return reduce(xor, xs, 0)

for n in range(1, 13):
    table = {xs: parity_sum(xs) for xs in product((0, 1), repeat=n)}
    for xs in product((0, 1), repeat=n):
        assert parity_sum(xs) == parity_xor(xs) == table[xs]

rng = Random(0)
for _ in range(1000):
    xs = tuple(rng.randrange(2) for _ in range(30))
    assert parity_sum(xs) == parity_xor(xs)
```

## 與 P vs NP 的關聯及邊界

對任意有限布林電路 F、G，不等價判定可轉為尋找使 `F(x) XOR G(x) = 1` 的輸入。一般布林電路不等價判定為 NP-complete，等價判定為 coNP-complete；上述奇偶性案例屬於有可利用數學結構的特殊情形。它沒有證明 P=NP 或 P≠NP，也不能用真值表大小推導一般算法的指數級下界。

## 後續感知研究

可向不同語言背景與編程經驗的成人呈現語義等價的求和、XOR 及小型真值表表示，控制題目難度、先前經驗、介面與呈現順序，測量理解正確率、作答時間及新題遷移表現。真值表只用可讀的小規模案例，避免把表格大小直接混入語言或認知成本。此處不預設哪種表示最好，也不把外語或符號熟練度當成計算能力本身。

這是候選研究設計，尚未招募受試者、收集人體資料或取得正式倫理審查批准。感知複雜度及四個維度之間的關係仍待實證檢驗。
