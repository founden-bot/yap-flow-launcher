# -*- coding: utf-8 -*-
"""Flow Launcher JSON-RPC entry point for Yap Dictation (Windows)."""

from __future__ import annotations

import json
import os
import sys
import webbrowser
from typing import Any, Dict, List

PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)
SUB_DIR = os.path.join(PLUGIN_DIR, "plugin")
if SUB_DIR not in sys.path:
    sys.path.insert(0, SUB_DIR)

import yap_history  # noqa: E402

ICON_PATH = "Images\\app.png"


def _copy_action(text: str) -> Dict[str, Any]:
    return {
        "method": "Flow.Launcher.CopyToClipboard",
        "parameters": [text, True, True],
    }


def _open_url_action(url: str) -> Dict[str, Any]:
    return {
        "method": "open_url",
        "parameters": [url],
    }


def _open_yap_action() -> Dict[str, Any]:
    return {
        "method": "open_yap",
        "parameters": [],
    }


def _make_dictation_result(item: Dict[str, Any], score: int = 100) -> Dict[str, Any]:
    return {
        "Title": yap_history.compact_preview(item["text"]),
        "SubTitle": yap_history.format_subtitle(item),
        "IcoPath": ICON_PATH,
        "Score": score,
        "ContextData": [item["text"]],
        "JsonRPCAction": _copy_action(item["text"]),
    }


def _quick_action_results(installed: bool, latest: Dict[str, Any] | None, q: str) -> List[Dict[str, Any]]:
    ql = q.strip().lower()
    actions: List[Dict[str, Any]] = []

    def matches(*keywords: str) -> bool:
        if not ql:
            return True
        return any(ql in kw or kw.startswith(ql) for kw in keywords)

    if latest is not None and matches("last", "latest", "recent", "copy"):
        actions.append(
            {
                "Title": "Copy last dictation",
                "SubTitle": yap_history.compact_preview(latest["text"], 90),
                "IcoPath": ICON_PATH,
                "Score": 90 if ql else 30,
                "ContextData": [latest["text"]],
                "JsonRPCAction": _copy_action(latest["text"]),
            }
        )

    if installed and matches("open", "launch", "app", "yap"):
        actions.append(
            {
                "Title": "Open Yap",
                "SubTitle": "Launch the offline Yap dictation app on Windows",
                "IcoPath": ICON_PATH,
                "Score": 85 if ql else 20,
                "JsonRPCAction": _open_yap_action(),
            }
        )

    if not installed and matches("install", "download", "get", "windows", "yap", "open"):
        actions.append(
            {
                "Title": "Get Yap for Windows (offline voice dictation)",
                "SubTitle": "Dictate privately on Windows 10 and 11 with zero cloud uploads (yapapp.cc/windows)",
                "IcoPath": ICON_PATH,
                "Score": 100,
                "JsonRPCAction": _open_url_action(yap_history.WINDOWS_URL),
            }
        )
        actions.append(
            {
                "Title": f"Copy Winget command: {yap_history.WINGET_COMMAND}",
                "SubTitle": "Press Enter to copy the Windows Package Manager install command",
                "IcoPath": ICON_PATH,
                "Score": 90,
                "JsonRPCAction": _copy_action(yap_history.WINGET_COMMAND),
            }
        )

    if matches("transcribe", "audio", "file", "mp3", "wav", "m4a", "meeting"):
        actions.append(
            {
                "Title": "Transcribe audio file offline in browser",
                "SubTitle": "Open Yap's local audio-to-text transcriber (nothing uploaded, 30 min free)",
                "IcoPath": ICON_PATH,
                "Score": 80 if ql else 15,
                "JsonRPCAction": _open_url_action(yap_history.AUDIO_TOOL_URL),
            }
        )

    if matches("pro", "pricing", "upgrade", "license", "licence"):
        actions.append(
            {
                "Title": "Yap Pro plans and one-time licence",
                "SubTitle": "Open yapapp.cc/pricing (covers Windows, Mac, iPhone, Android, and editor plugins)",
                "IcoPath": ICON_PATH,
                "Score": 70 if ql else 10,
                "JsonRPCAction": _open_url_action(yap_history.PRICING_URL),
            }
        )

    return actions


