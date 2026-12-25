#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"
command -v python >/dev/null 2>&1 || { echo "Install Python first: pkg install python"; exit 1; }
python -m pip install --user --upgrade pip setuptools wheel
python -m pip install --user .
mkdir -p "$HOME/AURORA-Workspace"
echo "[AURORA] Installed. Run: aurora"
echo "If 'aurora' is not found, add ~/.local/bin to PATH or run: python -m aurora.cli"
