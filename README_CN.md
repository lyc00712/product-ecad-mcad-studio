<div align="center">

# Product ECAD-MCAD Studio

**跨 Agent 通用的工业产品设计（ID）× 电子元器件选型与网表校验（ECAD）× 参数化 3D 建模（MCAD / DCC）开放标准技能包**

[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2563EB?style=flat-square)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20%E6%A0%87%E5%87%86%E5%BA%93-3776AB?style=flat-square)](https://www.python.org/)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.3%20%E5%B7%B2%E5%AE%9E%E6%B5%8B-F5792A?style=flat-square)](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py)
[![Release v2.1.0](https://img.shields.io/badge/Release-v2.1.0-6366F1?style=flat-square)](https://github.com/lyc00712/product-ecad-mcad-studio/releases)
[![Validate Skill](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml/badge.svg)](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml)

[English](README.md) | **简体中文** · [📦 安装包下载与快速安装 (`v2.1.0`)](#-安装包下载与快速安装) · [安装文档](INSTALL.md) · [实测验证报告](VALIDATION_REPORT.md)

</div>

---

## 目录

- [项目简介与解决的核心痛点](#-项目简介与解决的核心痛点)
- [实测案例展示：标准尺寸 2100W 单灶电磁炉](#-实测案例展示标准尺寸-2100w-单灶电磁炉)
- [安装包下载与快速安装](#-安装包下载与快速安装)
- [P0 – P6 端到端硬件设计工作流](#-p0--p6-端到端硬件设计工作流)
- [内置 8 个独立脚本说明（零第三方强制依赖）](#-内置-8-个独立脚本说明零第三方强制依赖)
- [已核验的 6 大 ECAD 平台与消歧规则](#-已核验的-6-大-ecad-平台与消歧规则)
- [7 款主流 3D 软件双轨适配矩阵](#-7-款主流-3d-软件双轨适配矩阵)
- [6 维物理约束与安全门禁](#-6-维物理约束与安全门禁)
- [仓库结构与自动化验证结果](#-仓库结构与自动化验证结果)
- [开源协议、署名与高压安规声明](#-开源协议署名与高压安规声明)

---

## 🎯 项目简介与解决的核心痛点

使用通用 AI Coding Agent 进行工业产品外观设计、电子元器件选型、电路整合与 3D 装配建模时，通常会遇到四大典型问题：

1. **硬件参数与引脚幻觉**：模型在缺少数据时擅自编造元器件外形尺寸、封装参数或电路引脚连接关系。
2. **违背物理常识的内部构造**：例如在电磁炉线盘下放置“钕铁硼永磁体”而非软磁铁氧体磁条、用普通塑料做耐高温线盘支架、元器件悬空/嵌进 PCB，或把电解电容紧贴高温 IGBT 散热片。
3. **跨软件单位与坐标系错乱**：将 KiCad（X 向右、Y 向下为正）的 2D 坐标直接照搬进 Blender/Rhino（Z 轴向上）导致器件镜像或埋进板内；`mm` 与 `m` 混用导致比例放大 1000 倍。
4. **客户端与 MCP 强绑定**：技能包一旦包含私有清单（如 `plugin.json`）或强制依赖某个 MCP，换一个 Agent 客户端就无法运行。

**`product-ecad-mcad-studio`** 严格基于 [Agent Skills 开放标准](https://agentskills.io/specification) 构建，从架构层一次解决上述全部问题：

- **跨 Agent 原生通用**：技能目录 `product-ecad-mcad-studio/` 完全纯净（不含私有插件文件或冗余说明），可直接安装至 **Google Antigravity**、**Claude Code**、**Codex**、**Gemini CLI**、**Cursor** 等任意兼容 Agent。
- **去宿主依赖（有 MCP 更好用，无 MCP 也能独立跑）**：若宿主已接入 PartReel MCP 或 Blender MCP，优先调用实时能力；若未配置任何 MCP，内置的 Python 3.9+ 标准库脚本依然可独立完成真实联网检索、缓存、归一化、网表校验、物理叠层检查与无头 3D 建模。
- **确定性门禁与可追溯交付**：所有器件经 `part.schema.json` 归一化并强制溯源校验，所有 3D 布局经纯 Python 几何引擎校验 0 碰撞、0 悬空与强弱电/热间距合规后再出图交付。

---

## 🔬 `v2.1.0` 精进升级：芯片与电子器物磨砂颗粒质感 × 哑光磨砂 PCB 表面 × 6 级反光率分层矩阵（彻底打破反光率趋同）

彻底根除残留的 CG 塑料感与“全场景材质反光率趋同”问题，在 Skill 规则库、物理色表、经验卡与 Blender 程序化着色引擎中系统固化 **双层 `Voronoi F1` + `Noise` 磨砂颗粒引擎**、**真哑光干膜 LPI 磨砂主板（`Coat = 0.0`）** 及 **6 级反光率分层体系**（粗糙度跨度 `0.82`、介质反光率跨度 `0.44`）：
- **芯片与电子器物真实磨砂硅粉颗粒质感**（`fine_package_builder.py` + `fine_extended_builder.py` + `assets/pbr_physical_table.json` + **第 13 张 Cortico `≤350 token` 经验卡** [`matte-granular-and-reflectance-tiers.md`](product-ecad-mcad-studio/assets/experience_cards/matte-granular-and-reflectance-tiers.md)，`347/350` tokens）：
  - 以物体空间 **60% `Voronoi F1` 离散硅粉微颗粒 + 40% 高频 `Noise`** 驱动强微凹凸（`Bump 0.18–0.38`）与 `±10%` 矿物微斑点，将 IC 环氧模塑料压实至 `Roughness 0.64–0.82`、`Specular IOR Level 0.11–0.14`、`Coat = 0.0`；同时消除 Blender 5.x 默认白色 `Sheen Tint` 导致的深色芯片发灰发白问题。
- **主板表面全面改版为真哑光磨砂阻焊（衬托亮面金属触点）**（`pcb_texture_gen.py` + `build_realistic_pcb_board`）：
  - 移除原先的亮面塑料清漆层（`Coat = 0.24`, `R = 0.30`），升级为真实干膜/LPI 哑光磨砂阻焊（`Coat = 0.0`、`Roughness 0.58–0.74`、`Specular 0.17–0.21`），并通过 `(1 - Metallic)` 蒙版仅对非金属阻焊区施加 `Voronoi + Noise` 磨砂颗粒，使表面**3D 凸起黄铜走线、ENIG 沉金焊盘与 SAC305 焊锡（`M = 1.0, R = 0.13–0.16`）**产生极强金属光泽反差。
- **6 级反光率分层矩阵（`Tier 0` → `Tier 5`，严禁材质反光率趋同）**：
  - `T0 极哑光吸光`（烧结 Mn-Zn 铁氧体 `R=0.84, Spec=0.09`、橡胶脚垫 `R=0.86`、FR-4 玻纤切边 `R=0.82`）→ `T1 磨砂颗粒哑光`（IC 硅粉 EMC `R=0.74, Spec=0.14`、哑光磨砂 PCB `R=0.66, Spec=0.18`、VDI-27 塑料/MKP/继电器）→ `T2 微珠喷砂缎面`（各向同性苹果银/深炭黑阳极铝 `R=0.35–0.44`，修复顶盖辐射着色折痕与 profile 别名漏配 Bug）→ `T3 拉丝金属`（不锈钢/散热鳍片/屏蔽罩 `M=1, R=0.24–0.28, Aniso=0.65`）→ `T4 亮面电镀与回流焊`（3D 黄铜走线/沉金焊盘/焊锡 `M=1, R=0.11–0.16`）→ `T5 光学镜面与高光点缀`（镜面硅裸片 `R=0.05` 呈暗枪灰到亮银渐变、蘸漆钴蓝 MOV、尼吉康 PET 亮膜、深琥珀透明 Kapton 胶带）。
- **Blender 5.3.1 四轮 VIGA 视觉评审验收（`docs/images/v2_1/`，`1600×1200` Cycles）**：全部核心图 **PASS**（`hub_pcb_closeup` 对比度 `216.6`，`apple_hub_exterior` 裁切压低至 `0.608%` 且顶盖零折痕，`apple_hub_pcb_brass_macro` 对比度 `205.4`、颗粒纹理能量 `3.91`）。

| `v2.1.0` 微距：哑光磨砂黑板、深炭黑颗粒 LPDDR5/NAND × 镜面硅裸片与 3D 黄铜走线 | `v2.1.0` 微距：硅粉颗粒 `U1` 芯片与哑光绿板 × 多孔铁氧体、高光 MOV/PET/琥珀 Kapton 与紫铜排 |
| :---: | :---: |
| ![v2.1.0 苹果主板磨砂颗粒与镜面硅片微距](docs/images/v2_1/apple_hub_pcb_brass_macro.png) | ![v2.1.0 140W GaN 主板六级反光率微距](docs/images/v2_1/hub_pcb_closeup.png) |
| **`v2.1.0` 各向同性微珠喷砂一体银铝（裁切 `0.608%` · 顶盖零折痕）** | **`v2.1.0` M4 级内部去盖总览（6 级反光率清晰分离）** |
| ![v2.1.0 苹果一体机身外观](docs/images/v2_1/apple_hub_exterior.png) | ![v2.1.0 苹果内部装配总览](docs/images/v2_1/apple_hub_internal_open.png) |

---

## ✨ 同步包含 `v2.0.0`：工业设计审美认知 × 苹果一体成型与 M4 内部架构 × PCB 3D 凸起黄铜走线 × 日用器物美学（水杯/锅/碗/瓢/盆）

将 `product-ecad-mcad-studio` 从“结构正确”全面跃迁至**精致、唯美、和谐的工业设计审美体系**，打通电子产品与非电子日用器物全品类：
- **设计大师哲学与造型认知体系**（[`assets/design_aesthetics_rules.json`](product-ecad-mcad-studio/assets/design_aesthetics_rules.json)、[`references/industrial-design-aesthetics-and-apple-id.md`](product-ecad-mcad-studio/references/industrial-design-aesthetics-and-apple-id.md)、[`references/everyday-objects-and-vessel-craft.md`](product-ecad-mcad-studio/references/everyday-objects-and-vessel-craft.md) + **第 12 张 Cortico `≤350 token` 经验卡** [`design-aesthetics-apple-and-vessels.md`](product-ecad-mcad-studio/assets/experience_cards/design-aesthetics-apple-and-vessels.md)，`348/350` tokens）：
  - **彻底告别“直来直去硬盒子”**：沉淀 **G2/G3 超椭圆曲率连续**（`|x/a|^n + |y/b|^n = 1`，`n = 4.2–5.0`）、三级倒角层级（主轮廓 `R1` → 次级边框 `R2` → 触感微倒角 `R3`）、连续光影流线、黄金比例 / $\sqrt{2}$ 留白秩序，并系统吸收**柳宗理（Sori Yanagi）**、**原研哉（Kenya Hara）**、**深泽直人（Naoto Fukasawa）**、**佐藤大（Oki Sato / nendo）**与 Dieter Rams 的造型美学法则。
  - **苹果工业设计语言与 Mac mini M4 级内部架构**（[`scripts/3d_scripts/build_apple_style_compute_hub.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_apple_style_compute_hub.py)）：`127 × 127 × 48 mm` 整块铝锭无缝 G2/G3 超椭圆微珠喷砂银色 Unibody（正面零外露螺丝、底部 360° 内收哑黑悬浮散热阴影底座、齐平跑道形 USB-C 开孔、3.5 mm 音频孔、针孔白光 LED）；内部还原对称哑黑圆角主板、多裸片自研 SoC + 双 LPDDR5 内存颗粒、居中 36 叶离心鼓风机、纯铜扣 Fin 散热片、带 10 根金手指的可拆卸模块化 NVMe SSD、黑色折叠 FPC 排线与不锈钢 B2B 压片（`stackup_check.py`：**`0 错误 / 0 警告`**，`0` 裸方块）。
  - **PCB 表面 3D 凸起黄铜/铜走线与沉金触点微距强化**（`pcb_texture_gen.py` + `fine_package_builder.py`）：在哑黑阻焊 PCB 表面新增真实 `0.055 mm` 3D 立体倒角凸起金属黄铜/沉金走线（`Metallic = 1.0`、泪滴端头、阻焊开窗隔离沟）与 3D 立体凸起沉金测试/接触焊盘。
  - **非电子日用器物美学家族（水杯 · 锅 · 碗 · 瓢 · 盆）**（[`scripts/3d_scripts/build_everyday_vessels.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_everyday_vessels.py)）：采用变壁厚 Catmull-Rom 样条旋压工艺构建 5 件器物——**水杯**（青瓷灰绿哑光釉 + 旋压钛金属杯口）、**锅**（三层拉丝 304 不锈钢 + 红铜锅腹 + 穹顶盖 + 车削黄铜顶珠）、**碗**（侘寂铁点米白炻器釉 + 素烧陶土高足 *kodai*）、**瓢**（柳宗理风格拉丝钢铜勺斗 + 润油美国黑胡桃木柄）、**盆**（竖棱炭黑玄武岩粗陶盆 + 素烧底足），实测 100% 完整入画、零碰撞。
- **Blender 5.3.1 两轮 VIGA Critic 验收（`docs/images/v2_0/`，`1600×1200` Cycles）**：5 张核心展示图全部高分通过（苹果风格整机外观对比度 `187.1` / 裁切 `0.728%`；PCB 3D 黄铜走线微距对比度 `150.9` / 裁切 `0.014%`；五器物全家福对比度 `193.8` / 裁切 `1.703%`）。

| `v2.0.0` 苹果风整块铝锭无缝 Unibody（G2/G3 超椭圆与 360° 悬浮底座） | `v2.0.0` M4 级对称内部架构（哑黑圆角主板、居中涡轮风机与纯铜散热鳍片） |
| :---: | :---: |
| ![苹果风一体成型外观 v2.0.0](docs/images/v2_0/apple_hub_exterior.png) | ![苹果风内部架构 v2.0.0](docs/images/v2_0/apple_hub_internal_open.png) |
| **`v2.0.0` PCB 表面 3D 凸起黄铜走线、泪滴沉金触点与多核 SoC 微距（`0.014%` 裁切）** | **`v2.0.0` 非电子日用器物美学全家福（水杯 · 锅 · 碗 · 瓢 · 盆 · 零穿模）** |
| ![PCB 3D 黄铜走线微距 v2.0.0](docs/images/v2_0/apple_hub_pcb_brass_macro.png) | ![日用器物全家福 v2.0.0](docs/images/v2_0/vessels_family_hero.png) |

| `v2.0.0` 器物釉面与工艺微距（侘寂铁点炻器釉、素烧陶足与旋压钢铜拉丝质感） |
| :---: |
| ![日用器物工艺微距 v2.0.0](docs/images/v2_0/vessels_craft_closeup.png) |

---

## 🎬 同步包含 `v1.7.0`：厚重工业 CMF 质感 × 真实元器件色彩科学 × 电影级明暗故事感布光

深度融合 **RAL / OKLCH 60-30-10 工业配色法则**、**Taiyo LPI 阻焊透光机理**、**精密机加工光线捕手（Catchlight）**与 **VIGA / BlenderGym 视觉闭环自训练协议**，将渲染表现从“平光 3D 效果图”跃迁至**厚重、沉稳、有故事感的徕卡/苹果级实拍工业摄影**：
- **工业 CMF 配色与真实元器件色表**（[`assets/cmf_ral_palettes.json`](product-ecad-mcad-studio/assets/cmf_ral_palettes.json)）+ [`references/cmf-color-and-cinematic-lookdev.md`](product-ecad-mcad-studio/references/cmf-color-and-cinematic-lookdev.md) + **第 11 张 Cortico `≤350 token` 经验卡**（[`cmf-weight-and-storytelling-light.md`](product-ecad-mcad-studio/assets/experience_cards/cmf-weight-and-storytelling-light.md)，`335/350` tokens）：
  - **真实电子元器件色彩**：淘汰刺眼糖果绿 PCB 与粉嫩塑料色，升级为真实 **Taiyo 深橄榄绿 LPI 阻焊**（裸板 `8,30,17` / 铺铜 `15,48,26` / 走线 `26,70,36`，配 `Subsurface Weight = 0.05` 树脂透光感）、深钴蓝 MOV、沉稳赭黄 MKP-X2、尼吉康深夜蓝电解、琥珀黄 Kapton 胶带、厚重红古铜母排与深炭黑哑光 IC 环氧（`Specular IOR Level = 0.25`）。
  - **厚重机加工质感**：深炭黑喷砂硬质阳极铝壳体（`RAL 7021`）、`0.5 mm` 真实分型阴影缝、面板四周 `C0.35 mm` 钻石银微倒角光线捕手、真实内六角沉头 M2.5 螺钉、加深 CNC 散热槽与 `RAL 2004` 安全橙功能按键环（60-30-10 点睛色）。
  - **明暗故事感布光管线（`export_scene.py` `mood="cinematic_dark"`）**：`4500K` 低角度暖调长条刮光主灯（`spread 44°`）+ 实体黑旗吸光板（`Studio_NegFill_Flag`，相机不可见却在金属侧壁雕出厚重明暗滚降）+ 双机位防过曝 `7200K` 冷钢蓝轮廓光 + 哑光深玄武岩台面 + `70–82 mm` 长焦压缩与物理微景深（`f/7.1–f/11`）。
- **Blender 5.3.1 三轮 VIGA Critic 验收（`docs/images/v1_7/`，`1600×1200` Cycles）**：全部 6 图高光裁切压低至 **`0.009%–0.179%`**（`0` 裸方块、`0` 穿模），PCB 微距对比度 `175.6`，半剖图对比度 `129.0`（裁切 `0.009%`）。

| `v1.7.0` 深炭黑 140W GaN Hub（82mm 长焦 · `0.011%` 裁切） | `v1.7.0` 去盖立体 PCBA（Taiyo 深橄榄绿 · `0.179%` 裁切） |
| :---: | :---: |
| ![140W GaN Hub 外观 v1.7.0](docs/images/v1_7/hub_exterior.png) | ![140W GaN Hub 内部总览 v1.7.0](docs/images/v1_7/hub_internal_open.png) |
| **`v1.7.0` 徕卡感微距特写（78mm 景深 · 对比度 `175.6` · `0.011%` 裁切）** | **`v1.7.0` 明暗故事感半剖检验图（FR-4 切边 · `0.009%` 裁切）** |
| ![140W GaN Hub PCB 微距 v1.7.0](docs/images/v1_7/hub_pcb_closeup.png) | ![140W GaN Hub 半剖视图 v1.7.0](docs/images/v1_7/hub_half_section.png) |
| **`v1.7.0` 真实色彩微观主板图集（36 器件 · `0.013%` 裁切）** | **`v1.7.0` 暗调厚重宏观散热与装板铝壳图集（`0.014%` 裁切）** |
| ![微观主板图集 v1.7.0](docs/images/v1_7/micro_pcb_atlas.png) | ![宏观散热与网罩图集 v1.7.0](docs/images/v1_7/macro_thermal_mesh_atlas.png) |

---

## 🏆 同步包含 `v1.6.0`：4 贴图工业级 PCB × 零穿模机箱强约束 × 无边框 Alpha 丝印 × 140W GaN 智能 Hub 整机实测

彻底解决“绿板 + 塑料块”与元器件失真/穿模痛点，让接入本 Skill 的任意 Agent 具备工业级电子产品自主构造与防穿模校验能力：
- **4 贴图工业级 PBR PCB 引擎（`pcb_texture_gen.py` + `build_realistic_pcb_board`）**：为任意主板自动生成 UV 严格对齐的 `basecolor` + `metallic`（`Metallic=1.0` 沉金/喷锡焊盘、围边缝合过孔与 Mark 点）+ `roughness` + `bump`（35 µm 铜走线凸起与 FR-4 玻纤布纹）四套贴图，带分区铺铜、45° 曼哈顿走线及真实**暖黄编织 FR-4 玻纤切边**。
- **RGBA 透明底 Alpha 丝印与全套失真器件重建**：淘汰所有矩形不透明贴纸，改用透明底 RGBA 丝印（`alpha_stencil=True`）；重建 `mov_disc`（真实倒角平圆饼 + 蘸漆引脚靴 + `14D471K`）、`buzzer`（锐利哑光鼓形 +  recessed 黄铜压电片）、`em_relay`（纯正松乐蓝 PBT + 直印白字）、`fuse_clips`（透明硼硅玻璃管显露内部熔丝 + 叉形黄铜弹夹）、`shielded_smd_inductor`（`150` 合金一体电感）、`screw_terminal`（凹槽十字螺丝）、`fpc_zif` 及 `extruded_alu_section`（挤压铝壳内真实高密贴片主板）；同时在 `fine_package_builder.py` 修复 `heatsink` / `cm_choke` / `transformer_ee16` 严格按 `bbox_mm` 自适应缩放，杜绝紧凑机箱穿模。
- **零穿模机箱内腔强约束与 3D 立体自设计规范（`stackup_check.py` + [`enclosure-containment-and-3d-layout.md`](product-ecad-mcad-studio/references/enclosure-containment-and-3d-layout.md) + 第 10 张 Cortico 经验卡 `342/350` tokens）**：自动由 `enclosure_outer_mm` + `wall_thickness_mm` 反推内腔边界，硬拦截 `enclosure_wall_clipping`（板/件穿壁或撞加强筋/导轨）、`pcb_underside_clipping`（底面悬浮高度 `<1.5 mm`）、`enclosure_overflow` 及 `port_cutout_misaligned`（端口与 CNC 开孔错位）。
- **完整整机验证案例（[`build_smart_power_hub.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_smart_power_hub.py)）**：`114 × 74 × 32 mm` **140W GaN 智能桌面电源与 USB-C Hub**（38 器件 / 2 块 PCB / 双面贴装 / 正交前置 OLED 子板 / CNC 挤压铝壳与前后真实机加工开孔），经 `stackup_check.py` 与 Blender 5.3.1 三轮 Critic 实测通过（**0 错误 · 0 警告 · 0 裸方块 · 0 穿模**）。

| 140W GaN Hub 整机外观（CNC 开孔与 OLED · `0.004%` 裁切） | 去盖内部立体装配（38 器件 · 0 裸方块 · 0 穿模） |
| :---: | :---: |
| ![140W GaN Hub 外观 v1.6.0](docs/images/v1_6/hub_exterior.png) | ![140W GaN Hub 内部总览 v1.6.0](docs/images/v1_6/hub_internal_open.png) |
| **4 贴图沉金 PCB 微距（铜走线/过孔/磁环/EE16/散热鳍片）** | **半剖检验视图（FR-4 玻纤切边与零壁面穿模实证）** |
| ![140W GaN Hub PCB 微距 v1.6.0](docs/images/v1_6/hub_pcb_closeup.png) | ![140W GaN Hub 半剖视图 v1.6.0](docs/images/v1_6/hub_half_section.png) |
| **`v1.6.0` 升级版微观主板图集（36 器件 · FR-4 切边 · 零贴纸缝）** | **`v1.6.0` 升级版宏观散热、风扇与真实装板挤压铝壳图集** |
| ![微观主板图集 v1.6.0](docs/images/v1_6/micro_pcb_atlas.png) | ![宏观散热与网罩图集 v1.6.0](docs/images/v1_6/macro_thermal_mesh_atlas.png) |

---

## 💎 同步包含 `v1.5.0`：去塑料化物理 PBR 材质引擎 × OpenPBR F82 × CC0 棚拍 HDRI 与 AgX 自然光影

吸收实测物理数据库（`AntonPalmqvist/physically-based-api`，**CC0-1.0**）、**OpenPBR Surface**（`Apache-2.0`）分层能量守恒规范、**ShaderAgent** / **video-to-blender**（**MIT**）程序化节点与 AgX 校准工作流以及 **Poly Haven CC0** 棚拍 HDRI，彻底根治电子元器件“塑料感”与“发灰扁平光影”：
- **CC0 物理材质与光源基准表**（[`assets/pbr_physical_table.json`](product-ecad-mcad-studio/assets/pbr_physical_table.json)，内置 20 种真实金属线性反照率 + OpenPBR F82 边缘色偏、18 种实测介质 IOR、14 套电子器件材质预设、5 套棚拍色温预设）+ [`references/pbr-materials-and-shaders.md`](product-ecad-mcad-studio/references/pbr-materials-and-shaders.md) + [`references/lighting-and-agx-lookdev.md`](product-ecad-mcad-studio/references/lighting-and-agx-lookdev.md) + **第 9 张 Cortico `≤350 token` 经验卡**（[`photoreal-pbr-and-agx-lighting.md`](product-ecad-mcad-studio/assets/experience_cards/photoreal-pbr-and-agx-lighting.md)，`342/350` tokens）。
- **程序化微表面去塑料着色引擎（`FineMaterialBank`）**：全面淘汰纯标量 BSDF，自动在物体空间构建多频 `Noise` 微粗糙度 + 微凹凸 `Bump` + 缝隙 `Ambient Occlusion` + Cycles 微倒角高光 `ShaderNodeBevel`；精确区分暖香槟色镍/不锈钢（USB-C/屏蔽罩）、橘红紫铜/漆包铜清漆层、各向异性拉丝铝、回流焊微涟漪焊锡、ENIG 真金，并将 IC 环氧树脂/烧结铁氧体/橡胶的 `Specular IOR Level` 压低至 `0.28–0.36` 配矿物细喷砂肌理。
- **CC0 棚拍 HDRI + 非对称控光 AgX 管线**：[`scripts/fetch_pbr_material.py`](product-ecad-mcad-studio/scripts/fetch_pbr_material.py) 新增 `--type hdri` 自动拉取并校验 Poly Haven CC0 棚拍 EXR/HDR；`export_scene.py` 与 `build_component_atlas_demo.py` 集成倾角 HDRI 环境反射（离线自动回退至程序化 HDR 柔光箱穹顶）、带光束角（`spread 54°–68°`）的非对称矩形面光、`"AgX - Medium High Contrast"` 与 `glossy_bounces = 6`。
- **Blender 5.3.1 三轮 Critic 实测验收（`1600×1200` Cycles 56 采样）**：微观图集高光裁切仅 `0.138%`、对比度 `94.9`；宏观图集高光裁切 `0.112%`、对比度 `130.7`（较 `v1.2.0` 翻倍），金属反射与暗部阴影自然扎实。

| `v1.5.0` 去塑料化微观主板图集（CC0 HDRI + OpenPBR F82 + 微表面） | `v1.5.0` 自然光影宏观散热、机翼风扇与四类网罩图集 |
| :---: | :---: |
| ![微观主板图集 v1.5.0](docs/images/v1_5/micro_pcb_atlas.png) | ![宏观散热与网罩图集 v1.5.0](docs/images/v1_5/macro_thermal_mesh_atlas.png) |

---

## 🚀 同步包含 `v1.4.0`：四域电子元器件集成度原理 × 确定性集成审计脚本 × 高密度 3D 协同集成建模

- **四域集成架构参考文档**（[`references/integration-architecture.md`](product-ecad-mcad-studio/references/integration-architecture.md)）+ **第 8 张 Cortico `≤350 token` 经验卡**（[`integration-density-and-guardrails.md`](product-ecad-mcad-studio/assets/experience_cards/integration-density-and-guardrails.md)，`330/350` tokens）：
  - **架构定义、三条路径与 4 条解耦红线**：统筹**功能集成 × 物理集成 × 互连集成**与 4 类可量化公式度量；冻结软硬划分与接口基线（`N1` 重复编号、`N2` 方向冲突、`N3` 非法方向、`N5` 缺电压域、`N7` 幽灵引用）；明确**何时不该继续集成**（需求频变、强制二供、安全关键隔离 ISO 26262 / IPC-2221 强弱电隔离、散热路径趋近极限），严防“BOM 行数少 = 集成度高”的误区。
  - **电源树 DAG 与互连叠层先定**：将电源树作为有向无环图逐条核对（`PW7` 幽灵上游、`PW8` 供电/使能成环、`PW9` 悬空域、`PW13/PW14` 时序冲突、`PW16` 电压链不匹配）；先锁定叠层与连续参考平面再压布线密度（IPC-2141 / IPC-2226），对比板级 / SoC / SiP / 2.5D / 3D 封装热阻与返修代价。
  - **7 大高密度 3D 机电协同集成建模模式**：在 P4 建模阶段落地**双面贴装**（背面 BGA 正下方去耦 MLCC）、**双层主板/扣板 B2B 堆叠**、**软硬结合板/多段 FPC 折弯**、**多板正交穿槽互锁**、**L/U 形异形板与 L 型电池大器件避让嵌套**、**EMI 屏蔽罩-中框一体化散热桥**及**前置 DFT 探针列预留**。
  - **热/降额/FMEA/WCCA 铁律与三态审计**：严格遵循“缺数 ≠ 填错、缺数 ≠ 通过，绝不填 0”的三态审计口径，固化 `D4/D12` 降额红线、`S≥8` 单点失效强制闭环（`F13/F14`）及 `W8/W9/W14/W17` WCCA 极值校核。
- **零依赖审计与高密度堆叠脚本升级**：
  - 新增 [`scripts/integration_audit.py`](product-ecad-mcad-studio/scripts/integration_audit.py)（`audit` / `metrics` 子命令），一键执行四域机判与 3D 体积填充率/占板率统计。
  - 升级 [`scripts/stackup_check.py`](product-ecad-mcad-studio/scripts/stackup_check.py)，新增 `integration_metrics`、热源耦合（`thermal_coupling`）、去耦电容回路距离（`decoupling_distance`，兼容背面正下方贴装）与 DFT 测试点垂直遮挡（`dft_access_blocked`）校验。

## 📱 同步包含 `v1.3.0`：消费电子硬件知识库、3 份品类卡与 `compare_specs.py`

- 安全静态提取（只读 `pickletools`，零 `pickle.load` 风险）`zyovo-0829/GadgetGuide_AI-`（MIT）中的 370 段官方规格，沉淀结构化知识库 [`consumer_gadgets_kb.json`](product-ecad-mcad-studio/assets/electronics_kb/consumer_gadgets_kb.json)（覆盖 6 款旗舰 iPhone / MacBook）、新增 2 份整机品类卡（[`smartphone_flagship.json`](product-ecad-mcad-studio/assets/domain_cards/smartphone_flagship.json)、[`laptop_ultrabook.json`](product-ecad-mcad-studio/assets/domain_cards/laptop_ultrabook.json)）、[`references/consumer-electronics-specs.md`](product-ecad-mcad-studio/references/consumer-electronics-specs.md)、第 7 张 Cortico 经验卡（`326/350` tokens）及纯标准库对比脚本 [`scripts/compare_specs.py`](product-ecad-mcad-studio/scripts/compare_specs.py)（库外型号返回 `unverified_not_in_kb` 严防幻觉）。

---

## ✨ `v1.2.0` 重磅升级：8 大类视觉解剖图谱 × 内置立创开源参考图库 × 微/宏观与真通孔网罩建模器

基于 **52 张高清实物图与工程设计图**（[立创开源硬件平台 OSHWHub](https://oshwhub.com/) + Wikimedia Commons 开源微距图库）的逐项视觉解剖，并由 `cortico-world-self-evolution` 演进账本与经验卡闭环驱动：
- **Skill 内置 38 张精选参考图与立创工程设计图**（`assets/reference_gallery/`，总计 `3.61 MB`，完整索引于 `gallery_index.json`）：覆盖电子元器件 13 细类、PCB/FPC/屏蔽罩、显示屏/卡托、挤压铝壳内滑槽与 `13.0×6.1 mm` 开孔公差、离心鼓风机/散热片/防护网罩、多摄潜望模组，以及立创模块化原理图、2D 尺寸 PCB 与 3D CAD 图纸。
- **6 张 Cortico 标准 `≤350 token` 视觉经验卡**（`assets/experience_cards/`，实测 `291–344` tokens）+ 8 大类完整建模参考 [`references/visual-anatomy-atlas.md`](product-ecad-mcad-studio/references/visual-anatomy-atlas.md)。
- **新增 21 类微/宏观与真通孔网罩 3D 生成器**（`fine_extended_builder.py` + `build_component_atlas_demo.py`）：贴片阻容白陶瓷底与凹面焊锡弯月面、钽电容、贴片 V-chip 电解、SOT-23、QFN-24、3225 晶振、空心 USB-C 16P、FPC ZIF、轻触开关、松乐继电器、6 孔平板 RF 屏蔽罩、冲孔铜排、**9 叶拱度扭转真机翼轴流风扇**、**36 叶前弯离心鼓风机 + 裸铜散热鳍片**、**四类真通孔网罩**（六边形蜂窝网、同心圆防护网、`-42°` 斜百叶格栅、60° 错排圆孔扬声器/防尘网）、双热管扣 Fin 散热器、VCM 多摄 + 琥珀 FPC、Qi 平面螺旋线圈、硬币马达与挤压铝壳滑槽剖面。

| 微观主板 28 器件图集（301 对象 · 可见裸方块 = `0`） | 宏观机翼风扇、离心鼓风机与四类真通孔网罩图集（11 组 · 145 对象） |
| :---: | :---: |
| ![微观主板图集 v1.2.0](docs/images/v1_2/micro_pcb_atlas.png) | ![宏观散热与网罩图集 v1.2.0](docs/images/v1_2/macro_thermal_mesh_atlas.png) |

---

## 🔥 实测案例展示（v1.1.0 精细资产管线 · `可见裸方块 = 0`）

以下模型由数据驱动版 [`build_induction_cooker.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py) 在 **Blender 5.3.1** 中生成（标准台式单灶尺寸 `280 × 350 × 62 mm`，**487 个对象**、`1600×1200` Cycles 渲染），并经 [`stackup_check.py`](product-ecad-mcad-studio/scripts/stackup_check.py) 实测通过（**35 个元器件 + 2 块 PCB，0 干涉、0 悬空、0 警告、可见裸方块 = 0**）：

| 外观 CMF 影棚渲染图 | 去盖内部工程总览（立绕扁铜线盘 + Bezier 走线） |
| :---: | :---: |
| ![外观渲染图](docs/images/v1_1/exterior.png) | ![去盖内部图](docs/images/v1_1/internal_overview.png) |
| **PCB 微距特写（SMD 银端帽、QFP/SOIC/TO-220 引脚、12 鳍片与丝印）** | **Z 轴层叠装配爆炸图** |
| ![PCB 微距特写](docs/images/v1_1/pcb_closeup.png) | ![爆炸图](docs/images/v1_1/exploded.png) |

<details>
<summary><b>展开查看电磁炉 6 大集合与 9 大必选内部电子子系统拆解</b></summary>

1. **`01_Enclosure_Shell`（外壳与风道结构）**：镂空阻燃 PP/ABS 非金属底壳（避免线盘下方金属外壳产生涡流发热）、拉丝金属上边框、4 个防滑橡胶脚垫、风扇正下方同心圆进风栅格、尾部散热百叶、PCB 支撑柱与电源线护套。
2. **`02_Ceramic_Top_Panel`（微晶玻璃面板）**：`280 × 350 × 4 mm` 黑色微晶陶瓷玻璃板、耐高温硅胶密封圈、白色丝印加热定位环与触控图标、红色发光 `2100` 七段数码管显示窗。
3. **`03_Magnetic_Excitation_Coil`（励磁线盘与磁路）**：16 匝多股漆包利兹铜线励磁线圈与双引出线、耐高温 PBT/电木支架（`HDT > 180 °C`，UL94 V-0，含 4 根避让立柱）、**8 根径向 Mn-Zn 软磁铁氧体导磁磁条**（自动纠正永磁体误区，聚磁并屏蔽主板）、紧贴玻璃底面的中心弹簧锅底测温 NTC。
4. **`04_Main_Power_PCB`（主控与高压功率板，`136 × 200 × 1.6 mm`）**：划分强弱电隔离槽线，集成交流输入端子（`J_AC`）、15A 陶瓷保险丝（`F1`）、压敏电阻 MOV（`RV1`）、X2 安规薄膜电容（`C1`）、共模 EMI 滤波电感（`LF1`）、电流互感器（`CT1`）、经硅胶导热垫紧贴散热片的 GBU2510 整流桥（`BD1`）与 TO-247 功率 IGBT（`Q1`）、直流滤波电感（`L1`）、5µF/400V 滤波电容（`C2`）、0.3µF/1200V 谐振 MKP 电容（`C3`）、M4 黄铜线圈接线柱、辅助电源（`VIPer12A` + EE16 变压器 + 远离散热片 `42 mm` 的电解电容）、主控 MCU（`U1`）、LM339 四路比较器（`U2`）、驱动级、蜂鸣器（`BZ1`）及 JST 接插件。
5. **`05_Thermal_Airflow`（散热与风道）**：`96 × 34 × 23 mm` AL6063 挤出 7 鳍片铝散热器（鳍片方向与风道平行）、`100 × 100 × 18 mm` 7 叶 18V 直流无刷轴流风扇及双侧导风挡板。
6. **`06_UI_Control_Board`（前置按键显示子板）**：`170 × 34 × 1.6 mm` 前置电容触控/四位数码管显示板、4 根黄铜触控弹簧及大弯曲半径连接线束。

</details>

---

## 📦 安装包下载与快速安装

### 1. 官方预打包发行版（`v2.1.0`）

以下两个安装包均通过 `skill-creator` 官方打包工具前置校验（`✅ Skill is valid!`），内容完全一致，均包含纯净的 **121 个开放标准文件**（含 18 份参考文档、工业设计美学与大师造型法则 JSON、RAL/OKLCH 工业 CMF 配色表、6 级反光率分层 CC0 物理材质基准表、3 份整机品类卡、消费电子硬件知识库、38 张精选立创开源/微距参考图与设计图、13 张 Cortico `≤350 token` 经验卡及 32 个脚本；无 `__pycache__`、无任何客户端私有配置）：

| 安装包文件名 | 适用场景 | 直接下载链接 | 体积与校验 |
|---|---|---|---|
| **`product-ecad-mcad-studio.skill`** | 标准 `.skill` 单文件分发包，可直接导入支持 `.skill` 的 Agent 客户端 | [点击下载 `.skill`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v2.1.0/product-ecad-mcad-studio.skill) | `4,080,298 B` (`3.89 MB`) · `2f04063d...01f9` |
| **`product-ecad-mcad-studio.zip`** | 通用 `.zip` 解压包，Windows / macOS / Linux 一键解压即用 | [点击下载 `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v2.1.0/product-ecad-mcad-studio.zip) | `4,080,298 B` (`3.89 MB`) · `2f04063d...01f9` |
| **`product-ecad-mcad-studio-v2.1.0-renders.zip`** | `v2.1.0` 全套 `1600×1200` 磨砂颗粒与 6 级反光率演示图打包（7 张 PNG） | [点击下载渲染图包 `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v2.1.0/product-ecad-mcad-studio-v2.1.0-renders.zip) | `16,715,258 B` (`15.94 MB`) · `4ede9d16...ca49` |

完整 SHA-256 校验值（`.skill` 与 `.zip` 完全一致）：
```text
2f04063d3bac1e27cb1591d8a6c21c2adad842e17fe3c20c74a898b491c601f9
```

### 2. 一键快速安装命令

#### 方式一：安装到 Google Antigravity

- **Windows（PowerShell · 全局生效，推荐）**：
  ```powershell
  Invoke-WebRequest "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v2.1.0/product-ecad-mcad-studio.zip" -OutFile "$env:TEMP\product-ecad-mcad-studio.zip"
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath "$env:USERPROFILE\.gemini\config\skills" -Force
  ```
- **Windows（PowerShell · 仅当前工作区生效）**：
  ```powershell
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath ".\.agents\skills" -Force
  ```
- **macOS / Linux（Bash · 全局生效）**：
  ```bash
  curl -fsSL -o /tmp/product-ecad-mcad-studio.zip \
    "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v2.1.0/product-ecad-mcad-studio.zip"
  mkdir -p ~/.gemini/config/skills && unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.gemini/config/skills
  ```

#### 方式二：安装到 Claude Code / Codex / Gemini CLI / Cursor

将 `product-ecad-mcad-studio.zip` 解压至对应客户端的 skills 根目录（确保解压后存在 `<skills目录>/product-ecad-mcad-studio/SKILL.md`）：

| Agent 客户端 / 运行时 | 用户全局安装目录 | 项目 / 工作区级目录 |
|---|---|---|
| **Google Antigravity** | `~/.gemini/config/skills/` | `<工作区>/.agents/skills/` |
| **跨运行时通用标准目录**（Codex / Gemini CLI / Copilot CLI） | `~/.agents/skills/` | `<仓库>/.agents/skills/` |
| **Claude Code** | `~/.claude/skills/` | `<仓库>/.claude/skills/` |
| **Cursor** | `~/.cursor/skills/` | `<仓库>/.cursor/skills/` |

```bash
# 示例：同时安装到跨运行时目录 ~/.agents/skills/ 与 Claude Code ~/.claude/skills/
mkdir -p ~/.agents/skills ~/.claude/skills
unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.agents/skills
unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.claude/skills
```

#### 方式三：通过 `git clone` 源码安装

```bash
git clone https://github.com/lyc00712/product-ecad-mcad-studio.git
cp -r product-ecad-mcad-studio/product-ecad-mcad-studio ~/.gemini/config/skills/
```

### 3. 安装后快速验证与可选增强依赖

```bash
# 核心脚本零第三方依赖，仅需 Python 3.9+ 标准库即可直接运行：
python ~/.gemini/config/skills/product-ecad-mcad-studio/scripts/search_parts.py --help
python ~/.gemini/config/skills/product-ecad-mcad-studio/scripts/stackup_check.py --help
```

- **可选 Python 依赖**（未安装时技能包会自动安全降级并给出提示）：
  ```bash
  pip install circuit-agent-client ecadlib codetocad kicad-python jsonschema
  ```
- **可选 MCP 服务**（宿主客户端已接入时自动优先调用）：
  - **PartReel MCP**：`https://mcp.partreel.com/mcp`（免 API Key）
  - **MCP for Blender**：执行 `uvx mcp-for-blender install-addon` 安装插件，在 Blender 偏好设置启用 `Interface: MCP for Blender`，按 `N` 打开侧边栏点击 **Start MCP Server**。
- **可选桌面端工具**：Blender 4.x / 5.2 LTS / 5.3+（无头 CLI 或实时视口）、KiCad 9+（`kicad-cli`）。

更多环境配置细节请参阅 [INSTALL.md](INSTALL.md)。

---

## 🔄 P0 – P6 端到端硬件设计工作流

```text
P0 工程等级与软件确认    确认 A（概念演示）/ B（工程装配）/ C（可投板制造）等级与 3D 软件，自动纠正 blander 等拼写
        │
        ▼
P1 功能拆解与物理纠偏    先建「功能 → 子系统 → 元器件类别」树，加载 domain_cards，立即纠正违背物理原理的清单
        │
        ▼
P2 选型、消歧与归一化    本地 KB (kb_store.py) → PartReel (search_parts.py) / ecadlib → 原厂 Datasheet 兜底
        │                全部经 normalize_part.py 统一为 mm 单位 + 溯源门禁 + proxy_3d 标记
        ▼
P3 确定性电路与网表校验  优先调用 CircuitAgent 积木，缺失时安全降级为「原厂参考电路人工确认」，严禁编造走线
        │                经 circuit_bridge.py 校验位号唯一、端点存在、接地完整，区分 unmatched 与 not_requested
        ▼
P4 外观、内腔与物理检查  外壳分件赋 CMF 材质，KiCad Y 翻转映射贴板，运行 stackup_check.py 通过 6 项硬约束门禁
        │
        ▼
P5 ECAD ↔ MCAD 协同      kicad_export.py 探测 kicad-cli 导出 STEP/BOM；无 KiCad 时自动生成代理板框并注明未布线
        │
        ▼
P6 可追溯成果交付        原生工程 + STEP + GLB；多视角外观 / 内部半剖 / 去盖总览 / 爆炸图 + 可追溯 BOM 与免责声明
```

---

## 🛠️ 内置 8 个独立脚本说明（零第三方强制依赖）

所有脚本均支持 `--help` 参数自查（Agent 按黑盒方式调用），核心 6 个脚本纯 Python 标准库实现，3D 脚本同时兼容无头 CLI、Blender MCP 与 Blender 内置编辑器三种运行方式：

| 脚本路径 | 核心功能 | 常用命令示例 |
|---|---|---|
| `scripts/search_parts.py` | 直连 PartReel REST API（`parts.json` / `parts/{id}.json`）、关键词打分搜索、本地磁盘缓存、3D URL 判空下载与 CC-BY-4.0 署名 | `python scripts/search_parts.py get usb_c_16p` |
| `scripts/normalize_part.py` | 多源字段归一化为 `part.schema.json`、`mm/cm/m/mil/in` 换算、双来源/Datasheet页码溯源门禁与 `proxy_3d` 标记 | `python scripts/normalize_part.py --input raw.json --export-unit m --strict` |
| `scripts/kb_store.py` | 本地元器件库（默认 `./.part_kb/`，支持 `--dir`）增删改查、按 `part_domain` 隔离检索、导出 Markdown/CSV/JSON BOM | `python scripts/kb_store.py export-bom --format md` |
| `scripts/circuit_bridge.py` | 封装 `circuit-agent-client` 调用（未安装不造假）+ 网表 Schema/语义校验（位号唯一、端点有效、接地完整） | `python scripts/circuit_bridge.py validate netlist.json` |
| `scripts/integration_audit.py` | 四域三态集成度审计（接口基线 N1–N7、电源树 DAG PW7–PW16、SI/PI 叠层、降额/FMEA/WCCA、解耦红线）及 3D 填充率度量 | `python scripts/integration_audit.py audit spec.json --strict` |
| `scripts/compare_specs.py` | 消费电子硬件知识库查询与多产品 Markdown 对比表生成（库外返回 `unverified_not_in_kb` 严防幻觉） | `python scripts/compare_specs.py compare "iPhone 15 Pro" "iPhone 16 Pro"` |
| `scripts/stackup_check.py` | 纯 Python 3D 物理与高密集成校验：AABB 干涉、KiCad Y 翻转、正反面贴板、散热贴合与热耦合、去耦回路距离、DFT 探针遮挡、强弱电间距、线圈隔磁高度与集成度指标 | `python scripts/stackup_check.py layout.json` |
| `scripts/kicad_export.py` | 用 `shutil.which` 探测 `kicad-cli` 并导出 STEP/BOM，同时探测 `kicad-python` IPC API；缺失时输出带声明的代理板框 | `python scripts/kicad_export.py probe` |
| `scripts/3d_scripts/build_induction_cooker.py` | 参数化 Blender 电磁炉整机装配脚本（支持无头 CLI、Blender MCP、Blender 内运行及 `--export-layout-json`） | `blender -b --python scripts/3d_scripts/build_induction_cooker.py -- --output ./out --render --export-glb` |
| `scripts/3d_scripts/export_scene.py` | 兼容 Blender 4.x / 5.x 的 GLB 导出、影棚布光、无损半剖切面与 Z 轴爆炸图渲染辅助模块 | `blender -b --python scripts/3d_scripts/export_scene.py -- --help` |

---

## 🔌 已核验的 6 大 ECAD 平台与消歧规则

| 平台 / 工具 | 核心能力与严格约束 |
|---|---|
| **PartReel** | 公开免密钥 REST API（`21,668+` 器件：`.kicad_sym`/`.kicad_mod`/`.step`/`.glb`），可选 MCP `https://mcp.partreel.com/mcp`。自动判空部分仅 2D 无 3D 的器件，并保留 `"PartReel"`（`CC-BY-4.0`）署名。 |
| **CircuitAgent** | GitHub `mo9652962-ai/circuit-agent`（PyPI `circuit-agent-client`，alpha）。LLM 仅选择预验证 CircuitBlocks 与参数，由确定性代码生成网表；明确向用户报告 `unmatched`（不支持功能），绝不与 `not_requested` 混淆。 |
| **ecadlib** | PyPI `ecadlib`（MIT）：BOM 分诊、IPC-7351B 焊盘生成、符号引脚规范（输入左/输出右/电源上/地下）、补 STEP 3D 模型与停产检查；存疑件标 `hold_for_review`。 |
| **OpenParts 同名消歧** | 严格区分 **OpenPartsLibrary**（FreeCAD 机械标准件库）、**openparts.nexiondev.com**（OpenSCAD 零件目录）与 **Seeed OPL**（PCBA 电子贴片库），通过 Schema 级 `part_domain` 字段彻底隔离。 |
| **CodeToCAD** | PyPI `codetocad`：一套 Python 脚本分发至 Blender/Fusion/Onshape；先探测后端可用性，失败自动退回原生 API；浮点默认米/弧度（支持 `"5mm"`）。 |
| **KiCad 9+** | 优先官方 `kicad-python`（IPC API）与无头 `kicad-cli`；旧 SWIG `pcbnew` 自 KiCad 9.0 起已弃用，仅作降级兼容。 |

---

## 🖥️ 7 款主流 3D 软件双轨适配矩阵

| 建模轨道 | 支持软件 | 原生脚本接口 / 桥接方式 | 跨软件交换格式 |
|---|---|---|---|
| **外观渲染与爆炸图轨道** | **Blender**（自动纠正 `blander`）、**Maya**、**3ds Max** | `bpy`、`maya.cmds`、`pymxs` / MAXScript | **GLB** (glTF 2.0)、FBX |
| **精密结构与公差装配轨道** | **Rhino**、**SOLIDWORKS**、**Fusion 360**、**CATIA** | RhinoCommon / `rhinoscriptsyntax`、COM (`win32com.client`)、`adsk.core`/`adsk.fusion`、`pycatia` / COM | **STEP** (AP214 / AP242)、`.3dm` |

- **单位硬约束**：内部数据统一 **毫米（`mm`）**；传给 Blender / SOLIDWORKS / CodeToCAD 显式乘 `0.001`，传给 Fusion 360 / Maya 显式乘 `0.1`。
- **坐标硬约束**：KiCad PCB 映射到 Z 轴向上 3D 场景时必须执行 `y_3d = -y_kicad` 并区分顶面（`rot_x = 0°`）与底面（`rot_x = 180°`）。
- **无损改模原则**：基于用户已有模型修改时，未要求部分保持原始尺寸、透视与方向不变。

---

## 🛡️ 6 维物理约束与安全门禁

1. **包围盒零干涉**：全局 3D AABB 碰撞检测，仅对显式声明的导热贴合面（如 IGBT/整流桥与散热片）放行接触。
2. **PCB 板面贴合精度**：器件底面/顶面与对应 PCB 表面误差 `≤ 0.5 mm`，严禁悬空或嵌入基板。
3. **热管理与风道**：功率器件距散热片 `≤ 1.0 mm`；热敏电解电容距热源/散热片 `≥ 15.0 mm`；保证风扇 → 散热片鳍片 → 排风口风道畅通。
4. **强弱电安全间距（IPC-2221 基线）**：自动检查高压区（`HV_AC` / `HV_DC` / `HV_SWITCH`）与低压控制区（`LV_*`）间距 `≥ 6.0 mm`。
5. **磁路屏蔽与防涡流**：线盘与主控板垂直净距 `≥ 16.0 mm`，线盘下配软磁铁氧体磁条，底壳采用非金属阻燃材质。
6. **装配与线束空间**：接插件预留 `≥ 8–12 mm` 插拔空间，线束弯曲半径 `≥ 5 × 线径`。

---

## 📂 仓库结构与自动化验证结果

```text
.
├── product-ecad-mcad-studio/        # 纯净可直接安装的开放标准 Skill 包（17 个文件）
│   ├── SKILL.md                     # 128 行 (<500), 13.5 KB (<24 KB), 仅标准 frontmatter 字段
│   ├── assets/                      # part.schema.json, netlist.schema.json, domain_cards/induction_cooker.json
│   ├── references/                  # 5 份渐进式披露专业参考文档
│   └── scripts/                     # 6 个纯标准库 Python 脚本 + 2 个 Blender bpy 脚本
├── dev_tests/
│   ├── validate_skill.py            # 33 项开放标准与纯净度校验脚本
│   └── test_scripts.py              # 17 项单元测试、物理校验与 PartReel 真实联网缓存测试
├── docs/images/                     # Blender 5.3.1 实跑渲染展示图
├── .github/workflows/validate.yml   # GitHub Actions 云端自动验证工作流
├── INSTALL.md                       # 跨 Agent 安装与可选依赖说明
├── VALIDATION_REPORT.md             # 完整测试与 Blender 实跑验证报告
└── LICENSE                          # MIT 开源协议
```

| 验证套件 | 实测结果 | 覆盖重点 |
|---|---|---|
| `python -B dev_tests/validate_skill.py` | **110 / 110 通过** | 开放标准 frontmatter（`v2.1.0`）、93 行 / 18.0 KB、18 份参考文档、19 份 JSON（6 级反光率物理材质表 + CMF 色表 + 美学规则库）、38 张内置精选图库、13 张 Cortico `≤350 token` 经验卡（`291–348` tokens）、10 个 `<350` 行 `model_sources` 模块、32 个脚本 `py_compile` 与 `--help` 退出码 `0` |
| `python -B dev_tests/test_scripts.py` | **26 / 26 通过** | `v2.1.0` 芯片/PCB 磨砂颗粒与 6 级反光率分层校验（粗糙度跨度 `0.82`、介质反光率跨度 `0.44`）、`v2.0.0` 工业美学规则库、苹果风计算主机（`0 错误/0 警告`）与五器物全家福、3D 凸起黄铜/沉金 PCB 走线、RAL/OKLCH CMF 与 Taiyo PCB 色彩科学、4 贴图 PBR PCB 与 RGBA 透明丝印、机箱防穿模门禁、38 器件 140W GaN Hub 整机 `0 错误/0 警告`、CC0 PBR F82、Poly Haven HDRI、四域集成审计、消费电子知识库对比、KiCad GitLab STEP / CC0 PBR / PartReel / `sourcing_hub`、35 器件电磁炉叠层 `0 错误` |
| GitHub Actions CI (`ubuntu-latest`) | **绿色通过** | 每次推送与 PR 自动执行全套校验 |
| Blender 5.3.1 视觉 QA 实测 | **100% PASS（磨砂颗粒 · 6 级反光率）** | `v2.1.0` 芯片/PCB 磨砂颗粒与 6 级反光率分层 7 视图（4 轮 VIGA 评审通过，`hub_pcb_closeup` 对比度 `216.6`、`apple_hub_exterior` 裁切 `0.608%`）+ `v2.0.0` 五器物全家福（5 视图）+ `v1.1.0` 电磁炉整机（487 对象，4 视图） |

---

## 📄 开源协议、署名与高压安规声明

- **开源协议**：本项目代码、Schema、脚本与文档遵循 **[MIT License](LICENSE)**。
- **素材署名**：通过 [PartReel](https://partreel.com) 下载的元器件模型与封装遵循 **CC-BY-4.0** 协议，分发时需保留 `"PartReel"` 署名。
- **高压安规声明**：涉及 220V 交流市电及 1000V+ 谐振高压的产品设计（如电磁炉）在概念级与工程级交付仅供方案评估与结构验证；进入 C 级投板制造前，必须由持证电子安规工程师完成爬电距离、电气间隙、耐压绝缘及 EMC 合规终审（IEC 60335-2-9 / GB 4706.29 / IPC-2221）。
