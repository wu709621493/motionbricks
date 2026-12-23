# MotionBricks 仓库导航

第一次运行动作生成，可以从[四个应用的入门教程](guided_tutorial.md)开始。接入自己的程序时看 [Python 运行时接口](runtime_api.md)和 [ONNX 输入输出](onnx_inference.md)。两套骨架的约定分别见 [SOMA](soma_model.md) 和 [Unitree G1](unitree_g1_model.md)。

## 在 CPU 上重跑早期代码

在仓库根目录使用 Python 3.12 或 3.13。模型契约测试需要 NumPy，其余六组只用 Python 标准库。下表链接到实现和对应的测试。

| 想核对什么 | 实现 | 测试 |
| --- | --- | --- |
| SOMA 与 G1 的张量形状、帧数范围和模型清单 | [模型契约](../motionbricks/model/contract.py) | [两套模型的契约测试](../tests/motionbricks/test_motion_bricks_contract.py) |
| 安装运行时之前，能否读取模型清单、校验输入姿态 | [环境与姿态预检](../tools/preflight.py) | [preflight](../tests/preflight) |
| 同一组整数换用二进制、平衡三进制和平衡七进制，点积是否一致 | [整数后端](../motionbricks/radix_portability.py) | [radix_portability](../tests/radix_portability) |
| 除法、对数和归一化遇到零时，调用方如何处理结果 | [零值处理](../motionbricks/zero_guard.py) | [zero_guard](../tests/zero_guard) |
| 倒数途中乘员要求暂停后，恢复和确认分别需要什么条件 | [乘员倒数](../motionbricks/crew_countdown.py) | [crew_countdown](../tests/crew_countdown) |
| 收到「训觉」请求后，暂停动作生成期间是否仍逐次调用平衡控制 | [休眠与唤醒](../motionbricks/sleep_mode.py) | [sleep_mode](../tests/sleep_mode) |
| 经典模拟器的双通道计数能否与采样请求、时钟记录对应 | [光钟与采样接口](../motionbricks/optical_quantum.py) | [optical_quantum](../tests/optical_quantum) |

```sh
(
  set -e
  python -m unittest discover -s tests/motionbricks -p test_motion_bricks_contract.py -v
  for suite in preflight radix_portability zero_guard crew_countdown sleep_mode optical_quantum
  do
    python -S -m unittest discover -s "tests/$suite" -v
  done
)
```

想先看一次计算，可以跑 `python -S -m motionbricks.radix_portability --backend all`。默认输入的三个 `value` 都应为 `-122`。[乘员倒数演示](../tools/crew_countdown/demo.py)可用 `python -S tools/crew_countdown/demo.py` 运行，逐步对照[十步模拟记录](crew_countdown_demo.json)，看倒数到零和乘员确认分别发生在哪一步。

