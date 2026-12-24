#!/usr/bin/env python3
"""Compare README.md and docs/*.md with the source. Standard library only."""
import ast
import json
import math
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "ovos_vad_plugin_silero"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
# Keys that other packages read from the same config block.
MANAGER_KEYS = {"padding_duration_ms", "frame_duration_ms", "thresh", "fallback_module"}
LISTENER_KEYS = {"enabled"}
BASE_METHODS = {"SileroVAD": {"extract_speech"}}
# Each printed value on a page is the value that this test asserts.
OUTPUTS = {
    "True": ("test/test_e2e_listener.py", "test_silent_chunk_is_silence"),
    "False": ("test/test_verifier.py", "test_silence_is_rejected"),
}

errors = []


def fail(page, message):
    errors.append(f"{page.relative_to(ROOT)}: {message}")


tree = ast.parse((ROOT / PACKAGE / "__init__.py").read_text())
classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
methods = {name: {f.name for f in node.body if isinstance(f, ast.FunctionDef)}
           for name, node in classes.items()}


def config_keys(node):
    """Map each self.config.get key of a class to its default (None: bundled model)."""
    keys = {}
    for call in ast.walk(node):
        if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.config.get":
            keys[call.args[0].value] = call.args[1].value if len(call.args) > 1 else None
    return keys


keys = {name: config_keys(classes[name]) for name in ("SileroVAD", "SileroVADVerifier")}
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
entry_points = {name: (group, target.split(":")[1])
                for group, table in project["entry-points"].items()
                for name, target in table.items()}
vad_names = {n for n, (g, _) in entry_points.items() if g == "opm.VAD"}
verifier_names = {n for n, (g, _) in entry_points.items() if g == "opm.wake_word.verifier"}

frame = next(n.value.value for n in classes["SileroVADVerifier"].body
             if isinstance(n, ast.Assign) and n.targets[0].id == "FRAME_SAMPLES")
window = int(keys["SileroVADVerifier"]["window_seconds"] * 16000) // frame
needed = math.ceil(keys["SileroVADVerifier"]["min_speech_ratio"] * window)


def rows(text):
    """Cells of the table that starts at the beginning of text, header excluded."""
    lines = []
    for line in text.lstrip("\n").splitlines():
        if not line.startswith("|"):
            break
        lines.append([c.strip() for c in line.strip("|").split("|")])
    return lines[2:]


compared = {"key tables": 0, "short key tables": 0, "entry point tables": 0, "config blocks": 0,
            "python blocks": 0, "outputs": 0, "derived sentences": 0}

for page in PAGES:
    text = page.read_text()

    for match in re.finditer(r"<!-- keys: (\w+) -->\n", text):
        cls = match[1]
        table = {r[0].strip("`"): r[1] for r in rows(text[match.end():])}
        if set(table) != set(keys[cls]):
            fail(page, f"{cls} keys {sorted(table)} != code {sorted(keys[cls])}")
        for key, default in keys[cls].items():
            want = "the bundled `silero_vad.onnx`" if default is None else f"`{default}`"
            if key in table and table[key] != want:
                fail(page, f"{cls}.{key} default {table[key]} != {want}")
        compared["key tables"] += 1

    # A short key table names its class and the keys that it shows.
    for match in re.finditer(r"<!-- keys: (\w+) ([\w ]+) -->\n", text):
        table = {r[0].strip("`"): r[1] for r in rows(text[match.end():])}
        want = {key: f"`{keys[match[1]][key]}`" for key in match[2].split()}
        if table != want:
            fail(page, f"{match[1]} short table {table} != code {want}")
        compared["short key tables"] += 1

    for match in re.finditer(r"<!-- entry-points -->\n", text):
        names = {r[0].strip("`") for r in rows(text[match.end():])}
        if names != set(entry_points):
            fail(page, f"entry points {sorted(names)} != pyproject {sorted(entry_points)}")
        compared["entry point tables"] += 1

    for block in re.findall(r"^ *```json\n(.*?)^ *```", text, re.M | re.S):
        listener = json.loads(block)["listener"]
        compared["config blocks"] += 1
        if "VAD" in listener:
            module = listener["VAD"]["module"]
            if module not in vad_names:
                fail(page, f"VAD module {module} is not an entry point")
            unknown = set(listener["VAD"].get(module, {})) - set(keys["SileroVAD"]) - MANAGER_KEYS
            if unknown:
                fail(page, f"unknown VAD keys {sorted(unknown)}")
        for name, block_keys in listener.get("ww_verifiers", {}).items():
            if name not in verifier_names:
                fail(page, f"verifier {name} is not an entry point")
            unknown = set(block_keys) - set(keys["SileroVADVerifier"]) - LISTENER_KEYS
            if unknown:
                fail(page, f"unknown verifier keys {sorted(unknown)}")

    for block in re.findall(r"^```python\n(.*?)^```", text, re.M | re.S):
        compared["python blocks"] += 1
        instances = {}
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == PACKAGE:
                for alias in node.names:
                    if alias.name not in classes:
                        fail(page, f"import {alias.name} is not in the package")
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                called = ast.unparse(node.value.func)
                if called in classes:
                    instances[node.targets[0].id] = called
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                owner = instances.get(ast.unparse(node.func.value))
                if owner and node.func.attr not in methods[owner] | BASE_METHODS.get(owner, set()):
                    fail(page, f"{owner} has no method {node.func.attr}")

    for output in re.findall(r"^```text\n(.*?)^```", text, re.M | re.S):
        compared["outputs"] += 1
        value = output.strip()
        if value not in OUTPUTS:
            fail(page, f"output {value!r} has no test that asserts it")
            continue
        before = text[:text.index(f"```text\n{output}")]
        code = re.findall(r"^```python\n(.*?)^```", before, re.M | re.S)[-1]
        method = "is_silence" if value == "True" else "verify"
        silent = re.search(r"bytes\((\d+)\)", code)
        if f".{method}(" not in code or not silent:
            fail(page, f"output {value} does not follow a {method} call on silence")
        test_file, test_name = OUTPUTS[value]
        if f"def {test_name}(" not in (ROOT / test_file).read_text():
            fail(page, f"{test_file} has no {test_name}")

    for match in re.finditer(r"<!-- derived: window -->\n(.*)\n", text):
        compared["derived sentences"] += 1
        numbers = [int(n) for n in re.findall(r"\d+", match[1])]
        if numbers != [window, needed]:
            fail(page, f"window sentence {numbers} != code {[window, needed]}")

print("compared:", ", ".join(f"{count} {what}" for what, count in compared.items()))
print("not compared: keys of ovos-plugin-manager, ovos-dinkum-listener and ovos-config; "
      "Python blocks are parsed, not run")
for what, count in compared.items():
    if not count:
        errors.append(f"no {what} found")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
