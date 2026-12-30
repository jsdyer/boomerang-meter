#!/usr/bin/env python3
"""Build a browser tool using Python's standard library; no network required."""
from datetime import date, timedelta
from html import escape
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def metadata(root=ROOT):
    tool = json.loads((root / "tool.json").read_text(encoding="utf-8"))
    required = {"id", "title", "description", "category", "tags", "icon", "url", "source", "hosting", "access", "data_info"}
    if not isinstance(tool, dict) or set(tool) != required:
        raise ValueError("tool.json has missing or unknown fields")
    for key in required - {"tags", "data_info"}:
        if not isinstance(tool[key], str) or not tool[key].strip():
            raise ValueError(f"tool.json: {key} must be a nonempty string")
    if not SLUG.fullmatch(tool["id"]) or tool["url"] != f'/{tool["id"]}/' or tool["hosting"] != "project":
        raise ValueError("Use a lowercase tool ID, matching /id/ URL and project hosting")
    if not isinstance(tool["tags"], list) or not all(isinstance(t, str) and t.strip() for t in tool["tags"]):
        raise ValueError("tags must be an array of nonempty strings")
    if tool["access"] != "browser":
        raise ValueError("This starter produces an immediately usable browser tool; use access: browser")
    info = tool["data_info"]
    if (not isinstance(info, dict) or info.get("mode") not in ("snapshot", "live", "local", "reference", "mixed")
            or not isinstance(info.get("detail"), str) or not info["detail"].strip()):
        raise ValueError("Describe the tool's inputs for its homepage card in data_info")
    guide = (root / "README.md").read_text(encoding="utf-8")
    begin, end = "<!-- coolcode:guide -->", "<!-- /coolcode:guide -->"
    if guide.count(begin) != 1 or guide.count(end) != 1 or not guide.partition(begin)[2].partition(end)[0].strip() or guide.index(begin) > guide.index(end):
        raise ValueError("Include a practical README note between the coolcode:guide markers")
    source = urlsplit(tool["source"])
    if source.scheme != "https" or not source.hostname or source.username is not None or any(c.isspace() for c in tool["source"]) or "\\" in tool["source"]:
        raise ValueError("source must be an HTTPS URL without credentials or whitespace")
    return tool


def new_york_sample(data):
    """Keep the reviewed 30 dates fixed even when another day is backfilled."""
    west = east = reached_west = reached_east = 0
    rows = []
    for offset in range(32):
        day = date(2026, 11, 19) + timedelta(days=offset)
        if day in (date(2026, 11, 29), date(2026, 12, 14)):
            continue
        edition = json.loads((data / f"{day}.json").read_text(encoding="utf-8"))
        pair = {(g["from"], g["to"]): g for g in edition["groups"]}
        outbound, inbound = pair[6888, 6775], pair[6775, 6888]
        matched = outbound["evidence"].get("DE-CIX New York", 0)
        west += matched
        east += inbound["us"]
        reached_west += outbound["reached"]
        reached_east += inbound["reached"]
        row = f'<tr><th scope="row">{day:%b %d}</th>'
        for group, n, destination in ((outbound, matched, "Vancouver"), (inbound, inbound["us"], "Toronto")):
            direction = f"{group['from']}-{group['to']}"
            label = f"{n} of {group['reached']}"
            row += (f'<td><a href="?date={day}&amp;direction={direction}#route-title" '
                    f'aria-label="{label} to {destination}, {day:%B %d, %Y}">{label}</a></td>')
        rows.append(row + "</tr>")
    return {
        "NY_WEST": f"{west} of {reached_west} ({west / reached_west:.1%})",
        "NY_EAST": f"{east} of {reached_east} ({east / reached_east:.1%})",
        "NY_SAMPLE": "\n".join(rows),
    }


def build(root=ROOT):
    tool = metadata(root)
    output = root / "dist"
    if output.is_symlink():
        raise ValueError("dist must not be a symlink")
    web = root / "web"
    if web.is_symlink() or any(p.is_symlink() for p in web.rglob("*")):
        raise ValueError("web/ must not contain symlinks")
    with tempfile.TemporaryDirectory(prefix="coolcode-tool-") as temporary:
        stage = Path(temporary) / "site"
        shutil.copytree(web, stage)
        index = stage / "index.html"
        page = index.read_text(encoding="utf-8")
        for token, key in {"TITLE": "title", "DESCRIPTION": "description", "TOOL_ID": "id", "SOURCE_URL": "source"}.items():
            placeholder = "{{" + token + "}}"
            if placeholder not in page:
                raise ValueError(f"Missing template placeholder: {placeholder}")
            page = page.replace(placeholder, escape(tool[key], quote=True))
        for token, value in new_york_sample(stage / "data").items():
            page = page.replace("{{" + token + "}}", value)
        if re.search(r"\{\{[A-Z_]+\}\}", page):
            raise ValueError("Unresolved template placeholder in web/index.html")
        index.write_text(page, encoding="utf-8")
        (stage / ".nojekyll").touch()
        if output.exists():
            shutil.rmtree(output)
        shutil.copytree(stage, output)
    print(f'Built dist/ for {tool["id"]}')


if __name__ == "__main__":
    try:
        build()
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Build failed: {exc}")
