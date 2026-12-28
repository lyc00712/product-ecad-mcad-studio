# Installation Guide: `product-ecad-mcad-studio` (v1.6.0)

`product-ecad-mcad-studio` is a cross-agent standard skill conforming to the [Agent Skills Open Specification](https://agentskills.io/specification). It carries zero client-private manifests and runs all core ECAD/MCAD workflows with Python 3.9+ standard library scripts even when no MCP server is configured.

## 1. Install into Google Antigravity

- **Global user-level install** (recommended):
  Copy `product-ecad-mcad-studio/` to `~/.gemini/config/skills/product-ecad-mcad-studio/` (Windows: `C:\Users\<username>\.gemini\config\skills\product-ecad-mcad-studio\`).
- **Workspace-level install**:
  Copy `product-ecad-mcad-studio/` to `<your-workspace>/.agents/skills/product-ecad-mcad-studio/`.

## 2. Install into Other Agent Skills Compatible Agents

| Coding Agent / Runtime | User Global Skills Path | Project / Workspace Path |
|---|---|---|
| **Cross-runtime standard alias** (Codex, Gemini CLI, Copilot CLI) | `~/.agents/skills/product-ecad-mcad-studio/` | `<repo>/.agents/skills/product-ecad-mcad-studio/` |
| **Claude Code** | `~/.claude/skills/product-ecad-mcad-studio/` | `<repo>/.claude/skills/product-ecad-mcad-studio/` |
| **Cursor** | `~/.cursor/skills/product-ecad-mcad-studio/` | `<repo>/.cursor/skills/product-ecad-mcad-studio/` |

## 3. Core Requirements (Zero Mandatory Third-Party Python Packages)

All core scripts (`integration_audit.py`, `compare_specs.py`, `search_parts.py`, `sourcing_hub.py`, `model_sources/*.py`, `fetch_reference_images.py`, `fetch_pbr_material.py`, `normalize_part.py`, `kb_store.py`, `circuit_bridge.py`, `stackup_check.py`, `kicad_export.py`) run purely on **Python 3.9+ standard library**.

## 4. Optional Python Packages & CLI Tools

```bash
# Crisp PNG component laser markings, electrolytic wraps, glass & PCB silkscreen maps (strongly recommended)
pip install pillow

# External AGPL-3.0 LCSC 3D downloader (invoked via subprocess only; never vendored)
pip install easyeda2kicad

# Optional STEP -> STL tessellation inside Blender (for direct KiCad/TraceParts STEP import)
pip install cadquery

# Optional ECAD automation & validation packages
pip install circuit-agent-client ecadlib codetocad kicad-python jsonschema pyyaml
```

## 5. Optional API Tokens (Environment Variables)

All credentialed sources degrade gracefully when unset:

| Environment Variable | Source | Purpose |
|---|---|---|
| `ULTRALIB_TOKEN` | Ultra Librarian (`api.ultralibrarian.com`) | Keyword search + MPN datasheet & reference `image_url` |
| `TRACEPARTS_TENANT_UID` + `TRACEPARTS_API_KEY` | TraceParts API Gateway | STEP AP214 CAD request & download |
| `SKETCHFAB_API_TOKEN` | Sketchfab Data API v3 | Download/extract 300s expiring glTF zips (public search needs no token) |
| `KICAD9_3DMODEL_DIR` | Local KiCad 3D Models | Zero-download local `.step`/`.wrl` lookup |

## 6. Optional Desktop Software & MCP Servers

- **Blender 4.x / 5.2 LTS / 5.3+**: Add `blender` to `PATH` or invoke full executable path (`blender -b --python ...`).
- **KiCad 9+**: Add `kicad-cli` to `PATH` for headless STEP/BOM export.
- **PartReel MCP**: `https://mcp.partreel.com/mcp` (key-free).
- **MCP for Blender**: `uvx mcp-for-blender install-addon` -> enable `Interface: MCP for Blender` in Blender -> Sidebar (`N`) -> **Start MCP Server**.
