# Yap Dictation for Flow Launcher

Search, copy, and reuse your offline [Yap](https://yapapp.cc/windows) voice dictations directly from [Flow Launcher](https://www.flowlauncher.com/) on Windows 10 and Windows 11.

## Features

- **Instant dictation history search (`yap <keywords>`)**: Searches your local Yap SQLite history across both the Microsoft Store edition and the direct Windows installer.
- **One-keystroke copy**: Press `Enter` on any result to copy the full dictation text to your clipboard (or press `Shift+Enter` for the context menu to copy as a single line or open Yap).
- **Quick actions (`yap open`, `yap last`, `yap transcribe`, `yap winget`)**: Open the Yap Windows app, copy your most recent dictation, open Yap's local browser audio-to-text transcriber, or copy the `winget` install command.
- **100% local and zero external dependencies**: Uses only the Python standard library (`sqlite3`) included with Flow Launcher's built-in Python runtime. Read-only access to your local dictation history; zero data is sent anywhere.

## Usage

1. Install **Yap Dictation** from the Flow Launcher Plugin Store (`pm install Yap Dictation`).
2. Press your Flow Launcher shortcut (`Alt+Space`) and type `yap` to see your latest dictations, or `yap <search terms>` to filter them.
3. Press `Enter` to copy a dictation to your clipboard.

Need Yap for Windows? Download it at [yapapp.cc/windows](https://yapapp.cc/windows) or run `winget install -e --id OMegaEnterprise.Yap`.

## Privacy

This plugin opens your local Yap SQLite database (`%APPDATA%\Yap\dictation-history\history.sqlite` or the Microsoft Store AppContainer equivalent) in read-only mode. Nothing is uploaded, logged externally, or modified.

## License

MIT License. Copyright (c) 2026 O-mega Enterprise, Inc. (Yap).
