<div align="center">

# Product ECAD-MCAD Studio

**跨 Agent 通用的工业产品设计（ID）× 电子元器件选型与网表校验（ECAD）× 参数化 3D 建模（MCAD / DCC）开放标准技能包**

[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2563EB?style=flat-square)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20%E6%A0%87%E5%87%86%E5%BA%93-3776AB?style=flat-square)](https://www.python.org/)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.3%20%E5%B7%B2%E5%AE%9E%E6%B5%8B-F5792A?style=flat-square)](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py)
[![Release v5.1.0](https://img.shields.io/badge/Release-v5.1.0-6366F1?style=flat-square)](https://github.com/lyc00712/product-ecad-mcad-studio/releases)
[![Validate Skill](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml/badge.svg)](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml)

[English](README.md) | **简体中文** · [📦 安装包下载与快速安装 (`v5.1.0`)](#-安装包下载与快速安装) · [安装文档](INSTALL.md) · [实测验证报告](VALIDATION_REPORT.md)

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

## 🔒 `v5.1.0` 重大升级：强制「先整体装配校验（`t = 0`）→ 再程序化拆分爆炸（`t = 0 → t = 1`）」

彻底根除“直接在爆炸坐标硬编码零件”导致的物理尺寸穿帮问题（例如旧版电钻 `72×106 mm` 大电池包与 `50×68 mm` 托架根本无法装进 `43×76 mm` 握把底座）。从 `v5.1.0` 起，全技能强制执行 **先建完整闭合实体 → 自动通过 `t = 0` 包容性与配合门禁（`0 errors`）→ 渲染装配证明图 → 仅用 `Empty` 枢轴纯平移爆炸 → 渲染爆炸图** 的闭环契约：
- **纯 Python `t = 0` 包容性与配合门禁**（[`exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)）：
  - `verify_assembled_t0_containment`：三轴腔体越界检查（`enclosure_overflow`）、插接底面配合检查（`mating_footprint_mismatch`）与内部禁碰检查（`internal_collision`）；`--self-test` 实测精准拦截旧版异常电钻（`5` 项错误），放行扩口电池座新版电钻（`0` 错误）。
  - `extract_blender_subassembly_aabbs_mm`、`create_subassembly_pivots`、`set_explosion_factor(..., t=0.0 -> 1.0)`：**零缩放、零偷换网格**，确保每个拆散零件在数学上都能严丝合缝装回 `t = 0` 完整整机。
- **第 27 张 Cortico 经验卡**（[`assemble-first-t0-to-exploded.md`](product-ecad-mcad-studio/assets/experience_cards/assemble-first-t0-to-exploded.md)，`320/350` tokens）、强化 `SKILL.md` 核心红线 #2（`23,315` B），并全面重构 3 套旗舰验证脚本：
  - **无刷锂电钻（`174` 网格 / `0` 错误）**：握把底部平滑扩口成 `76×108 mm` 电池鞋与全封闭 5 节 18V 电池包 `1:1` 吻合；`Subsurf(PRESERVE_CORNERS)` 先于 `Solidify` 合缝至 `0.4 mm` 细线；尾盖内收、开放式扳机护弓平滑绕行、`t = 1` 清晰暴露铝制 MOSFET 散热鳍片。
  - **紧凑数码相机（`0` 错误）**：闭合 `94×56×26 mm` 拉丝银前后壳；**零布尔 64-quad 径向桥接前面板**（彻底告别布尔 n-gon 穿帮，清晰圆孔露出镀膜镜片 + 锐利 `KAIRO / Optik-Tessar` UV 印刷 + 镀铬框闪光灯/取景器）；电池独居左侧仓位；`Mode_Dial_*` 全部子件绑定后壳同步爆炸。
  - **性能电动轿跑（`239` 网格 / `0` 错误）**：布尔前先闭合底面/首尾成水密流形并清理轮眉内桶面；钴蓝车顶严密落座 A/B/C 柱；**前舱重构为纯电双同轴驱动电机 + 减速箱 + 鳍片 SiC 逆变器 + 800V 橙色高压线束**；前杠/大灯/水箱严格按真实拆卸顺序爆炸（`front_bumper -760` → `headlamps -480` → `radiator -320`）。

| 产品 | 整机装配物理验证图（`t = 0`，`0` 包容/干涉错误） | 程序化枢轴爆炸图（`t = 1`，同一网格纯平移） |
| :--- | :---: | :---: |
| **无刷锂电钻**（`warm_editorial_gradient`） | ![v5.1.0 电钻装配验证图 t=0](docs/images/v5_1/drill_assembled_t0.png) | ![v5.1.0 电钻爆炸图 t=1](docs/images/v5_1/drill_warm_gradient_exploded.png) |
| **紧凑数码相机**（`surgical_pure_white`） | ![v5.1.0 相机装配验证图 t=0](docs/images/v5_1/camera_assembled_t0.png) | ![v5.1.0 相机爆炸图 t=1](docs/images/v5_1/camera_surgical_white_exploded.png) |
| **性能电动轿跑**（`white_ghost_radial`） | ![v5.1.0 电动轿跑装配验证图 t=0](docs/images/v5_1/ev_assembled_t0.png) | ![v5.1.0 电动轿跑爆炸图 t=1](docs/images/v5_1/ev_ghost_radial_exploded.png) |

---

## 🏭 同步包含 `v5.0.0`：工业级 OEM 产品拆解架构（7 大强制写实工程层）

将三套旗舰爆炸图从“高质量概念 CG”进一步推进到 **OEM 工业级拆解标准**（**视觉均值跃升：`v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 8.5` → `v5.0 ~8.8/10`**）：
- **工业级 OEM 拆解工具包**（[`scripts/3d_scripts/industrial_cad_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/industrial_cad_kit.py) + [`references/industrial-grade-disassembly-standards.md`](product-ecad-mcad-studio/references/industrial-grade-disassembly-standards.md) + **第 26 张经验卡** [`industrial-grade-exploded-cad.md`](product-ecad-mcad-studio/assets/experience_cards/industrial-grade-exploded-cad.md)，`292/350` tokens）：
  1. **滚动轴承与精密运动件**：`608ZZ` 深沟球轴承（内外圈、镀铬钢球、黄铜保持架）、7 叶片光圈快门环、离合钢球凸轮及 12 层硅钢叠片 BLDC 定子。
  2. **真 3D 拉伸 U 型翻边冲压钣金**：严格保持 `0.48–0.55 mm` 真实薄钣金厚度，配连续弯折外周 U 槽翻边（`2.0–2.4 mm`）、压筋环与 90° 折弯耳片。
  3. **同轴紧固件阵列**：沿装配轴心精准排布带内槽与弹簧垫圈的 M1.4 / Torx T10 螺钉阵列。
  4. **扫掠多芯线束与柔性排线贴片**：彩色 Catmull-Rom 绝缘多芯线束、热缩管套、白色 JST 插头，并在琥珀色 Kapton 排线上焊装微型 SMD 元件。
  5. **光学与整车专属总成**：LCC 陶瓷底座 + 24 颗金线焊盘虹彩 CMOS 传感器；全宽曲面 U 型宝石蓝前包围 + 双 LED 透镜大灯/DRL 灯刃 + 水箱端盖与水管 + 铝制转向机/波纹防尘套/拉杆 + OEM 多层仪表台/双表盘/悬浮屏/三辐方向盘/换挡台 + 双盘 20 筋通风打孔 Brembo 刹车。
  6. **工业级外壳与注塑电池支架**：内收 7 条防滑纹 TPE 与 5 个沉头螺孔的电动工具双壳、扳机护弓与腰带钩；牧田风注塑 5 节圆柱电芯支架、H 型点焊镍带与平贴琥珀 Kapton 绝缘膜。
  7. **纯白地面接触阴影与透亮鬼影壳**：`Backfacing` 背面透明剔除 + `Is Diffuse Ray` 隔离环境漫反射 + 定向 `SUN` 主光压出锐利自然接触阴影。

| `surgical_pure_white`：紧凑数码相机（`141` 网格 / `10` 层 / `~9.0/10`） | `warm_editorial_gradient`：无刷锂电钻（`185` 网格 / `10` 层 / `~8.7/10`） | `white_ghost_radial`：性能电动轿跑（`243` 网格 / `9` 层 / `~8.8/10`） |
| :---: | :---: | :---: |
| ![v5.0.0 紧凑数码相机纯白爆炸图](docs/images/v5_0/camera_surgical_white_exploded.png) | ![v5.0.0 无刷电钻暖渐变爆炸图](docs/images/v5_0/drill_warm_gradient_exploded.png) | ![v5.0.0 电动轿跑幽灵外壳爆炸图](docs/images/v5_0/ev_ghost_radial_exploded.png) |

---

## 🏆 同步包含 `v4.2.0`：实物级 Class-A 外壳造型 × 异形冲压不锈钢笼架 × 五座幽灵轿跑 × 纯白接触阴影

针对“外观接近真实实物、拆解结构与参考图高度一致”的核心要求完成结构级重构（**视觉均值由 `v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 ~8.5/10`**）：
- **可复用 Class-A 实物曲面建模工具包**（[`scripts/3d_scripts/class_a_surfacing_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/class_a_surfacing_kit.py)，自测 PASS）：
  - **一体包边胶囊曲面相机外壳（`make_wrap_around_camera_shell`）**：还原 Cyber-shot 曲面外壳与镜头鼓包，正面 `KAIRO / Optik-Tessar / OT* / Cyber-Shot` 标识直接 UV 贴合金属曲面（告别悬浮贴片），顶部嵌入快门/电源键与水平横置 `330V 150uF` 电容及琥珀色 Kapton 排线。
  - **防崩布尔异形冲压笼架（`make_asymmetric_stamped_cage`）**：基于不对称 2D 多边形轮廓生成日式冲压中框，内置刀具两两不相交校验（`_ensure_min_sep`）、自动回滚 `EXACT` 布尔与布尔后追加 90° 折弯翻边耳片。
  - **一体连续人体工学电钻双壳（`make_sculpted_drill_clamshell`）**：单面连续放样（顶部弧形机筒 → 凹陷握颈 → S 型握把 → 扩张电池靴，`Solidify + Subsurf L2`），消除重复握把与颈部接缝，配斜向三角加强筋、贴合式防滑 TPE、内收散热百叶、内侧电机半弧托架与带 4 根垂直导向销的紧凑电池栈。
  - **15 截面快背幽灵轿跑（`make_class_a_sedan_ghost_body`）、五座内饰与高密机舱**：引擎盖隆起筋线、轮拱外扩、顺序开孔轮拱与前后车窗形成真实 A/B/C 柱；Subsurf L2 前排运动桶椅 + 后排 3 人长椅（均配镀铬头枕杆）；铸铝散热筋缸体、双气门室盖、**6 根扫掠弯管进气歧管与稳压腔**、皮带轮系、冷却水管、塔顶/顶吧与高压橙线。
- **透亮银灰幽灵壳与纯白地面阴影**（[`scripts/3d_scripts/photoreal_lookdev_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/photoreal_lookdev_kit.py)）：
  - `Backfacing` 直连 `Transparent BSDF` 彻底消除双层鬼影壳死黑吸光；`Is Diffuse Ray` 将环境漫反射压至 `0.08`（保留 `1.15` 高光反射），配合定向 `SUN` 主光（`energy=6.5, angle=8°`）在纯白 `#FFFFFF` 上压出清晰的四轮、轮毂、前铲与底盘柔和灰影。

| `surgical_pure_white`：紧凑数码相机（`116` 网格 / `9` 层 / `~8.6/10`） | `warm_editorial_gradient`：无刷锂电钻（`158` 网格 / `8` 层 / `~8.4/10`） | `white_ghost_radial`：性能电动轿跑（`196` 网格 / `7` 层 / `~8.5/10`） |
| :---: | :---: | :---: |
| ![v4.2.0 紧凑数码相机纯白爆炸图](docs/images/v4_2/camera_surgical_white_exploded.png) | ![v4.2.0 无刷电钻暖渐变爆炸图](docs/images/v4_2/drill_warm_gradient_exploded.png) | ![v4.2.0 电动轿跑幽灵外壳爆炸图](docs/images/v4_2/ev_ghost_radial_exploded.png) |

---

## 📸 同步包含 `v4.1.0`：KeyShot 黑白针式布光 × 四层表面瑕疵 × 2K 丝印贴图 × Class-A 级造型重构

面向 **真实、材质、瑕疵、光影、造型、配色** 六大维度系统缩窄与商业实拍爆炸图的差距，全面升级为 KeyShot 影棚级渲染管线：
- **KeyShot 黑白针式布光与四层表面瑕疵引擎**（[`scripts/3d_scripts/photoreal_lookdev_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/photoreal_lookdev_kit.py) + [`references/photoreal-exploded-lookdev-and-imperfections.md`](product-ecad-mcad-studio/references/photoreal-exploded-lookdev-and-imperfections.md) + **第 25 张经验卡** [`photoreal-imperfections-and-keyshot-lighting.md`](product-ecad-mcad-studio/assets/experience_cards/photoreal-imperfections-and-keyshot-lighting.md)，`305/350` tokens）：
  - **黑白针式布光影棚**：近黑反射基底 + 相机不可见窄白条灯 + 吸光黑旗负补光挡板 + `Light Path -> Is Camera Ray` 纯白 `#FFFFFF` / 暖灰棕→珍珠白渐变隔离；全程保留零件间真实投影（`visible_shadow=True`）。
  - **四层物理瑕疵**：缝隙 AO 压暗与粗糙度提升、Cycles `ShaderNodeBevel` 微倒角高光、低频指纹/油膜/模流粗糙度扰动、方向性拉丝/VDI 晒纹/橡胶微孔/Kapton 铜走线凹凸。
  - **汽车专属材质**：透明熏灰蓝薄层挡风玻璃着色器（`make_automotive_windshield_glass`）与锐化深镀铬菲涅耳鬼影外壳（`make_automotive_ghost_shell`），配合定向 `SUN` 光源在 `KS_Shadow_Catcher` 上形成清晰接触阴影。
- **三套旗舰 Class-A 重构（Blender 5.3.1 Cycles，`96 spp`，R1 → R6 迭代验收）**：
  - 修复 R1 区域光过曝（`14.0 -> 2.2`，`-2.67 EV`），迭代解决 R2 暗部与材质对比、厚青色挡风玻璃、平板天窗穿模与 R4/R5 相机中框布尔回归问题；补充斜向三角加强筋、18650 电池正极帽/卷边、MOSFET PCB 承载座、轿跑 A/C 柱、后视镜、钴蓝侧裙、桶椅头枕杆与轮毂 5 颗螺栓（**视觉均值由 `R1 3.4` → `R2 5.5` → `R6 ~7.8/10`**；坦诚说明：纯参数化 `bpy` 造型在超细曲面过渡上仍低于 50 万面原厂 STEP 数模，但材质、光影与结构层次已大幅跃升）。

| `surgical_pure_white`：紧凑数码相机（`110` 网格 / `9` 层） | `warm_editorial_gradient`：无刷锂电钻（`154` 网格 / `8` 层） | `white_ghost_radial`：性能电动轿跑（`177` 网格 / `7` 层） |
| :---: | :---: | :---: |
| ![v4.1.0 紧凑数码相机纯白爆炸图](docs/images/v4_1/camera_surgical_white_exploded.png) | ![v4.1.0 无刷电钻暖渐变爆炸图](docs/images/v4_1/drill_warm_gradient_exploded.png) | ![v4.1.0 电动轿跑幽灵外壳爆炸图](docs/images/v4_1/ev_ghost_radial_exploded.png) |

---

## 💥 同步包含 `v4.0.0`：大师级复杂产品爆炸图引擎 × 三大 AgX 影棚风格 × 24 类大众产品内部架构库

基于 **IMA 设计竞赛知识库 25 份逐图核验的产品爆炸图**（识别并纠正 5 处标题错配）与 **10 类大众产品完整拆解 BOM 架构**，固化商业作品集级多层复杂爆炸图标准，确保任意产品拆解都具备强视觉冲击力与真实工程细节：
- **24 类通用产品内部架构库与审计 CLI**（[`assets/universal_product_exploded_architectures.json`](product-ecad-mcad-studio/assets/universal_product_exploded_architectures.json) + [`references/universal-product-exploded-architectures.md`](product-ecad-mcad-studio/references/universal-product-exploded-architectures.md) + [`scripts/exploded_blueprint.py`](product-ecad-mcad-studio/scripts/exploded_blueprint.py) + **第 24 张经验卡** [`master-complex-exploded-views.md`](product-ecad-mcad-studio/assets/experience_cards/master-complex-exploded-views.md)，`311/350` tokens）：
  - 强制复杂度门禁：**`≥ 6` 拆解分层**、**`≥ 42` 真实零件**、**`0` 可见裸方块**、**`show_trace_lines=False`**（25 张参考图无一使用杂乱虚线），强制包含五大真实结构特征（`interior_ribs`、`metal_midframe`、`fasteners_and_seals`、`pcb_or_gear_train`、`fpc_harness_linkages`）。
- **高复杂度 `bmesh` 构件库与三大 AgX 影棚预设**（[`scripts/3d_scripts/complex_exploded_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/complex_exploded_kit.py) + 升级版 [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)）：
  - **`surgical_pure_white`**：Cycles `Is Camera Ray` 纯白 `#FFFFFF`（`Strength=32.0` 抗 AgX 压灰）、高对比 HDRI + 不可见黑旗吸光卡、紧密 38° 对角多米诺堆叠（`tight_editorial`）。
  - **`warm_editorial_gradient`**：暖灰棕（`#9C8B7D`）→ 珍珠白（`#EFEAE5`）无缝对角渐变影棚、纵向分层 + 对称 `±X` 中空带筋曲面双壳剥离。
  - **`white_ghost_radial`**：纯白 `#FFFFFF` + Cycles `is_shadow_catcher=True` 柔和接触阴影地板 + Fresnel 清漆透明幽灵外壳 + 四轮径向刹车盘/卡钳/轮胎/轮毂拆解。
- **三套旗舰 Blender 5.3.1 Cycles 实测对比（`3 / 3 视觉质检 PASS`，历经 R1 → R4 严格复审）**：

| `surgical_pure_white`：紧凑数码相机（`88` 网格 / `9` 层） | `warm_editorial_gradient`：无刷锂电钻（`117` 网格 / `8` 层） | `white_ghost_radial`：性能电动轿跑（`100` 网格 / `7` 层） |
| :---: | :---: | :---: |
| ![v4.0.0 紧凑数码相机纯白爆炸图](docs/images/v4_0/camera_surgical_white_exploded.png) | ![v4.0.0 无刷电钻暖渐变爆炸图](docs/images/v4_0/drill_warm_gradient_exploded.png) | ![v4.0.0 电动轿跑幽灵外壳爆炸图](docs/images/v4_0/ev_ghost_radial_exploded.png) |

---

## 🔩 同步包含 `v3.4.0`：真实 3D ISO 内螺纹 × Torx 梅花精工微细节 × 反肥皂盒锐利雕塑造型 × 8 套 AgX 校准 `60-25-12-3` CMF 体系

针对“螺丝孔洞无内螺纹、小部件细节不足、整体造型偏圆润、配色集成度一般”的痛点，系统融合 **IMA 共享知识库 8 份获奖竞赛展板**、**ISO 261/262/68-1 / ISO 10664 / ISO 14581 / DIN 912 / DIN 76-1 标准**、**开源 3D 参数化模型库（`BOSL2`、`bd_warehouse`、`FreeCAD_FastenersWB`）**与 **Leica / Teenage Engineering / B&O / Sony / Braun / Nothing 设计语言**：
- **真实 3D ISO 60° 内部母螺纹与 Torx T10 精密紧固件**（[`references/precision-micro-details-and-threaded-fasteners.md`](product-ecad-mcad-studio/references/precision-micro-details-and-threaded-fasteners.md) + [`scripts/3d_scripts/precision_detail_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/precision_detail_kit.py) + **第 22 张经验卡** [`precision-threads-fasteners-and-microdetails.md`](product-ecad-mcad-studio/assets/experience_cards/precision-threads-fasteners-and-microdetails.md)，`328/350` tokens）：
  - 纯 `bmesh` `add_internal_threaded_boss` 在攻丝孔与热熔铜螺母内部雕刻真实 60° 螺旋内螺纹（`H=0.866025P`、`d1=D-1.082532P`、内牙顶宽 `P/4`）、`45°` 孔口导入倒角与 `EdgeSplit` 锐利法线分离。
  - 纯 `bmesh` `add_iso_precision_screw` 生成 ISO 14581 / DIN 912 真实螺旋外螺纹（外牙顶宽 `P/8`）、DIN 76-1 退刀槽（`dg=d-1.6P`）以及清晰 6 瓣 Torx 梅花内槽（`T5–T30`）。
- **反“肥皂盒”锐利雕塑感工业造型语法**（[`references/sculpted-form-grammar-and-cmf-harmony.md`](product-ecad-mcad-studio/references/sculpted-form-grammar-and-cmf-harmony.md) + **第 23 张经验卡** [`sculpted-sharp-forms-and-cmf-cohesion.md`](product-ecad-mcad-studio/assets/experience_cards/sculpted-sharp-forms-and-cmf-cohesion.md)，`336/350` tokens）：
  - 三级倒角体系（主轮廓 `C0.8–1.8 mm × 45°` 钻石切边高光与紧凑 `R2.5–5.0 mm` 竖向转角、次级面板 `C0.3–0.6 mm`、三级微倒角 `C0.12–0.20 mm`）、`0.5–1.5°` 微拱面、`0.5×0.4 mm` 塑料「间（Ma）」阴影分缝、`1:6–1:10` 悬浮内收底座及 `61.8/38.2` 黄金分割比例。
- **8 套 AgX 校准 `60-25-12-3` CMF 配色设计系统**（[`assets/cmf_design_systems_v34.json`](product-ecad-mcad-studio/assets/cmf_design_systems_v34.json)）：覆盖 *Leica 钛灰香槟铜*、*TE 银白信号橙*、*Snow Peak 沙钛玄武岩*、*B&O 北欧橄榄黄铜*、*Sony 黑曜赤铜*、*Braun 暖石石墨*、*Nothing 雪花烟熏* 与 *Polestar 斯堪的纳维亚蓝金*，严格锁定深色电介质 `≥0.020`、深色金属 `≥0.032`（配 F82 镜面着色）、哑光白 `≤0.68`。
- **旗舰级 Blender 5.3.1 Cycles 实测验证（[`build_pro_field_dac_v34.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_pro_field_dac_v34.py)，`3/3` 视觉质检 PASS）**：**Leica × TE × B&O 精密便携监听解码器 Field Audio DAC（`132 × 68 × 26 mm`，`86` 网格，`min_z = 0.0 mm`，`visible_bare_box_count = 0`）**—— 历经 R1 `0/3` → R2 `1/3` → R3 **`3/3 PASS`**。

| `v3.4.0` Hero：`C1.5 mm` 钻石切边、Leica CMF 与菱形滚花旋钮 | `v3.4.0` 微距：真实 3D ISO 60° 孔内母螺纹与 Torx T10 梅花螺钉 | `v3.4.0` 六向爆炸：黑金 PCB（`18` 颗贴片）与精密开孔 |
| :---: | :---: | :---: |
| ![v3.4.0 Field DAC Hero](docs/images/v3_4/field_dac_hero.png) | ![v3.4.0 Field DAC Macro Internal Threads & Torx T10](docs/images/v3_4/field_dac_macro_threads_torx.png) | ![v3.4.0 Field DAC 6-Axis Exploded](docs/images/v3_4/field_dac_exploded_6axis.png) |

---

## 🛠️ 同步包含 `v3.3.0`：开源 Code-CAD / ECAD-CI 生态 × 全工艺结构 DFM × NASA/VDI 3400 人机晒纹 × Parker IP 防水/热/EMC 协同设计

汇集 **GitHub 开源仓库**、**Protolabs / Xometry / BASF / MIT 2.008**、**NASA-STD-3001 / MIL-STD-1472 / VDI 3400 / Mold-Tech** 与 **Parker ORD 5700 / TI / IEC 62368-1 / Henry Ott EMC** 的高密度零重复工程标准，**零第三方强制依赖**：
- **开源 Code-CAD 与声明式 ECAD-CI 生态**（[`references/code-cad-and-ecad-ci-ecosystem.md`](product-ecad-mcad-studio/references/code-cad-and-ecad-ci-ecosystem.md)）：覆盖 `build123d` + `bd_warehouse`（Apache-2.0 原生 B-Rep STEP）、`CadQuery`、`BOSL2`、`manifold3d`/`trimesh`/`cascadio` 水密布尔、`KiBot` 无头 KiCad 9 CI、`kicadStepUpMod` FreeCAD↔KiCad 双向推拉、`InteractiveHtmlBom`、`KiKit`、`atopile`/`tscircuit`/`SKiDL`、可选 MCP 伴侣及 OSHWA vs McMaster/TraceParts 原始 STEP 再分发红线。
- **全工艺制造 DFM 与公差体系**（[`references/manufacturing-dfm-and-tolerances.md`](product-ecad-mcad-studio/references/manufacturing-dfm-and-tolerances.md) + [`assets/dfm_engineering_rules.json`](product-ecad-mcad-studio/assets/dfm_engineering_rules.json) + **第 19 张经验卡** [`dfm-molding-cnc-sheetmetal-3dp.md`](product-ecad-mcad-studio/assets/experience_cards/dfm-molding-cnc-sheetmetal-3dp.md)）：9 种注塑树脂参数、加强筋防缩水比例（`0.50–0.60×t`）、蚀刻纹拔模角、Ruthex/CNC Kitchen 热熔铜螺母、BASF 悬臂卡扣公式（线性渐变 `1.635×`/抛物线 `2.0×` 挠度增益）、CNC 加工与 ISO 286-2 配合、钣金展开（`BA`/`OSSB`/`BD`、5052 vs 6061-T6 折弯防裂、PEM 压铆件边距）及 FDM/SLA/SLS/MJF 打印公差。
- **人机工程、VDI 3400 / Mold-Tech 晒纹 PBR 映射与产品微工艺**（[`references/ergonomics-and-vdi-cmf-standards.md`](product-ecad-mcad-studio/references/ergonomics-and-vdi-cmf-standards.md) + [`assets/ergonomics_and_vdi_textures.json`](product-ecad-mcad-studio/assets/ergonomics_and_vdi_textures.json) + **第 20 张经验卡** [`ergonomics-vdi-textures-and-microcraft.md`](product-ecad-mcad-studio/assets/experience_cards/ergonomics-vdi-textures-and-microcraft.md)）：成人手部百分位尺寸、握持/旋钮/按键力学、完整 `VDI 12–45`（`Ra`/`Rz`/拔模角/Blender Roughness & Bump 映射）及 `MT-11000..MT-11500` 表、60° 喇叭孔开孔率公式、隐藏式透光微孔（Dead-Front `0.6–0.8 mm` / `Ø20–50 µm`）、UL 817 线缆护套与嵌入式硅胶脚垫。
- **IP 防水密封、热流道与 EMC/ESD 机电协同**（[`references/ip-sealing-thermal-and-emc-codesign.md`](product-ecad-mcad-studio/references/ip-sealing-thermal-and-emc-codesign.md) + **第 21 张经验卡** [`ip-sealing-thermal-emc-and-code-cad.md`](product-ecad-mcad-studio/assets/experience_cards/ip-sealing-thermal-emc-and-code-cad.md)）：Parker ORD 5700 O型圈压扁率（`20–25%`）与填充率（`70–80%`, 禁 `>90%`）、ePTFE 防水透气膜、自然（`6–12 mm`）/强迫（`1.5–3.5 mm`）散热齿距、TIM 压缩比、TI 热过孔热阻（`~185 °C/W`/孔）、IEC 62368-1 表面接触温升（长时 `48°C`）、EMC `λ/20` 孔缝限值（`2.4 GHz` 下 `6.25 mm`）、ESD 迷宫止口及 2.4 GHz 天线净空。
- **零依赖确定性审计 CLI [`scripts/dfm_audit.py`](product-ecad-mcad-studio/scripts/dfm_audit.py)**：7 大子命令（`im-rib`、`snap-fit`、`oring-gland`、`sheet-metal`、`emc-thermal`、`vdi-lookup`、`emit-cad`）。
- **实时 Blender 5.3.1 MCP 旗舰验证（[`build_ip67_field_speaker.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_ip67_field_speaker.py)，`4/4` + 六向爆炸 `PASS`）**：IP67 户外便携声学音箱（`148 × 54 × 72 mm`，`223` 精细网格，`min_z = 0.0 mm`，`visible_bare_box_count = 0`，`2112×1280` 4 贴图走线 PCB 与平面 ENIG 2.4 GHz IFA 天线、UV 激光丝印 `TAS5825M`/`QCC5171`、`60°` 真孔铝格栅 `OAR = 46.27%`、Parker ORD 5700 O 型圈槽 `22.5%` 压缩率 / `76.48%` 填充率、`VDI 27` vs `VDI 15` 晒纹对比及六向正交爆炸图）。

| `v3.3.0` Hero：`VDI 27`/`VDI 15` CMF、`60°` 透声孔与菱形滚花 | `v3.3.0` 纵剖面：Parker O 型圈、4 贴图走线 PCB 与激光丝印芯片 |
| :---: | :---: |
| ![v3.3.0 IP67 Speaker Hero](docs/images/v3_3/ip67_speaker_hero.png) | ![v3.3.0 IP67 Speaker Cutaway](docs/images/v3_3/ip67_speaker_cutaway.png) |
| **`v3.3.0` 微距：`VDI 27` 晒纹、中空 USB-C 与平面 IFA 天线** | **`v3.3.0` 六向正交爆炸图（`+Z/-Z/+Y/-Y/-X/+X`）** |
| ![v3.3.0 IP67 Speaker Macro](docs/images/v3_3/ip67_speaker_closeup.png) | ![v3.3.0 IP67 Speaker 6-Axis Exploded](docs/images/v3_3/ip67_speaker_exploded_6axis.png) |

---

## 🏯 同步包含 `v3.2.0`：日本工业设计大师著作体系 × IMA 作品集级爆炸图与 CMF-to-Form 工艺语法 × 日式分解图/断面图（6/6 视觉质检 PASS）

针对“工具几何偏生硬、整体造型不够优雅”的审美痛点，系统萃取 **7 位日本工业设计大师权威著作**（柳宗理、深泽直人、原研哉、黑川雅之、荣久庵宪司、佐藤大 / nendo、清水吉治《プロダクトデザインのための製図》）并结合 **22 份竞赛/获奖级产品爆炸图与 CMF 细节视觉规范**，全面重塑 Skill 的造型优雅度、材质真实感与作品集级拆解表现力：
- **日本工业设计大师法则、黑川八大审美意识与 CMF-to-Form 工艺语法**（[`references/japanese-industrial-design-mastery.md`](product-ecad-mcad-studio/references/japanese-industrial-design-mastery.md) + [`assets/japanese_design_grammar.json`](product-ecad-mcad-studio/assets/japanese_design_grammar.json) + **第 18 张 Cortico `≤350 token` 经验卡** [`japanese-design-books-and-form-craft.md`](product-ecad-mcad-studio/assets/experience_cards/japanese-design-books-and-form-craft.md)）：
  - **造型与微工艺规范**：Catmull-Rom 连续有机壶身与喇叭口平滑根部圆角（柳宗理）、金属套环/端箍收口（Ferrule）、纯平微凹嵌入式黄铜轻触键（`0.5–0.8 mm` 阴影缝，深泽直人）、`1.5–4.0 mm` 悬浮「间（Ma）」阴影缝、顺纹哑光黑胡桃/桧木直纹车削工艺（`Coat = 0.0`）以及自下而上渐变 2700K 暖光磨砂白瓷灯罩（原研哉）。
  - **作品集级日式分解图（*Bunkaizu*）与断面图（*Danmenzu*）引擎升级**（[`references/exploded-view-3d-modeling.md`](product-ecad-mcad-studio/references/exploded-view-3d-modeling.md) + [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)）：新增按产品明度匹配的 `setup_japanese_studio_stage(product_tone="dark"|"light")`（深炭黑产品配明亮暖宣纸 `#F1EFEA`，白瓷发光产品配暖浅石膏灰 `#CFCBC3` + 菲涅尔轮廓光 + 相机不可见黑旗吸光板）；默认采用无杂乱虚线的隐式同轴 `14°` 长焦（`105–112 mm`）零 2D 叠压排版；新增 `set_exploded_shadow_casting(..., False)` 消除上层悬空件向下投射脏阴影；统一 `180°` `Y=0` 平面剖切与冷灰建筑剖面色封盖。
  - **新增 8 张日本工艺开源参考图（`10_japanese_design_craft`）**：严格筛选 Wikimedia Commons 开源授权实拍（Sony Walkman TPS-L2 拆解/内部、日本急须陶壶、Olympus OM-1 米谷美久极简机身、金轮继传统木榫与分解图、手冲细嘴壶工艺），内置图库总数达 **61 张**。
- **Blender 5.3.1 双旗舰日式工业设计实测（`docs/images/v3_2/`，5 轮严格视觉评审 = 6/6 PASS）**：
  - [`build_jp_pour_over_kettle.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_jp_pour_over_kettle.py)：**14 零件 BALMUDA × 柳宗理手冲细嘴电水壶**（`4` 子装配、`4` 爆炸轴、`0` 重叠）—— 组装 Hero（深墨黑哑光壶身、顺纹润油深胡桃木弧形手柄与顶珠配香槟黄铜套环、齐平倒角底座拨片与 2400K 暖琥珀指示灯）、统一 `180°` *Danmenzu* 剖切（7 孔不锈钢滤网、连通水底的蒸汽管与黄铜套圈、对称铜芯加热环管截面、深炭黑 PPS Strix 360° 温控器与同心拉丝黄铜触点环）及无杂乱虚线同轴爆炸图。
  - [`build_jp_aroma_diffuser_lamp.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_jp_aroma_diffuser_lamp.py)：**14 零件 MUJI × 原研哉 × 深泽直人超声波香薰氛围灯**（`6` 子装配、`3` 爆炸轴、`0` 重叠）—— 组装 Hero（2700K 自下而上暖光磨砂白瓷灯罩、精密直纹日本桧木底座与纯平嵌入式黄铜微按键）、统一 `180°` *Danmenzu* 剖切（冷灰建筑剖面封盖、冰蓝半透明水体、带支撑筋的防溅挡板、深炭灰暖光 LED 环截面、中空炭黑涡轮风机蜗壳显露弧形叶轮与黄铜电机轴芯）及无重叠高反差同轴爆炸图。

---

## 🏛️ 同步包含 `v3.1.0`：三层专利 CPC 寻源体系 × iFixit 合规红线 × 14 类日常机械结构库 × 53 图开源图库 × Dieter Rams / Apple / 日本大师美学深化

让日常普通产品的内部结构复刻告别“盲猜”，以**公有领域专利剖视图**、**严格开源授权实拍图库**与**工业设计大师级外饰语法**建立完整闭环：
- **三层专利 CPC 寻源与合规门禁**（[`references/patent-and-open-sourcing-guide.md`](product-ecad-mcad-studio/references/patent-and-open-sourcing-guide.md) + [`assets/patent_cpc_recipes.json`](product-ecad-mcad-studio/assets/patent_cpc_recipes.json) + [`scripts/patent_query_builder.py`](product-ecad-mcad-studio/scripts/patent_query_builder.py) + **第 16 张 Cortico `≤350 token` 经验卡** [`patent-cpc-and-open-sourcing.md`](product-ecad-mcad-studio/assets/experience_cards/patent-cpc-and-open-sourcing.md)，`334/350` tokens）：
  - 固化 **16 条经核验的 CPC 专利分类配方**（`B25B13/46` 棘轮扳手、`B43L9/04` 齿轮圆规、`B43K21/00` 自动铅笔、`A47J41/02` 真空保温杯、`E05B27/00` 弹子锁芯、`B05B11/10` 乳液泵、`A47J42/00` 锥刀磨豆机、`G03B9/02` 镜头光圈、`G04B15/00` 机械擒纵、`H05B6/12` 电磁炉线盘等），一键生成 Google Patents、Espacenet、Lens.org、WIPO Patentscope 与 Wikimedia Commons 检索链接。
  - **严格固化 iFixit（`CC-BY-NC-SA`）合规红线**：`patent_query_builder.py check-compliance` 自动拦截 iFixit 自动化抓取（返回 `BLOCKED_RED_LINE` 退出码 `2`），并强制校验图片真实二进制魔数与扩展名一致，杜绝 MIME 错配报错。
- **14 类日常机械结构库 × 53 图开源图库 × Dieter Rams / Apple / 日本设计大师美学深化**（[`assets/mechanical_mechanisms_kb.json`](product-ecad-mcad-studio/assets/mechanical_mechanisms_kb.json) + [`references/industrial-design-aesthetics-and-apple-id.md`](product-ecad-mcad-studio/references/industrial-design-aesthetics-and-apple-id.md) + **第 17 张 Cortico `≤350 token` 经验卡** [`rams-apple-japanese-aesthetics.md`](product-ecad-mcad-studio/assets/experience_cards/rams-apple-japanese-aesthetics.md)，`343/350` tokens）：
  - 机械家族由 10 类扩充至 **14 类**（新增 72 齿可逆棘轮扳手、齿轮头绘图圆规、弹子锁芯剪切线机构、机械定时器与手表擒纵机构）。
  - 从 Wikimedia Commons 精选并逐张校验 **15 张严格开源授权（`CC0` / `Public Domain` / `CC-BY` / `CC-BY-SA`，零 NC/ND）** 实拍与剖视图，新增 `08_mechanical_internals`（8 张）与 `09_industrial_design_aesthetics`（7 张：Dieter Rams Braun SK 4 / ET66 / T1000 / T3、Apple Mac mini 一体机身、柳宗理蝴蝶凳、深泽直人 INFOBAR 2），内置图库总数达 **53 张**。
- **Blender 5.3.1 双旗舰精密机械工具实测（`docs/images/v3_1/`，6/6 视觉评审 PASS）**：
  - [`build_ratchet_wrench.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_ratchet_wrench.py)：**14 零件 72 齿可逆棘轮扳手**（`4` 子装配、`4` 爆炸轴、`0` 重叠）—— 组装 Hero、纯 `bmesh` 顶开剖切（温润缎面黄铜 72 齿齿轮与轴颈、炭黑 DLC 双齿棘爪啮合、镜面限位钢珠与螺旋弹簧，裁切仅 `0.337%`）及多轴 ISO 虚线爆炸图。
  - [`build_drawing_compass.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_drawing_compass.py)：**14 零件齿轮头精密绘图圆规**（`4` 子装配、`4` 爆炸轴、`0` 重叠）—— 组装 Hero（48 点平滑叉头、Dieter Rams 深绯红点缀环、暗蓝钢台阶式针尖）、纯 `bmesh` 剖切（双 18 齿平顶黄铜同步扇形齿轮 + 滚花黄铜中轮与左右旋丝杆）及多轴 ISO 虚线爆炸图。

---

## ⚙️ 同步包含 `v3.0.0`：非电子纯机械运动结构知识库（10 大机构家族）× 通用多轴 3D 爆炸图建模技能

全面拓展至**无电子元器件的纯物理机械产品领域**（推拉、旋转、棘轮、三瓣夹爪、硅胶密封与真空隔热、双单向阀泵体、钢珠定位磨豆、卡口泄压阀、四连杆阻尼铰链），并将**工业级 3D 爆炸图拆解排版与 ISO 虚线引擎**沉淀为通用技能模块：
- **10 大类非电子机械结构与运动学知识库**（[`assets/mechanical_mechanisms_kb.json`](product-ecad-mcad-studio/assets/mechanical_mechanisms_kb.json) + [`references/mechanical-structures-and-kinematics.md`](product-ecad-mcad-studio/references/mechanical-structures-and-kinematics.md) + **第 14 张 Cortico `≤350 token` 经验卡** [`mechanical-kinematics-and-mechanisms.md`](product-ecad-mcad-studio/assets/experience_cards/mechanical-kinematics-and-mechanisms.md)，`349/350` tokens）：
  - 覆盖**绘图自动铅笔**（三瓣黄铜夹芯爪 + 锁紧套环 + 螺旋复位弹簧 + 硅胶防回缩圈 + DIN 82 菱形滚花 + 六角笔杆 + 3 孔冲压笔夹）、**双层真空弹盖保温水杯**（304/316 双层真空夹层 + 铜箔隔热 wrap + 真空吸气剂 + 多头螺纹 + 瓶口/饮水口/透气阀三重硅胶密封 + 按压锁扣与扭簧翻盖）、按动圆珠笔双凸轮棘轮、三套管螺旋口红升降机构、双单向阀乳液泵、手摇锥刀磨豆机钢珠刻度盘、复合杠杆指甲剪与滑块美工刀、相机镜头多头螺旋对焦与光圈叶片、高压锅卡口防爆阀、阻尼铰链与折叠伞骨架。
- **专设 3D 爆炸图拆解建模引擎**（[`references/exploded-view-3d-modeling.md`](product-ecad-mcad-studio/references/exploded-view-3d-modeling.md) + [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py) + **第 15 张 Cortico `≤350 token` 经验卡** [`exploded-view-3d-decomposition.md`](product-ecad-mcad-studio/assets/experience_cards/exploded-view-3d-decomposition.md)，`349/350` tokens）：
  - 确定性多轴零重叠 AABB 自动间距算法（`组间间距 = 1.6–2.1× 组内间距`）、物理 3D ISO 虚线对齐引导线（`build_dashed_trace_lines`）、全装配长焦防裁切自动构图（`compute_camera_fit_for_objects`）、自适应无缝弧形影棚（`setup_exploded_studio_stage`）及真实 `bmesh` 机械原语（3D 扫掠螺旋压簧与扭簧、DIN 82 菱形滚花、阶梯螺纹、O 型密封圈）。
- **Blender 5.3.1 双旗舰机械产品实测（`docs/images/v3_0/`，6/6 视觉评审 PASS）**：
  - [`build_mechanical_pencil.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_mechanical_pencil.py)：**17 零件六角菱形滚花金属绘图自动铅笔**（`4` 子装配、`3` 爆炸轴、`0` 重叠）—— 组装 Hero、纵剖半剖（清晰展示三瓣黄铜夹爪开槽、连续石墨铅芯、螺旋弹簧与螺纹套筒）及多轴 ISO 虚线爆炸图。
  - [`build_insulated_bottle.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_insulated_bottle.py)：**16 零件双层真空弹盖不锈钢保温水杯**（`5` 子装配、`4` 爆炸轴、`0` 重叠）—— 组装 Hero、纯 `bmesh` 270° 纵剖（2.4 mm 真空层、亮铜箔隔热层、底部吸气剂、剖切 O 型圈与盖内硅胶塞）及斜角多轴 ISO 虚线爆炸图。

---

## 🔬 同步包含 `v2.1.0`：芯片与电子器物磨砂颗粒质感 × 哑光磨砂 PCB 表面 × 6 级反光率分层矩阵（彻底打破反光率趋同）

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

### 1. 官方预打包发行版（`v3.0.0`）

以下两个安装包均通过 `skill-creator` 官方打包工具前置校验（`✅ Skill is valid!`），内容完全一致，均包含纯净的 **129 个开放标准文件**（含 20 份参考文档、10 大类非电子机械结构知识库、工业设计美学法则 JSON、RAL/OKLCH 工业 CMF 配色表、6 级反光率 CC0 物理材质表、3 份整机品类卡、消费电子硬件知识库、38 张精选立创开源/微距参考图与设计图、15 张 Cortico `≤350 token` 经验卡及 35 个脚本含通用 `exploded_view_engine.py`；无 `__pycache__`、无任何客户端私有配置）：

| 安装包文件名 | 适用场景 | 直接下载链接 | 体积与校验 |
|---|---|---|---|
| **`product-ecad-mcad-studio.skill`** | 标准 `.skill` 单文件分发包，可直接导入支持 `.skill` 的 Agent 客户端 | [点击下载 `.skill`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.skill) | `4,121,097 B` (`3.93 MB`) · `17de1db3...ea84` |
| **`product-ecad-mcad-studio.zip`** | 通用 `.zip` 解压包，Windows / macOS / Linux 一键解压即用 | [点击下载 `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip) | `4,121,097 B` (`3.93 MB`) · `17de1db3...ea84` |
| **`product-ecad-mcad-studio-v3.0.0-renders.zip`** | `v3.0.0` 全套 `1600×1200` 机械结构与多轴爆炸图打包（6 张 PNG） | [点击下载渲染图包 `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio-v3.0.0-renders.zip) | `11,493,198 B` (`10.96 MB`) · `a988715c...3a21` |

完整 SHA-256 校验值（`.skill` 与 `.zip` 完全一致）：
```text
17de1db38397b8af441989fe9af7b71d7762efe8533087771bc0d3f5ed63ea84
```

### 2. 一键快速安装命令

#### 方式一：安装到 Google Antigravity

- **Windows（PowerShell · 全局生效，推荐）**：
  ```powershell
  Invoke-WebRequest "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip" -OutFile "$env:TEMP\product-ecad-mcad-studio.zip"
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath "$env:USERPROFILE\.gemini\config\skills" -Force
  ```
- **Windows（PowerShell · 仅当前工作区生效）**：
  ```powershell
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath ".\.agents\skills" -Force
  ```
- **macOS / Linux（Bash · 全局生效）**：
  ```bash
  curl -fsSL -o /tmp/product-ecad-mcad-studio.zip \
    "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip"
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
| `python -B dev_tests/validate_skill.py` | **157 / 157 通过** | 开放标准 frontmatter（`v5.0.0`）、103 行 / 22.9 KB、31 份参考文档、26 份 JSON（含 24 类爆炸图架构库与 v3.4 CMF/ISO 螺纹库）、61 张精选图库、26 张 Cortico `≤350 token` 经验卡、10 个 `<350` 行 `model_sources` 模块、52 个脚本 `py_compile` 与 `--help` 退出码 `0` |
| `python -B dev_tests/test_scripts.py` | **35 / 35 通过** | `v5.0.0` `industrial_cad_kit.py` 与 7 大写实工程层、`v4.2.0` `class_a_surfacing_kit.py` 与透亮鬼影壳/地面阴影、`v4.1.0` KeyShot 针式布光与四层瑕疵工具包（`photoreal_lookdev_kit.py`）、`v4.0.0` 24 类爆炸图库 / `exploded_blueprint.py` / `complex_exploded_kit.py` / `tight_editorial`、`v3.4.0` ISO 60° 内外螺纹与 Torx T10、`v3.3.0` DFM/VDI/O型圈/EMC CLI、`v3.2.0` 日式分解图、`v3.1.0` 专利 CPC 寻源、`v3.0.0` 机械运动学、`v2.1.0` 6 级反光率、`v2.0.0` 美学/五器物、KiCad/PartReel/ambientCG/Poly Haven/`sourcing_hub` 实网管线 |
| GitHub Actions CI (`ubuntu-latest`) | **绿色通过** | 每次推送与 PR 自动执行全套校验 |
| Blender 5.3.1 视觉 QA 实测 | **100% PASS（工业级 · OEM 拆解）** | `v5.0.0` 工业级三大风格爆炸图（`v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 8.5` → `v5.0 ~8.8/10`：相机 `141` 网格 / `10` 层、电钻 `185` 网格 / `10` 层、电动轿跑 `243` 网格 / `9` 层，`96 spp`）+ `v4.2`/`v4.1`/`v4.0` 基线 + `v3.4.0` Field DAC（3/3 PASS）+ `v3.3.0` IP67 音箱（4/4 + 六向 PASS）+ `v3.2.0` 水壶/香薰灯（6/6 PASS）+ `v3.1.0` 棘轮/圆规（6/6 PASS） |

---

## 📄 开源协议、署名与高压安规声明

- **开源协议**：本项目代码、Schema、脚本与文档遵循 **[MIT License](LICENSE)**。
- **素材署名**：通过 [PartReel](https://partreel.com) 下载的元器件模型与封装遵循 **CC-BY-4.0** 协议，分发时需保留 `"PartReel"` 署名。
- **高压安规声明**：涉及 220V 交流市电及 1000V+ 谐振高压的产品设计（如电磁炉）在概念级与工程级交付仅供方案评估与结构验证；进入 C 级投板制造前，必须由持证电子安规工程师完成爬电距离、电气间隙、耐压绝缘及 EMC 合规终审（IEC 60335-2-9 / GB 4706.29 / IPC-2221）。
