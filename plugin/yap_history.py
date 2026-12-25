# -*- coding: utf-8 -*-
"""Local read-only access to Yap for Windows dictation history and app discovery."""

from __future__ import annotations

import datetime
import glob
import os
import sqlite3
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

WINDOWS_URL = "https://yapapp.cc/windows?utm_source=flow-launcher&utm_medium=plugin&utm_campaign=flow-launcher"
AUDIO_TOOL_URL = "https://yapapp.cc/audio-to-text?utm_source=flow-launcher&utm_medium=plugin&utm_campaign=flow-launcher"
PRICING_URL = "https://yapapp.cc/pricing?utm_source=flow-launcher&utm_medium=plugin&utm_campaign=flow-launcher"
WINGET_COMMAND = "winget install -e --id OMegaEnterprise.Yap"


def discover_history_files(custom_path: str = "") -> List[str]:
    """Return existing local Yap history.sqlite files across Windows direct and Microsoft Store editions."""
    candidates: List[str] = []

    custom = (custom_path or "").strip()
    if custom:
        expanded = os.path.expandvars(os.path.expanduser(custom))
        if os.path.isfile(expanded):
            candidates.append(expanded)

    appdata = os.environ.get("APPDATA", "")
    localappdata = os.environ.get("LOCALAPPDATA", "")

    if appdata:
        for folder in ("Yap", "yap"):
            p = os.path.join(appdata, folder, "dictation-history", "history.sqlite")
            if os.path.isfile(p):
                candidates.append(p)

    if localappdata:
        packages_dir = os.path.join(localappdata, "Packages")
        if os.path.isdir(packages_dir):
            for pattern in (
                os.path.join(packages_dir, "O-megaEnterprise.YapDictation_*", "LocalCache", "Roaming", "Yap", "dictation-history", "history.sqlite"),
                os.path.join(packages_dir, "O-megaEnterprise.Yap*", "LocalCache", "Roaming", "Yap", "dictation-history", "history.sqlite"),
            ):
                for match in glob.glob(pattern):
                    if os.path.isfile(match):
                        candidates.append(match)

    # Deduplicate preserving order
    seen = set()
    unique: List[str] = []
    for path in candidates:
        norm = os.path.normcase(os.path.abspath(path))
        if norm not in seen:
            seen.add(norm)
            unique.append(path)
    return unique


def _read_one_db(db_path: str, limit: int) -> List[Dict[str, Any]]:
    """Read dictations from one SQLite database in read-only mode."""
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    conn: Optional[sqlite3.Connection] = None
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=1.5)
        conn.row_factory = sqlite3.Row
        cur = conn.execute(
            "SELECT id, text, created_at, status, word_count "
            "FROM dictations "
            "WHERE length(trim(text)) > 0 "
            "ORDER BY created_at DESC LIMIT ?",
            (max(1, int(limit)),),
        )
        rows: List[Dict[str, Any]] = []
        for row in cur.fetchall():
            rows.append(
                {
                    "id": str(row["id"] or ""),
                    "text": str(row["text"] or ""),
                    "created_at": int(row["created_at"] or 0),
                    "status": str(row["status"] or ""),
                    "word_count": int(row["word_count"] or 0),
                }
            )
        return rows
    except sqlite3.Error:
        return []
    finally:
        if conn is not None:
            try:
                conn.close()
            except sqlite3.Error:
                pass


def read_dictations(limit: int = 500, custom_path: str = "") -> List[Dict[str, Any]]:
    """Return newest dictations across all discovered local Yap databases."""
    files = discover_history_files(custom_path=custom_path)
    if not files:
        return []

    by_id: Dict[str, Dict[str, Any]] = {}
    for db_file in files:
        for item in _read_one_db(db_file, limit=limit):
            key = item["id"] or f"{item['created_at']}:{item['text'][:32]}"
            if key not in by_id or item["created_at"] > by_id[key]["created_at"]:
                by_id[key] = item

    ordered = sorted(by_id.values(), key=lambda x: x["created_at"], reverse=True)
    return ordered[:limit]


