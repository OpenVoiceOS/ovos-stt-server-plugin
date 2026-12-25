#!/usr/bin/env python3
"""Compare the tables and examples of the docs with the source. Reads text only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = "ovos_stt_plugin_server"
PAGES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]
STT_CLASS = "OVOSHTTPServerSTT"
LANG_CLASS = "OVOSServerLangClassifier"

errors = []


def check(what, ok, detail=""):
    if not ok:
        errors.append(f"{what}: {detail}")


def text_of(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tables(page):
    """Each table of a page as a list of rows, header first."""
    found, rows = [], []
    for line in text_of(page).splitlines() + [""]:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(set(c) <= {"-", ":"} for c in cells):
                rows.append(cells)
        elif rows:
            found.append(rows)
            rows = []
    return found


def table(page, *header):
    for rows in tables(page):
        if rows[0][:len(header)] == list(header):
            return rows[1:]
    errors.append(f"{page}: no table with the header {header}")
    return []


source = text_of(f"{MODULE}/__init__.py")
tree = ast.parse(source)
classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}


def config_keys(cls):
    """Key -> constant default (or None) of each self.config.get() call."""
    keys = {}
    for node in ast.walk(classes[cls]):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get"
                and ast.unparse(node.func.value) == "self.config"):
            default = node.args[1] if len(node.args) > 1 else None
            keys[node.args[0].value] = default.value if isinstance(default, ast.Constant) else None
    return keys


def public_servers(cls):
    for node in classes[cls].body:
        if isinstance(node, ast.FunctionDef) and node.name == "public_servers":
            return [c.value for c in ast.walk(node) if isinstance(c, ast.Constant)]
    return []


stt_keys = config_keys(STT_CLASS)
# the base class STT of ovos-plugin-manager reads `lang`; this module uses self.lang
check("lang key", "self.lang" in source, "the module does not use self.lang")
stt_keys["lang"] = None
lang_keys = config_keys(LANG_CLASS)


def check_key_table(page, keys, cls):
    documented = {r[0].strip("`"): r[1] for r in table(page, "Key", "Default", "Effect")}
    check(f"{page} keys", set(documented) == set(keys), f"docs {sorted(documented)} code {sorted(keys)}")
    for key, default in keys.items():
        cell = documented.get(key, "")
        if default is not None:
            expected = f"`{json.dumps(default)}`"
        elif key == "user_agent":
            check(f"{cls} user_agent", "default_user_agent()" in ast.unparse(classes[cls]))
            expected = "the `requests` user agent"
        elif key == "lang":
            expected = "the global `lang`"
        else:
            expected = "none"
        check(f"{page} default of {key}", cell == expected, f"docs {cell!r} code {expected!r}")
    print(f"{page}: {len(documented)} keys compared with {cls}")


check_key_table("README.md", stt_keys, STT_CLASS)
check_key_table("docs/configuration.md", stt_keys, STT_CLASS)
check_key_table("docs/language-detection.md", lang_keys, LANG_CLASS)


def listed_urls(page):
    return re.findall(r"^- `(https://[^`]+)`$", text_of(page), re.M)


for page, cls in (("docs/configuration.md", STT_CLASS), ("docs/language-detection.md", LANG_CLASS)):
    urls = listed_urls(page)
    check(f"{page} public servers", urls == public_servers(cls), f"docs {urls} code {public_servers(cls)}")
    print(f"{page}: {len(urls)} public servers compared with {cls}")

project = tomllib.loads(text_of("pyproject.toml"))["project"]
declared = {(group, name, value.split(":")[1])
            for group, eps in project["entry-points"].items() for name, value in eps.items()}
documented = {tuple(c.strip("`") for c in r) for r in table("docs/python.md", "Group", "Name", "Object")}
check("docs/python.md entry points", documented == declared, f"docs {documented} code {declared}")
print(f"docs/python.md: {len(documented)} entry points compared with pyproject.toml")

plugin_keys = {
    "ovos-stt-plugin-server": set(stt_keys),
    "ovos-audio-lang-server-plugin": set(lang_keys),
}
for name in plugin_keys:
    check(f"entry point {name}", any(n == name for _, n, _ in declared), "not in pyproject.toml")


def check_block(page, node):
    for key, value in node.items():
        if not isinstance(value, dict):
            continue
        if key in plugin_keys:
            extra = set(value) - plugin_keys[key]
            check(f"{page} JSON keys of {key}", not extra, f"unknown {sorted(extra)}")
        check_block(page, value)


json_blocks = python_blocks = 0
for path in PAGES:
    page = str(path.relative_to(ROOT))
    body = path.read_text(encoding="utf-8")
    for block in re.findall(r"^```json\n(.*?)^```", body, re.S | re.M):
        json_blocks += 1
        try:
            check_block(page, json.loads(block))
        except json.JSONDecodeError as e:
            errors.append(f"{page}: invalid JSON block: {e}")
    for block in re.findall(r"^```python\n(.*?)^```", body, re.S | re.M):
        python_blocks += 1
        try:
            example = ast.parse(block)
        except SyntaxError as e:
            errors.append(f"{page}: invalid Python block: {e}")
            continue
        for node in ast.walk(example):
            if isinstance(node, ast.ImportFrom) and node.module == MODULE:
                for alias in node.names:
                    check(f"{page} import", alias.name in classes, f"{alias.name} is not in {MODULE}")
print(f"{json_blocks} JSON blocks and {python_blocks} Python blocks checked")

for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
