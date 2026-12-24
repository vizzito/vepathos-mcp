#!/usr/bin/env python3
"""Check chatgpt-plugin/ against OpenAI's submission limits and build its ZIP in dist/."""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "chatgpt-plugin"


def problems(plugin: dict, mcp: dict) -> list[str]:
    openai = plugin["extensions"]["com.openai"]
    ui, cases = openai["interface"], openai["review"]["test_cases"]
    found = []
    limits = {
        "displayName": 30,
        "shortDescription": 30,
        "longDescription": 4000,
        "developerName": 80,
        "websiteURL": 1024,
        "supportURL": 1024,
        "privacyPolicyURL": 1024,
        "termsOfServiceURL": 1024,
    }
    for field, limit in limits.items():
        value = ui.get(field, "")
        if not value.strip() or len(value) > limit:
            found.append(f"{field}: {len(value)} characters, limit {limit}")
        if field.endswith("URL") and not value.startswith("https://"):
            found.append(f"{field}: must be https")
    if not re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]):
        found.append("version: must look like 1.0.0")
    if len(plugin["description"]) > 1024:
        found.append("description: over 1024 characters")
    prompts = ui["defaultPrompt"]
    if len(prompts) > 3 or len(set(prompts)) != len(prompts) or any(len(p) > 128 for p in prompts):
        found.append("defaultPrompt: at most 3, unique, 128 characters each")
    if len(cases["positive"]) != 5 or len(cases["negative"]) != 3:
        found.append("test_cases: exactly 5 positive and 3 negative")
    for case in cases["positive"]:
        if not all(case.get(k) for k in ("description", "prompt", "tools_triggered", "expected_behavior")):
            found.append(f"incomplete case: {case.get('description')}")
    for locale, text in openai["publication"].get("translations", {}).items():
        if len(text["subtitle"]) > 30 or len(text["description"]) > 4000:
            found.append(f"translation {locale}: too long")
    if len(mcp["mcpServers"]) != 1:
        found.append("mcp.json: exactly one server")
    for field in ("logo", "composerIcon"):
        if not (SOURCE / ui[field]).is_file():
            found.append(f"{field}: file not found")
    return found


def main() -> int:
    plugin = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
    mcp = json.loads((SOURCE / "mcp.json").read_text(encoding="utf-8"))
    if found := problems(plugin, mcp):
        print("\n".join(found), file=sys.stderr)
        return 1
    target = ROOT / "dist" / f"vepathos-chatgpt-{plugin['version']}.zip"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SOURCE.rglob("*")):
            if path.is_file() and not path.name.startswith("."):
                archive.write(path, path.relative_to(SOURCE).as_posix())
    print(target.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
