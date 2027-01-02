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

## Team Lifetime Licences & Offline Workflows

- **Multi-Seat Team Lifetime Bundles (Mac + Windows + iPhone + Android, pay once on Stripe):** 3 seats ($267), 5 seats ($395), or 10 seats ($690) once with instant VAT/EIN invoice at [yapapp.cc/teams/lifetime](https://yapapp.cc/teams/lifetime?utm_source=github&utm_medium=readme&utm_campaign=flow-launcher&utm_content=teams).
- **IT, HIPAA, GDPR & ABA Rule 1.6 Procurement Kits + 3-Year TCO Calculator:** [yapapp.cc/procurement](https://yapapp.cc/procurement?utm_source=github&utm_medium=readme&utm_campaign=flow-launcher&utm_content=procurement)
- **Open-source Voice Coding & Workflow Kit:** [founden-bot/offline-voice-coding-kit](https://github.com/founden-bot/offline-voice-coding-kit)

## Try Offline Now or Own Yap Pro Lifetime (No Subscription Required)

Built for Windows keyboard & accessibility power users who want speech recognition that never leaves their device:

- **Try local audio-to-text in your browser (zero install, zero upload):** [yapapp.cc/audio-to-text](https://yapapp.cc/audio-to-text?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=demo)
- **3-Year Offline vs Cloud Cost Calculator & Playbooks:** [Savings Calculator](https://yapapp.cc/calculator?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=calculator) · [Hands-Free & Privacy Playbooks](https://yapapp.cc/playbooks/rsi-accessibility-hands-free-dictation?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=playbook)
- **Zero-Login Stripe Checkout:** [Own Yap Pro Lifetime ($99 launch through Jan 7, regular $129 once)](https://yapapp.cc/pricing?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=lifetime#prepaid) or [Team Lifetime Packs (3/5/10 seats with VAT/EIN invoice)](https://yapapp.cc/teams/lifetime?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=teams#order)

## Real Product Walkthrough Demos (Apple Silicon Mac)

- **[Watch Demo 1 (57s MP4): Offline Voice Coding, Live Local Browser Transcription & 3-Year Savings Calculator](https://youtu.be/LyuFIJhJ3Yo) ([MP4 download](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-offline-voice-coding-mac-demo.mp4))**
- **[Watch Demo 2 (60s MP4): Private Offline Dictation for Writers, Clinicians, HIPAA/GDPR Teams & Zero-Login Stripe Checkout](https://youtu.be/-yBC3hoR2hU) ([MP4 download](https://github.com/founden-bot/offline-voice-coding-kit/releases/download/v1.2.0/yap-private-mac-dictation-teams-demo.mp4))**


## Yap Pro & Switching from Cloud Dictation

- **Yap Pro (direct checkout, 10-day free trial):** [$49 first year ($6.90/month or $99 one-time Lifetime launch offer)](https://yapapp.cc/pricing?utm_source=flow-launcher&utm_medium=plugin&utm_campaign=yap-flow-launcher) unlocks extended Custom Words, 4-hour local audio transcription, and the native Mac, Windows, iPhone, and Android apps.
- **Switching from Wispr Flow, Superwhisper, MacWhisper, or Dragon?** [Convert your existing word list to `custom-words.json` in your browser](https://yapapp.cc/switch?utm_source=flow-launcher&utm_medium=plugin&utm_campaign=yap-flow-launcher) (100% client-side, zero upload).

## License

MIT License. Copyright (c) 2026 O-mega Enterprise, Inc. (Yap).

- **Self-hosted Nextcloud & LibreOffice Writer:** [Yap for Nextcloud (AGPL-3.0, browser-local Whisper, zero GPU server)](https://yapapp.cc/nextcloud?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=nextcloud) ([Deutsch](https://yapapp.cc/de/nextcloud)) and [Yap for LibreOffice Writer (.oxt, MIT)](https://yapapp.cc/libreoffice?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher&utm_content=libreoffice) ([Deutsch](https://yapapp.cc/de/libreoffice)).

## Back-to-Work 2027 & Offline Transcription

- **Back-to-Work 2027 Setup & Offers (Mac, Windows, iPhone, Android):** [yapapp.cc/back-to-work](https://yapapp.cc/back-to-work?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher) ($49 first year, $99 one-time Lifetime, or free 14-day trial with 2 minutes free before creating an account)
- **Free In-Browser Offline Audio Transcription (zero upload, speaker labels):** [yapapp.cc/offline-transcription](https://yapapp.cc/offline-transcription?utm_source=github&utm_medium=readme&utm_campaign=yap-flow-launcher)

## January 2027 Windows, Mac & Localized EUR/BRL Resources

- **Windows 10/11 offline dictation & Win+H / Voice Access fix guide:** https://yapapp.cc/windows-dictation-not-working (machine-readable catalog: https://yapapp.cc/windows-dictation.json)
- **Interactive Mac & Windows hotkey onboarding & conflict checker (Fn, Ctrl+Win, Right Alt, F9, ISO keyboards):** https://yapapp.cc/setup
- **Free zero-upload browser audio transcriber (60 min/file free, up to 2 GB, 99 languages):** https://yapapp.cc/audio-to-text (catalog: https://yapapp.cc/audio-to-text.json)
- **Privacy-first workflows:** https://yapapp.cc/engineers , https://yapapp.cc/executives , https://yapapp.cc/mac-dictation.json
- **Localized European & Brazilian Windows/Mac pages (direct EUR/BRL Stripe checkout, 10-day trial, Lifetime, 3/5-seat Team Lifetime):** [DE](https://yapapp.cc/de/windows) | [FR](https://yapapp.cc/fr/windows) | [NL](https://yapapp.cc/nl/windows) | [ES](https://yapapp.cc/es/windows) | [IT](https://yapapp.cc/it/windows) | [PT](https://yapapp.cc/pt/windows) | [Teams](https://yapapp.cc/teams/lifetime)
