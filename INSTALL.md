# Installation Guide: `product-ecad-mcad-studio`

`product-ecad-mcad-studio` is a cross-agent standard skill conforming to the [Agent Skills Open Specification](https://agentskills.io/specification). It carries zero client-private manifests and runs all core ECAD/MCAD workflows with Python 3.9+ standard library scripts even when no MCP server is configured.

## 1. Install into Google Antigravity

Choose either **workspace scope** (current project only) or **global user scope** (all sessions):

- **Workspace-level install**:
  Copy the `product-ecad-mcad-studio/` folder to:
  ```text
  <your-workspace>/.agents/skills/product-ecad-mcad-studio/
  ```
- **Global user-level install**:
  Copy the `product-ecad-mcad-studio/` folder to:
  ```text
  ~/.gemini/config/skills/product-ecad-mcad-studio/
  ```
  (On Windows: `C:\Users\<username>\.gemini\config\skills\product-ecad-mcad-studio\`)

Restart or start a new Antigravity conversation so the skill index picks up `product-ecad-mcad-studio`.

## 2. Install into Other Agent Skills Compatible Agents

Copy the exact same `product-ecad-mcad-studio/` folder unchanged to your agent's skills directory:

| Coding Agent / Runtime | User Global Skills Path | Project / Workspace Path |
|---|---|---|
| **Cross-runtime standard alias** (Codex, Gemini CLI, Copilot CLI, etc.) | `~/.agents/skills/product-ecad-mcad-studio/` | `<repo>/.agents/skills/product-ecad-mcad-studio/` |
| **Claude Code** | `~/.claude/skills/product-ecad-mcad-studio/` | `<repo>/.claude/skills/product-ecad-mcad-studio/` |
| **Cursor** | `~/.cursor/skills/product-ecad-mcad-studio/` | `<repo>/.cursor/skills/product-ecad-mcad-studio/` |

Verify the installed layout keeps `SKILL.md` directly inside `product-ecad-mcad-studio/SKILL.md`.

## 3. Core Requirements (Zero Mandatory Third-Party Python Packages)

- **Python 3.9+**: All bundled scripts under `scripts/` (`search_parts.py`, `circuit_bridge.py`, `normalize_part.py`, `kb_store.py`, `stackup_check.py`, `kicad_export.py`) run purely on Python's standard library.
- Quick sanity check after installation:
  ```bash
  python <path-to-skill>/scripts/search_parts.py --help
  python <path-to-skill>/scripts/stackup_check.py --help
  ```

## 4. Optional Enhancements (Recommended for Full ECAD/MCAD Power)

Every integration below is **optional**; the skill degrades cleanly when absent.

### Optional Python Packages
```bash
# Deterministic CircuitBlocks netlist synthesis (alpha)
pip install circuit-agent-client

# BOM triage, IPC-7351B footprints, STEP augmentation & lifecycle checks (MIT)
pip install ecadlib

# Multi-CAD Python dispatch (Blender / Fusion 360 / Onshape)
pip install codetocad

# Official KiCad 9+ IPC API (preferred over deprecated SWIG pcbnew)
pip install kicad-python

# Optional JSON Schema Draft 2020-12 strict validator (pure-Python fallback built in)
pip install jsonschema
```

### Optional Desktop Software & CLIs
- **Blender 4.x / 5.2 LTS / 5.3+**: Add `blender` to `PATH` (or invoke full path like `"D:\blender\5.3\blender.exe" -b --python <skill>/scripts/3d_scripts/build_induction_cooker.py -- --output ./out --render --export-glb`).
- **KiCad 9+**: Add `kicad-cli` to `PATH` for headless STEP (`kicad-cli pcb export step`) and BOM (`kicad-cli sch export bom`) exports.

### Optional MCP Servers (Use When Available in Host Client)
- **PartReel MCP** (remote HTTP MCP, no API key required):
  - URL: `https://mcp.partreel.com/mcp`
- **MCP for Blender** (live Blender viewport bridge):
  - Install / update addon: `uvx mcp-for-blender install-addon`
  - In Blender: `Edit -> Preferences -> Add-ons` -> enable `Interface: MCP for Blender` -> open 3D Viewport sidebar (`N`) -> `MCP for Blender` -> click **Connect / Start MCP Server**.
