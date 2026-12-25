# AURORA APK Studio

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Android-green) ![License](https://img.shields.io/badge/License-MIT-yellow) ![Version](https://img.shields.io/badge/Version-1.0.0-purple)

A terminal-first APK inspection and authorized modification toolkit for Android/Termux. Clone it, install it, run `aurora`.

## Features
- Interactive menu and APK picker (Downloads/shared storage/custom path)
- APK metadata, package, SDK, permissions, activities, services, receivers, providers
- Archive listing and safe extraction (path-traversal protected)
- DEX printable-string extraction, SHA-256 hashing, signature verification
- APKTool decode/rebuild, zipalign and apksigner signing when those tools are installed
- JSON scan reports, project workspace, own-app profiles (`aurora profiles`)
- `aurora doctor` shows every tool and how to install missing ones

## Quick start (Termux)
```bash
pkg update -y && pkg install -y python openjdk-17 git zip unzip
termux-setup-storage
git clone https://github.com/Hecker204/AURORA-APK-Studio.git
cd AURORA-APK-Studio
bash install.sh
aurora
```

## Commands
| Command | What it does |
|---|---|
| `aurora` | Interactive menu |
| `aurora doctor` | Check tools + install hints |
| `aurora inspect app.apk` | Inspect + JSON report |
| `aurora list app.apk` | List archive contents |
| `aurora extract app.apk` | Safe extraction |
| `aurora dex-strings app.apk` | Extract DEX strings |
| `aurora decode app.apk` | APKTool decode |
| `aurora build project-dir` | APKTool rebuild |
| `aurora align app.apk` | zipalign |
| `aurora sign app.apk` | Sign (password via prompt or `AURORA_KEYSTORE_PASSWORD`) |
| `aurora verify app.apk` | Verify signature |
| `aurora profiles --add GlassKey --package com.glasskey.app` | Save own-app profile |

Output goes to `~/AURORA-Workspace/` (override with `AURORA_HOME`).

## Safety boundary
AURORA does **not** remove third-party paid features, bypass subscriptions/payment/license checks, or disable another developer's ads. It is for APKs you own or are authorized to modify. For your own app, make ad-free/premium-test variants in source/build config, then rebuild and sign.

## Limitations
- Inspection depth depends on installed Android tooling (apkanalyzer/aapt).
- decode/build need apktool; align/sign/verify need Android build-tools. `aurora doctor` tells you what is missing.
- Rebuilt APKs signed with a local key will not install as an update over the original unless you use your original signing key.
- Test on copies; never overwrite your original APK.

## Troubleshooting
- `aurora: command not found` — add `~/.local/bin` to PATH, or run `python -m aurora.cli`.
- Tool NOT FOUND — run `aurora doctor` and follow the hint.
- Storage permission — run `termux-setup-storage` once.

## Development
```bash
python -m unittest discover -s tests -v
```

## License
MIT — see [LICENSE](LICENSE).