def filter_dictations(items: List[Dict[str, Any]], query: str, max_results: int = 20) -> List[Dict[str, Any]]:
    """Filter dictations by case-insensitive keywords, ranking exact phrase hits first."""
    q = (query or "").strip().lower()
    if not q:
        return items[:max_results]

    terms = [t for t in q.split() if t]
    scored: List[tuple[int, int, Dict[str, Any]]] = []
    for item in items:
        hay = item["text"].lower()
        if all(t in hay for t in terms):
            exact_bonus = 1 if q in hay else 0
            scored.append((exact_bonus, item["created_at"], item))

    scored.sort(key=lambda pair: (pair[0], pair[1]), reverse=True)
    return [pair[2] for pair in scored[:max_results]]


def compact_preview(text: str, max_chars: int = 110) -> str:
    """Collapse whitespace for clean single-line Flow Launcher result titles."""
    collapsed = " ".join(str(text or "").split())
    if len(collapsed) <= max_chars:
        return collapsed
    return collapsed[: max_chars - 1].rstrip() + "…"


def format_relative_time(ms_timestamp: int, now_ms: Optional[int] = None) -> str:
    """Format a millisecond epoch timestamp as a short readable label."""
    if not ms_timestamp or ms_timestamp <= 0:
        return ""
    now = int(time.time() * 1000) if now_ms is None else now_ms
    diff_sec = max(0, (now - ms_timestamp) // 1000)
    if diff_sec < 60:
        return "Just now"
    if diff_sec < 3600:
        return f"{diff_sec // 60}m ago"
    if diff_sec < 86400:
        return f"{diff_sec // 3600}h ago"
    dt = datetime.datetime.fromtimestamp(ms_timestamp / 1000.0)
    return dt.strftime("%b %d %H:%M")


def status_note(status: str) -> str:
    """Return a concise status label when a dictation was kept/saved instead of typed."""
    s = (status or "").strip().lower()
    if s in ("", "inserted", "sent", "copied"):
        return ""
    if s == "kept":
        return "Kept"
    if s == "saved":
        return "Saved"
    if s == "focus-changed":
        return "Not typed (focus changed)"
    return "Not typed"


def format_subtitle(item: Dict[str, Any], now_ms: Optional[int] = None) -> str:
    """Build a concise subtitle with timestamp, word count, and optional status note."""
    parts: List[str] = []
    when = format_relative_time(item.get("created_at", 0), now_ms=now_ms)
    if when:
        parts.append(when)
    wc = int(item.get("word_count") or 0)
    if wc <= 0:
        wc = len(str(item.get("text") or "").split())
    parts.append(f"{wc} word" if wc == 1 else f"{wc} words")
    note = status_note(str(item.get("status") or ""))
    if note:
        parts.append(note)
    parts.append("Enter to copy")
    return " · ".join(parts)


def find_yap_executable() -> Optional[str]:
    """Locate direct-installed Yap.exe on Windows if present."""
    localappdata = os.environ.get("LOCALAPPDATA", "")
    program_files = os.environ.get("ProgramFiles", "")
    candidates = []
    if localappdata:
        candidates.append(os.path.join(localappdata, "Programs", "Yap", "Yap.exe"))
        candidates.append(os.path.join(localappdata, "Programs", "yap", "Yap.exe"))
    if program_files:
        candidates.append(os.path.join(program_files, "Yap", "Yap.exe"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def find_store_aumid() -> Optional[str]:
    """Locate the Microsoft Store AUMID for Yap if installed via MSIX."""
    localappdata = os.environ.get("LOCALAPPDATA", "")
    if not localappdata:
        return None
    packages_dir = os.path.join(localappdata, "Packages")
    if not os.path.isdir(packages_dir):
        return None
    for match in glob.glob(os.path.join(packages_dir, "O-megaEnterprise.YapDictation_*")):
        pkg_family = os.path.basename(match)
        if pkg_family:
            return f"{pkg_family}!Yap"
    return None


def launch_yap() -> bool:
    """Launch Yap desktop app on Windows, returning True if a local launch succeeded."""
    exe = find_yap_executable()
    if exe:
        try:
            subprocess.Popen([exe], close_fds=True)
            return True
        except OSError:
            pass

    aumid = find_store_aumid()
    if aumid:
        try:
            subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{aumid}"], close_fds=True)
            return True
        except OSError:
            pass

    if hasattr(os, "startfile"):
        try:
            os.startfile("yap://open")  # type: ignore[attr-defined]
            return True
        except OSError:
            pass

    return False
