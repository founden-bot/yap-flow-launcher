#!/usr/bin/env python3
"""Tests Yap Dictation for Flow Launcher using Flow Launcher's exact `python -S` harness."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
manifest = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))

# 1. Manifest schema & UUID v4 checks matching Flow.Launcher.PluginsManifest validator.py
assert uuid.UUID(manifest["ID"], version=4), "ID must be valid UUID v4"
assert manifest["Language"] == "python"
assert manifest["ExecuteFileName"] == "main.py"
assert manifest["ActionKeyword"] == "yap"

zip_path = HERE / f"Yap.Dictation-{manifest['Version']}.zip"
assert zip_path.is_file(), f"Missing built zip: {zip_path}"

with tempfile.TemporaryDirectory() as tmp:
    extract_dir = Path(tmp) / "Yap Dictation"
    extract_dir.mkdir()
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    assert (extract_dir / "plugin.json").is_file()
    assert (extract_dir / "main.py").is_file()
    assert (extract_dir / "Images" / "app.png").is_file()

    def run_flow_rpc(payload: dict, extra_env: dict | None = None) -> dict:
        sys_path_setup = (
            f"import sys; "
            f"sys.path.append({str(extract_dir)!r}); "
            f"sys.path.append({str(extract_dir / 'plugin')!r}); "
            f"import runpy; "
            f"runpy.run_path({str(extract_dir / 'main.py')!r}, None, '__main__')"
        )
        env = os.environ.copy()
        env["APPDATA"] = str(Path(tmp) / "empty_appdata")
        env["LOCALAPPDATA"] = str(Path(tmp) / "empty_localappdata")
        if extra_env:
            env.update(extra_env)
        proc = subprocess.run(
            [sys.executable, "-S", "-c", sys_path_setup, json.dumps(payload)],
            cwd=str(extract_dir),
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        assert proc.returncode == 0, f"Non-zero exit {proc.returncode}: stderr={proc.stderr}"
        parsed = json.loads(proc.stdout)
        assert isinstance(parsed.get("result"), list), f"Invalid JSON-RPC output: {proc.stdout}"
        return parsed

    # 2. Not-installed empty query (exact CI invocation from Flow.Launcher.PluginsManifest test-python.py)
    empty_res = run_flow_rpc({"method": "query", "parameters": [""], "Settings": json.dumps({"history_path": ""})})
    titles = [r["Title"] for r in empty_res["result"]]
    assert any("Get Yap for Windows" in t for t in titles), f"Expected Get Yap CTA when not installed: {titles}"
    assert any("winget install -e --id OMegaEnterprise.Yap" in t for t in titles), f"Expected Winget CTA: {titles}"

    # 3. Create real SQLite DB matching desktop/history-store.cjs schema in APPDATA
    appdata = Path(tmp) / "appdata"
    db_dir = appdata / "Yap" / "dictation-history"
    db_dir.mkdir(parents=True)
    db_file = db_dir / "history.sqlite"
    conn = sqlite3.connect(db_file)
    conn.execute(
        "CREATE TABLE dictations ("
        "id TEXT PRIMARY KEY, text TEXT NOT NULL, created_at INTEGER NOT NULL, "
        "status TEXT NOT NULL, word_count INTEGER NOT NULL DEFAULT 0)"
    )
    conn.execute(
        "INSERT INTO dictations (id, text, created_at, status, word_count) VALUES (?, ?, ?, ?, ?)",
        ("d1", "Shipped the Q4 architecture review notes for Windows.", 1798210000000, "inserted", 8),
    )
    conn.execute(
        "INSERT INTO dictations (id, text, created_at, status, word_count) VALUES (?, ?, ?, ?, ?)",
        ("d2", "Remember to send the invoice to Acme Corp on Monday.", 1798215000000, "kept", 10),
    )
    conn.commit()
    conn.close()

    # 4. Empty query with history shows newest dictation first + copy action
    hist_res = run_flow_rpc(
        {"method": "query", "parameters": [""], "Settings": json.dumps({"history_path": ""})},
        extra_env={"APPDATA": str(appdata)},
    )
    assert hist_res["result"][0]["Title"].startswith("Remember to send the invoice")
    assert "Kept" in hist_res["result"][0]["SubTitle"]
    assert hist_res["result"][0]["JsonRPCAction"]["method"] == "Flow.Launcher.CopyToClipboard"
    assert hist_res["result"][0]["JsonRPCAction"]["parameters"][0] == "Remember to send the invoice to Acme Corp on Monday."

    # 5. Keyword search query
    search_res = run_flow_rpc(
        {"method": "query", "parameters": ["architecture windows"], "Settings": json.dumps({"history_path": ""})},
        extra_env={"APPDATA": str(appdata)},
    )
    assert search_res["result"][0]["Title"].startswith("Shipped the Q4 architecture")

    # 6. Context menu check
    ctx_res = run_flow_rpc({"method": "context_menu", "parameters": [["Hello\nworld"]]})
    assert any(r["Title"] == "Copy full dictation" for r in ctx_res["result"])
    assert any(r["Title"] == "Copy as single line" for r in ctx_res["result"])

print("All Yap Dictation Flow Launcher tests passed (including python -S CI harness).")