完整 GPU 推理的安装与运行条件见[仓库安装说明](../README.md#setup)。离线预检输出中的 `offline_ok` 对应配置、清单及所提供的姿态，推理执行情况看 `inference` 字段。

## 按主题浏览

| 主题 | 入口 |
| --- | --- |
| 感知理论与具身智能 | [Project KEYBODY｜從方向鍵到具身智能](research/perception-theory/PT-KEYBODY/README.md) |
| 感知理论与触觉 | [This is how I see you｜摸過老師的臉以後，她會改那座雕塑嗎？](research/perception-theory/PT-HELLO-01/README.md) |
| 感知理论与回声定位 | [This Is How I Hear You｜虎鯨聽見的我，有沒有背面？](research/perception-theory/PT-WHALE-01/README.md) |
| 感知理论与文明传承 | [Project ONE SENTENCE｜天雷定心匣与七级石阶](research/perception-theory/PT-OS-01/README.md) |
| 感知理论与时间判断 | [削足适履、妊娠时间直觉、性教育史与死咒](research/perception-theory/PT-FOUR-01/README.md)　[妊娠时间尺度追踪方案](research/perception-theory/PT-FOUR-01/gestation.md) |
| 感知理论与家庭照护 | [豬豬藍與星期三下午兩點鐘｜Baby Blue、外企與日本爸爸嘅育兒假](research/perception-theory/PT-BABY-BLUE-01/README.md) |
| 感知理论与生育决策 | [Project FIRST TIME｜知识的成熟时间与选择权的期限](research/perception-theory/PT-FT-01/README.md) |
| 感知理论与婚姻 | [婚期与承诺｜婚期能给承诺定年吗？「有咗就结」同「有咗先结」差几远？](research/perception-theory/PT-MC-01/README.md) |
| 感知理论与跨学科用词 | [You Are Not Poaching a Rhinoceros｜問卷問你有冇試過，點解個名聽落似已經偷咗人？](research/perception-theory/PT-MP-01/README.md) |
| 感知理论与生理功能 | [Project DUAL CYCLE｜勃起反应与规律月经能否共存？](research/perception-theory/PT-DC-01/README.md) |
| 感知理论与生殖 | [Project GENESIS｜一次射精，我们究竟记录了什么？](research/perception-theory/PT-GENESIS-01/README.md) |
| 感知理论与疼痛 | [痛经过去了，身体还会用同样的方式应对下一次吗？](research/perception-theory/PT-PDM-01/README.md) |
| 感知理论与音乐 | [Project CROSSOVER｜越界钢琴与五个八度的共鸣](research/perception-theory/PT-CROSSOVER-01/README.md) |
| 感知理论与自主查证 | [Natural Detective、OpenWantedCases 与 Lost Track](research/perception-theory/PT-ND-01/README.md) |
| 感知理论与科研选题 | [從零到二｜科研的五個層次與「本部門承認負數」](research/perception-theory/PT-ZT-01/README.md) |
| 感知理论与科研思维 | [纵云梯、引用时间税与 SVPL 科研思维画布](research/perception-theory/PT-CL-01/README.md) |
| 感知理论与模型辨识 | [假如大自然真的按照我的假說運作，我有沒有能力認出它？](research/perception-theory/PT-LL-01-B/README.md) |
| 感知理论与产地及风味 | [Project TROPIC 与 Project FLAVOUR](research/perception-theory/PT-TF-01/README.md) |
| 感知理论与隐私 | [Project HIDE｜Willa Cather 的焚化爐、醫療照片與六項私隱選擇](research/perception-theory/PT-HIDE-01/README.md) |
| 感知理论与具身智能 | [Project TAIL｜尾巴計劃・小灰出任首席工業設計顧問](research/perception-theory/PT-TAIL-01/README.md) |
| 感知理论与内在冲突 | [我矛盾故我人｜矛盾的產生、感知與共存](research/perception-theory/PT-CONTRA-01/README.md) |
| 感知理论与判断 | [ONE SENTENCE、UNBOUND 与 ERGO｜同一笔记录，有几种可能？](research/perception-theory/PT-OS-UB-ERGO/README.md) |
| 感知理论与动物行为 | [主人戒烟，猫咪都戒烟？](research/perception-theory/PT-CAT-01/README.md) |
| 感知理论与动物行为 | [鹅公搵老婆｜母鹅录音能让公鹅安静下来吗？](research/perception-theory/PT-GOOSE-01/README.md) |
| 感知理论与演化推断 | [海洋病毒经伤口感染人类祖先的演化假说](research/perception-theory/PT-MW-01/README.md) |
| 工程实验 | [CPU 推理参考](cpu_reference.md) · [跨进程整数后端](radix_ipc.md) · [PyIgnite](pyignite.md) |
| 研究与数据 | [研究专题](research/) · [Project Lost Track｜追寻失踪者](research/lost-track-20261216.md) · [过路兵与「收买谎言」](research/perception-theory/PT-EP-01/README.md) · [连笔 f、出师表与 Pollock](research/perception-theory/PT-CFC-01/README.md) · [大学先修班与普通班的学习能力培养](research/perception-theory/PT-SLT-01/README.md) · [从「102」石碑到「I read bigly」](research/perception-theory/PT-LPA-01/README.md) · [请各位留意屏幕上的这把锁](research/perception-theory/PT-VID-01/README.md) · [Project EXCUSE ME｜打扰、让座与选择](research/perception-theory/PT-PYI-EM-001/README.md) · [阿雪的毛毡与迟了十五分钟的妙答](research/perception-theory/PT-RP-01/README.md) · [从 organism 到 orgasm 的「无我境界」](research/perception-theory/PT-NI-01/README.md) · [乡村女孩的星期三](research/perception-theory/PT-VG-01/README.md) · [尼古丁、咖啡因与复杂工作耐力](research/nicotine_caffeine_cognitive_endurance_zh.md) · [VR 局部镇痛与患者自选医护形象](research/vr_localized_analgesia_zh.md) · [航天急救医学与工程博士项目倡议](research/space_emergency_medicine_phd_proposal_zh.md) · [行过油坊，条瘾会唔会静一阵？](research/peanut_oil_aroma_opioid_craving_zh.md) · [仓库数据集](../data/) |
| 建筑与设计 | [历史建筑档案](heritage/) · [概念设计](concepts/) · [往旅行者方向寄出的第二封信](concepts/voyager_second_letter/README.md) |
| 软件协作与教育 | [《五分钟啫》默片课堂与支持中国西部大开发的倡议](education/msra-five-minutes/README.md) |
| 粤语创作 | [MotionBricks 唯美主義宣言｜我哋冇issue！](creative/motionbricks-aesthetic-manifesto.yue.md) |
| 公共议题与文学 | [公共政策](policy/) · [重复错遣的财政责任](policy/ice_wrongful_removal_rework_zh.md) · [换了货币，还是一家人](policy/eu_family_status_zh.md) · [广西候鸟诱捕调查与复查建议](policy/guangxi_migratory_birds_zh.md) · [小说与剧本](fiction/) · [第三辆车、TC Room 与香山叶](fiction/third-car/README.md) · [粤语创作](creative/) · [珠圆玉润｜留半拍与「叉劈」](creative/pearls-half-a-beat-xp.yue.md) · [罗生门口供](creative/rashomon-ziwei.yue.md) · [盖碗定论](creative/gaiwan-verdict.yue.md) · [只羡刘备不羡仙，劈炮之前托刘禅](essays/mandarin-ducks-to-baidi-city.md) · [Art·e·Miss，艺术小姐](creative/art-e-miss.yue.md) · [都是品牌的错｜六蚊与联名户口](creative/xode-six-yuan-joint-account.yue.md) · [全庭起立，跟住摇！｜Claude 酱 02 摇](creative/claude-02/README.md) · [smoothen the spending curve｜灾年还贷与迈阿密车房](essays/smoothen-the-spending-curve.zh.md) · [今日化学小憩](essays/today-chemistry-break.zh.md) · [Flora & Fauna｜玫瑰、大潘与拔丝苹果](creative/flora-fauna-rose-da-pan.md) · [轨道温泉村：三日两夜清仓价](creative/orbital_onsen_village_yue.md) · [深圳 APEC 夜景与美食新闻稿](creative/shenzhen_apec_2026/README.md) · [从「奇葩」谈「蘭」怎样写成「兰」](lan_character_simplification_zh.md) |
