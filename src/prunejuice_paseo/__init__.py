"""prunejuice-paseo (ADR-021 step 7): the `paseo-plugin-missing` machine check.

Runs only when at least one team lists `paseo`. Best-effort: when the Paseo CLI is absent, fails, or prints
something unreadable, no finding. This plugin has no AGENTS.md section, so `assert_static` does not apply.
`validate --replay` stays in core; the Paseo host plugin lives in PlanterBox/paseo-plugin-prunejuice.
"""

from __future__ import annotations

import os
import shutil

from prunejuice.errors import warn
from prunejuice.plugins import hookimpl
from prunejuice.proc import run_json

PRUNEJUICE_API = 1


def paseo_bin() -> str | None:
    return os.environ.get("PRJ_PASEO") or shutil.which("paseo")


def _paseo_json(*args: str) -> object | None:
    exe = paseo_bin()
    if not exe:
        return None
    r = run_json([exe, *args], timeout=8)
    return r.value if r.ok else None


@hookimpl
def validate_machine():
    plugins = _paseo_json("plugin", "ls", "--json")
    if not isinstance(plugins, list):
        return []
    mine = next((p for p in plugins if isinstance(p, dict) and p.get("id") == "prunejuice"), None)
    if mine is not None and mine.get("enabled"):
        return []
    return [
        warn(
            "paseo",
            "paseo-plugin-missing",
            "the prunejuice plugin is absent or not enabled in Paseo",
            "clone PlanterBox/paseo-plugin-prunejuice, then "
            "paseo plugin install <checkout> --id prunejuice and enable it",
        )
    ]
