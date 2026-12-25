<div align="center">

# Product ECAD-MCAD Studio

**跨 Agent 通用的工业产品设计（ID）× 电子硬件选型与网表校验（ECAD）× 参数化 3D 建模（MCAD/DCC）开放标准技能包**

[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2563EB?style=flat-square)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20%E6%A0%87%E5%87%86%E5%BA%93-3776AB?style=flat-square)](https://www.python.org/)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.3%20%E5%B7%B2%E5%AE%9E%E6%B5%8B-F5792A?style=flat-square)](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py)
[![Validate Skill](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml/badge.svg)](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml)

[English](README.md) | **简体中文** · [安装说明](INSTALL.md) · [实测验证报告](VALIDATION_REPORT.md) · [下载发行版 (`v1.0.0`)](https://github.com/lyc00712/product-ecad-mcad-studio/releases)

</div>

---

## 实测案例展示：标准尺寸 2100W 单灶电磁炉（`280 × 350 × 62 mm`）

由技能包自带的 Blender 参数化建模脚本 `build_induction_cooker.py` 生成，并通过 `stackup_check.py` 纯 Python 物理校验（**28 个核心器件 + 2 块 PCB，0 干涉碰撞、0 悬空嵌入、热敏间距与强弱电间隙全部通过**）：

| 外观 CMF 渲染图 | 内部半剖结构图 |
| :---: | :---: |
| ![外观图](docs/images/induction_cooker_exterior.png) | ![半剖图](docs/images/induction_cooker_half_section.png) |
| **去盖内部工程总览** | **Z 轴层叠装配爆炸图** |
| ![去盖内部图](docs/images/induction_cooker_internal_open.png) | ![爆炸图](docs/images/induction_cooker_exploded.png) |

---

## 核心特性

- **严格遵循 [Agent Skills 开放标准](https://agentskills.io/specification)**：`product-ecad-mcad-studio/` 包内完全纯净（无 `plugin.json`、无私有目录、无 `README.md` 冗余），可直接安装至 **Google Antigravity**、**Claude Code**、**Codex**、**Gemini CLI**、**Cursor** 等任意兼容 Agent。
- **去宿主依赖（有 MCP 更好用，无 MCP 也能独立跑）**：全部 6 个核心 Python 脚本仅依赖 Python 3.9+ 标准库，直连 PartReel 公开 REST API 并支持本地磁盘缓存；当宿主提供 PartReel MCP 或 Blender MCP 时优先协同调用。
- **反幻觉溯源与物理纠偏门禁**：
  - 统一归一化为 `part.schema.json`，强制隔离 `part_domain`（`electronic` / `electromechanical` / `mechanical`），消除 **OpenPartsLibrary（FreeCAD 机械库）**、**openparts.nexiondev.com（OpenSCAD）** 与 **Seeed OPL（PCBA 电子库）** 的同名混淆。
  - 缺少可靠来源（至少 2 个独立来源或原厂 Datasheet + 页码）时自动降级为 `unverified` 并拦截编造；缺失官方 3D 模型自动标记 `proxy_3d: true`。
  - 内置电磁炉品类知识卡，自动纠正“钕铁硼永磁体代替软磁 Mn-Zn 铁氧体磁条”、“普通塑料代替耐高温 PBT/电木支架”等常见物理错误，并补全 9 大必选子系统。
- **确定性电路与 6 维物理叠层校验**：
  - `circuit_bridge.py`：优先调用 `CircuitAgent` 预验证积木，未安装时安全降级为“原厂参考电路人工确认”分支，绝不让 LLM 凭空编造引脚连接，严格区分 `unmatched` 与 `not_requested`。
  - `stackup_check.py`：纯 Python 检查包围盒干涉、KiCad Y 轴翻转（`y_3d = -y_kicad`）与正反面贴合、散热片贴合、电解电容热敏隔离（≥ 15 mm）、强弱电爬电/禁布区（IPC-2221 ≥ 6 mm）及线圈隔磁高度（≥ 16 mm）。
- **7 款主流 3D 软件双轨适配**：支持 **Blender**（自动纠正 `blander`）、**Rhino**、**Maya**、**3ds Max**、**SOLIDWORKS**、**Fusion 360**、**CATIA**；外观渲染与精密装配分离，精确实体传 **STEP**、外观网格传 **GLB/FBX**。

---

## 快速安装

前往 [Releases 页面](https://github.com/lyc00712/product-ecad-mcad-studio/releases) 下载 `product-ecad-mcad-studio.skill` 或 `product-ecad-mcad-studio.zip`，或克隆仓库后将 `product-ecad-mcad-studio/` 文件夹拷贝至对应目录：

| 宿主客户端 | 全局安装路径 | 工作区/项目路径 |
|---|---|---|
| **Google Antigravity** | `~/.gemini/config/skills/product-ecad-mcad-studio/` | `<工作区>/.agents/skills/product-ecad-mcad-studio/` |
| **通用标准路径**（Codex / Gemini CLI / Copilot CLI） | `~/.agents/skills/product-ecad-mcad-studio/` | `<仓库>/.agents/skills/product-ecad-mcad-studio/` |
| **Claude Code** | `~/.claude/skills/product-ecad-mcad-studio/` | `<仓库>/.claude/skills/product-ecad-mcad-studio/` |
| **Cursor** | `~/.cursor/skills/product-ecad-mcad-studio/` | `<仓库>/.cursor/skills/product-ecad-mcad-studio/` |

可选依赖（`circuit-agent-client`、`ecadlib`、`codetocad`、`kicad-python`、PartReel MCP、Blender MCP）配置见 [INSTALL.md](INSTALL.md)。

---

## 命令行快速体验

```bash
# 1. 真实联网检索 PartReel 器件库（21,668+ 器件，自动本地缓存）
python product-ecad-mcad-studio/scripts/search_parts.py search usb_c_16p --limit 5
python product-ecad-mcad-studio/scripts/search_parts.py get usb_c_16p

# 2. 导出标准电磁炉毫米级装配清单并执行 6 维物理叠层校验
python product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py --export-layout-json layout.json
python product-ecad-mcad-studio/scripts/stackup_check.py layout.json

# 3. 无头调用 Blender 一键生成 190 零件标准电磁炉（.blend + .glb + 四视角渲染）
blender -b --python product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py -- \
  --output ./out --render --export-glb --samples 32

# 4. 运行开放标准规范校验与全套自动化测试
python dev_tests/validate_skill.py
python dev_tests/test_scripts.py
```

---

## 开源协议与声明

- 本项目代码、Schema、参考文档与脚本采用 **[MIT 开源协议](LICENSE)**。
- 通过 [PartReel](https://partreel.com) 获取的元器件素材遵循 **CC-BY-4.0** 协议，使用时请保留 `"PartReel"` 署名。
- **高压安规声明**：涉及 220V 交流市电及 1000V+ 谐振高压的产品设计（如电磁炉）在概念/工程级交付仅供结构与原理验证，进入 C 级投板制造前必须由持证电子安规工程师完成爬电距离、电气间隙、耐压绝缘与 EMC 终审（IEC 60335 / GB 4706）。
