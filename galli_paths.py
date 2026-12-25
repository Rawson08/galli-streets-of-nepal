"""Portable paths for every Galli script (Tools/, pipeline/, scripts/).

The original development machine kept everything under one fixed folder. In this repo,
all paths are resolved from the repository root instead, so the project works
from any folder on any machine.

    GALLI_ROOT       repo root (auto-detected: the folder holding this file)
    GALLI_WORKSPACE  scratch / research outputs that are NOT in git
                     (default: <repo>/../galli_workspace)
    GALLI_PYTHON     python used by the pipeline (default: the running python)
    GALLI_BLENDER    blender executable (default: "blender" on PATH)
    GALLI_UE_CMD     UnrealEditor-Cmd.exe (default: "UnrealEditor-Cmd" on PATH)

Usage inside a script:
    from galli_paths import gp
    gp("Data/road_profile.json")          # -> <repo>/Data/road_profile.json
    gp("@ws/dot_work/survey/out")          # -> <workspace>/dot_work/survey/out
"""
import os
import sys

ROOT = os.path.abspath(os.environ.get("GALLI_ROOT") or os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.abspath(os.environ.get("GALLI_WORKSPACE") or os.path.join(ROOT, os.pardir, "galli_workspace"))
TRASH = os.path.join(ROOT, ".trash")          # scripts MOVE old outputs here instead of deleting (git-ignored)
SECRETS = os.path.join(ROOT, "secrets")       # git-ignored; see secrets/*.example
DATA = os.path.join(ROOT, "Data")
TOOLS = os.path.join(ROOT, "Tools")
MAP_DATA = os.path.join(ROOT, "map_data")
PIPELINE = os.path.join(ROOT, "pipeline")
SURVEY_WS = "@ws/dot_work/survey/out/"
UPROJECT = os.path.join(ROOT, "GalliPoC.uproject")
PYTHON = os.environ.get("GALLI_PYTHON") or sys.executable
BLENDER = os.environ.get("GALLI_BLENDER") or "blender"
UE_CMD = os.environ.get("GALLI_UE_CMD") or "UnrealEditor-Cmd"


def gp(rel: str = "") -> str:
    """Resolve a repo-relative path. A leading '@ws/' resolves inside GALLI_WORKSPACE."""
    rel = rel.replace("\\", "/")
    if rel.startswith("@ws"):
        if rel.startswith(SURVEY_WS):  # survey evidence: your workspace first, else the copy bundled in Data/survey_batches
            mine = os.path.normpath(os.path.join(WORKSPACE, rel[3:].lstrip("/")))
            bundled = os.path.normpath(os.path.join(ROOT, "Data", "survey_batches", rel[len(SURVEY_WS):]))
            return mine if os.path.exists(mine) or not os.path.exists(bundled) else bundled
        return os.path.normpath(os.path.join(WORKSPACE, rel[3:].lstrip("/")))
    return os.path.normpath(os.path.join(ROOT, rel)) if rel else ROOT


def secret(name: str) -> str:
    """Path of a secret file in secrets/. Raises a helpful error if it is missing."""
    p = os.path.join(SECRETS, name)
    if not os.path.exists(p):
        raise FileNotFoundError(
            f"Missing secret file {p}. Copy secrets/{name}.example (or the matching .example) "
            f"to secrets/{name} and fill it in; see secrets/README.md.")
    return p
