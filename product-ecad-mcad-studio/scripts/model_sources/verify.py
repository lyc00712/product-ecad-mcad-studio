#!/usr/bin/env python3
"""Downloaded 3D asset authenticity & degenerate-cube verification gate.

Inspects file headers / magic bytes to reject HTML 404/login pages disguised as
STEP, GLB, ZIP, OBJ, STL, or WRL files. Also checks imported mesh stats for
suspicious_box_model (e.g., 8-vertex pure cube masquerading as a detailed part).
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

HTML_MARKERS = (b"<!doctype html", b"<html", b"<head", b"<title>404", b"<body")


def _looks_like_html(head: bytes) -> bool:
    low = head.lstrip().lower()
    return any(low.startswith(m) or m in low[:512] for m in HTML_MARKERS)


def verify_file(path: Path, expected_format: Optional[str] = None) -> Dict[str, Any]:
    """Verify binary/text header authenticity for a downloaded 3D model or archive."""
    if not path.exists() or not path.is_file():
        return {"valid": False, "path": str(path), "format": expected_format, "reason": "file_not_found"}

    size = path.stat().st_size
    if size < 16:
        return {"valid": False, "path": str(path), "size": size, "reason": "file_too_small"}

    fmt = (expected_format or path.suffix.lstrip(".")).strip().lower()
    head = path.read_bytes()[:4096]

    if fmt in ("step", "stp"):
        if _looks_like_html(head):
            return {"valid": False, "path": str(path), "format": "step", "reason": "html_disguised_as_step"}
        if b"ISO-10303-21" not in head:
            return {"valid": False, "path": str(path), "format": "step", "reason": "missing_ISO-10303-21_header"}
        return {"valid": True, "path": str(path), "format": "step", "size": size, "reason": "valid_step_header"}

    if fmt == "glb":
        if head[:4] != b"glTF":
            reason = "html_disguised_as_glb" if _looks_like_html(head) else "invalid_glb_magic"
            return {"valid": False, "path": str(path), "format": "glb", "reason": reason}
        return {"valid": True, "path": str(path), "format": "glb", "size": size, "reason": "valid_glb_magic"}

    if fmt == "zip":
        if not zipfile.is_zipfile(path):
            reason = "html_disguised_as_zip" if _looks_like_html(head) else "invalid_zip_archive"
            return {"valid": False, "path": str(path), "format": "zip", "reason": reason}
        return {"valid": True, "path": str(path), "format": "zip", "size": size, "reason": "valid_zip"}

    if fmt == "gltf":
        if _looks_like_html(head):
            return {"valid": False, "path": str(path), "format": "gltf", "reason": "html_disguised_as_gltf"}
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and "asset" in doc:
                return {"valid": True, "path": str(path), "format": "gltf", "size": size, "reason": "valid_gltf_json"}
        except Exception as exc:
            return {"valid": False, "path": str(path), "format": "gltf", "reason": f"invalid_gltf_json: {exc}"}
        return {"valid": False, "path": str(path), "format": "gltf", "reason": "missing_gltf_asset_field"}

    if fmt == "obj":
        if _looks_like_html(head):
            return {"valid": False, "path": str(path), "format": "obj", "reason": "html_disguised_as_obj"}
        if b"\nv " not in b"\n" + head and b"\nvn " not in b"\n" + head:
            return {"valid": False, "path": str(path), "format": "obj", "reason": "no_vertex_records_found"}
        return {"valid": True, "path": str(path), "format": "obj", "size": size, "reason": "valid_obj"}

    if fmt == "wrl":
        if _looks_like_html(head):
            return {"valid": False, "path": str(path), "format": "wrl", "reason": "html_disguised_as_wrl"}
        if b"#VRML" not in head[:128]:
            return {"valid": False, "path": str(path), "format": "wrl", "reason": "missing_VRML_header"}
        return {"valid": True, "path": str(path), "format": "wrl", "size": size, "reason": "valid_vrml"}

    if fmt == "stl":
        if _looks_like_html(head):
            return {"valid": False, "path": str(path), "format": "stl", "reason": "html_disguised_as_stl"}
        if head.lstrip().startswith(b"solid") and b"facet" in head:
            return {"valid": True, "path": str(path), "format": "stl", "size": size, "reason": "valid_ascii_stl"}
        if size >= 84:
            tri_count = struct.unpack("<I", head[80:84])[0]
            if 84 + tri_count * 50 == size and tri_count > 0:
                return {"valid": True, "path": str(path), "format": "stl", "size": size, "reason": "valid_binary_stl"}
        return {"valid": False, "path": str(path), "format": "stl", "reason": "invalid_stl_structure"}

    return {"valid": not _looks_like_html(head), "path": str(path), "format": fmt, "size": size, "reason": "generic_non_html_check"}


def check_mesh_not_bare_box(vertex_count: int, face_count: int, material_count: int = 1) -> Dict[str, Any]:
    """Flag imported models that claim to be detailed CAD yet collapse to an 8-vertex bare cube."""
    is_bare_cube = vertex_count <= 8 and face_count <= 12 and material_count <= 1
    return {
        "suspicious_box_model": is_bare_cube,
        "vertex_count": vertex_count,
        "face_count": face_count,
        "material_count": material_count,
        "action": "fallback_to_fine_parametric" if is_bare_cube else "accept_imported_model",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="verify.py",
        description="Verify downloaded 3D model headers (STEP/GLB/ZIP/OBJ/STL/WRL) and detect disguised HTML or bare-cube meshes.",
    )
    p.add_argument("file", type=Path, help="Path to downloaded asset file.")
    p.add_argument("--format", default=None, help="Expected format override (step, glb, gltf, zip, obj, stl, wrl).")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    res = verify_file(args.file, expected_format=args.format)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
