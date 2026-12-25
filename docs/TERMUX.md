# Termux guide
Install Termux from F-Droid or the official GitHub release, then:
```bash
pkg update -y && pkg install -y python openjdk-17 git zip unzip
termux-setup-storage
git clone https://github.com/Hecker204/AURORA-APK-Studio.git
cd AURORA-APK-Studio
bash install.sh
aurora doctor
aurora
```
Optional: apktool, Android build-tools (aapt/zipalign/apksigner) and cmdline-tools (apkanalyzer) from trusted sources unlock decode/build/align/sign/verify and deeper inspection.
