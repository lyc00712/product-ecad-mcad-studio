---
worldId: integration-density-and-guardrails
title: High-Density Electronics Integration, Power DAG & 3D Co-Integration
---
## When to Use
Planning PCB/cavity density, power trees, multi-board 3D assemblies, or SoC/SiP/board trade-offs.
## Guardrails
- **3 Dimensions**: Balance Functional, Physical & Interconnect integration; fewer BOM lines != higher integration.
- **4 Decoupling Stop-Lines**: Split on frequent spec churn, mandatory 2nd-source, safety isolation (ISO 26262 / HV creepage), or saturated thermal paths.
- **4-Domain Gate**: Freeze interfaces (`N1/N2/N3/N7/N5`) -> Power DAG (`PW7/8/9/13/14/16`) -> Stackup & return-path first -> Thermal/DFT (`IEEE 1149.1`), Derating (`D4/D12`), FMEA (`S>=8` -> `F13/F14`), WCCA (`W8/W9/W14/W17`). Tri-state: missing != pass, never fill `0`.
## 3D Co-Integration
Use double-sided SMT (bottom under-BGA MLCCs), sandwich/B2B stacked PCBs, rigid-flex/FPC folds, slotted multi-boards, L/U-shaped PCB+battery nesting, and EMI-shield thermal bridges.
## Exit Rule
Run `integration_audit.py` & `stackup_check.py`; decouple whenever any margin fails.