def handle_query(query: str, settings: Dict[str, Any]) -> List[Dict[str, Any]]:
    custom_path = str(settings.get("history_path") or "").strip()
    files = yap_history.discover_history_files(custom_path=custom_path)
    installed = bool(files or yap_history.find_yap_executable() or yap_history.find_store_aumid())
    dictations = yap_history.read_dictations(limit=1000, custom_path=custom_path)
    latest = dictations[0] if dictations else None

    results: List[Dict[str, Any]] = []
    q = (query or "").strip()

    if dictations:
        matched = yap_history.filter_dictations(dictations, q, max_results=18)
        for idx, item in enumerate(matched):
            results.append(_make_dictation_result(item, score=200 - idx))

    results.extend(_quick_action_results(installed=installed, latest=latest, q=q))

    if not results:
        results.append(
            {
                "Title": f'No Yap dictations matching "{q}"',
                "SubTitle": "Try another word, or press Enter to open Yap",
                "IcoPath": ICON_PATH,
                "Score": 50,
                "JsonRPCAction": _open_yap_action() if installed else _open_url_action(yap_history.WINDOWS_URL),
            }
        )

    return results


def handle_context_menu(data: List[Any]) -> List[Dict[str, Any]]:
    text = str(data[0]) if data else ""
    items: List[Dict[str, Any]] = []
    if text:
        items.append(
            {
                "Title": "Copy full dictation",
                "SubTitle": "Copy the exact text with line breaks to clipboard",
                "IcoPath": ICON_PATH,
                "JsonRPCAction": _copy_action(text),
            }
        )
        single_line = " ".join(text.split())
        items.append(
            {
                "Title": "Copy as single line",
                "SubTitle": yap_history.compact_preview(single_line, 90),
                "IcoPath": ICON_PATH,
                "JsonRPCAction": _copy_action(single_line),
            }
        )
    items.append(
        {
            "Title": "Open Yap",
            "SubTitle": "Launch Yap for Windows",
            "IcoPath": ICON_PATH,
            "JsonRPCAction": _open_yap_action(),
        }
    )
    items.append(
        {
            "Title": "Get Yap for Windows / Pro",
            "SubTitle": "Open yapapp.cc/windows",
            "IcoPath": ICON_PATH,
            "JsonRPCAction": _open_url_action(yap_history.WINDOWS_URL),
        }
    )
    return items


def parse_settings(raw: Any) -> Dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return parsed
        except ValueError:
            return {}
    return {}


def main() -> None:
    request: Dict[str, Any] = {"method": "query", "parameters": [""], "settings": {}}
    if len(sys.argv) > 1 and sys.argv[1].strip():
        try:
            parsed = json.loads(sys.argv[1])
            if isinstance(parsed, dict):
                request = parsed
        except ValueError:
            pass

    method = str(request.get("method") or "query")
    params = request.get("parameters")
    if not isinstance(params, list):
        params = []
    settings = parse_settings(request.get("settings") or request.get("Settings"))

    if method == "query":
        query = str(params[0]) if params else ""
        print(json.dumps({"result": handle_query(query, settings)}, ensure_ascii=False))
        return

    if method == "context_menu":
        ctx_data = params[0] if params and isinstance(params[0], list) else params
        print(json.dumps({"result": handle_context_menu(ctx_data)}, ensure_ascii=False))
        return

    if method == "open_url":
        url = str(params[0]) if params else yap_history.WINDOWS_URL
        if url.startswith("https://") or url.startswith("http://"):
            webbrowser.open(url)
        print(json.dumps({"result": []}))
        return

    if method == "open_yap":
        if not yap_history.launch_yap():
            webbrowser.open(yap_history.WINDOWS_URL)
        print(json.dumps({"result": []}))
        return

    print(json.dumps({"result": []}))


if __name__ == "__main__":
    main()
