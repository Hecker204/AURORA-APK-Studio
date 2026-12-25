from pathlib import Path
import hashlib, sys, json, os, shutil, subprocess, zipfile, re, datetime, getpass

HOME = Path(os.environ.get("AURORA_HOME", str(Path.home() / "AURORA-Workspace"))).expanduser()
INBOX = HOME / "input"
OUT = HOME / "output"
REPORTS = HOME / "reports"
PROJECTS = HOME / "projects"
for p in (INBOX, OUT, REPORTS, PROJECTS): p.mkdir(parents=True, exist_ok=True)

TOOLS = ("python", "java", "apktool", "aapt", "apkanalyzer", "zipalign", "apksigner", "keytool")

def which(name):
    return sys.executable if name=="python" else shutil.which(name)

def run(args, cwd=None):
    try:
        p = subprocess.run([str(x) for x in args], cwd=cwd, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return p.returncode, p.stdout
    except FileNotFoundError:
        return 127, f"Command not found: {args[0]}"
    except Exception as e:
        return 1, str(e)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()

def validate_apk(path):
    p = Path(path).expanduser()
    if not p.is_file(): raise ValueError(f"File not found: {p}")
    if p.suffix.lower() != ".apk": raise ValueError("Selected file is not an .apk")
    if not zipfile.is_zipfile(p): raise ValueError("APK is not a valid ZIP archive")
    return p.resolve()

def archive_info(path):
    p = validate_apk(path)
    with zipfile.ZipFile(p) as z:
        names = z.namelist()
        dex = [n for n in names if re.fullmatch(r"classes(\d*)\.dex", n)]
        native = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and len(n.split("/")) > 2})
        return {"file": str(p), "size_bytes": p.stat().st_size, "sha256": sha256(p),
                "entries": len(names), "dex_files": dex, "native_abis": native,
                "manifest_present": "AndroidManifest.xml" in names,
                "resources_present": "resources.arsc" in names}

def inspect(path):
    p = validate_apk(path)
    info = archive_info(p)
    result = {"created_at": datetime.datetime.now().astimezone().isoformat(),
              "apk": info, "tools": {t: which(t) for t in TOOLS},
              "manifest": {}, "permissions": [], "activities": [], "services": [],
              "receivers": [], "providers": [], "notes": []}
    if which("apkanalyzer"):
        rc, out = run(["apkanalyzer", "manifest", "print", p])
        if rc == 0:
            result["manifest"]["text"] = out[:200000]
            result["permissions"] = re.findall(r'<uses-permission[^>]+android:name="([^"]+)"', out)
            for tag, key in (("activity","activities"),("service","services"),
                             ("receiver","receivers"),("provider","providers")):
                result[key] = re.findall(r'<'+tag+r'[^>]+android:name="([^"]+)"', out)
        else: result["notes"].append("apkanalyzer could not parse manifest: " + out[:1000])
    elif which("aapt"):
        rc, out = run(["aapt", "dump", "badging", p])
        if rc == 0:
            result["manifest"]["badging"] = out[:50000]
            m = re.search(r"package: name='([^']+)' versionCode='([^']*)' versionName='([^']*)'", out)
            if m: result["manifest"].update(package=m.group(1), version_code=m.group(2), version_name=m.group(3))
            result["permissions"] = re.findall(r"uses-permission: name='([^']+)'", out)
        else: result["notes"].append("aapt failed: " + out[:1000])
    else:
        result["notes"].append("Install apkanalyzer or aapt for decoded manifest details.")
    return result

def list_archive(path):
    p = validate_apk(path)
    with zipfile.ZipFile(p) as z:
        return sorted((i.filename, i.file_size, i.compress_size) for i in z.infolist())

def extract(path, destination=None):
    p = validate_apk(path)
    dest = Path(destination).expanduser() if destination else OUT / (p.stem + "-extracted")
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()
    with zipfile.ZipFile(p) as z:
        for info in z.infolist():
            target = (dest / info.filename).resolve()
            if root not in target.parents and target != root:
                raise ValueError("Unsafe archive path detected; extraction stopped.")
        z.extractall(dest)
    return dest

def dex_strings(path, destination=None):
    p = validate_apk(path)
    dest = Path(destination).expanduser() if destination else REPORTS / (p.stem + "-dex-strings.txt")
    lines = []
    with zipfile.ZipFile(p) as z:
        dexes = [n for n in z.namelist() if re.fullmatch(r"classes(\d*)\.dex", n)]
        for name in dexes:
            data = z.read(name)
            # Best-effort printable UTF-8/ASCII runs; not a full DEX disassembler.
            runs = re.findall(rb"[\x20-\x7e]{4,}", data)
            lines.append(f"===== {name} =====")
            lines.extend(x.decode("utf-8", "replace") for x in runs)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines), encoding="utf-8")
    return dest, len(lines)

def save_report(report, path=None):
    dest = Path(path).expanduser() if path else REPORTS / (Path(report["apk"]["file"]).stem + "-report.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return dest

HINTS={"python":"pkg install python","java":"pkg install openjdk-17","apktool":"Install apktool from a trusted source and put it on PATH","aapt":"Install Android build-tools (aapt) from a trusted source","apkanalyzer":"Install Android cmdline-tools (apkanalyzer)","zipalign":"Install Android build-tools (zipalign)","apksigner":"Install Android build-tools (apksigner)","keytool":"pkg install openjdk-17"}
def doctor():
    return {t: {"path": which(t), "hint": None if which(t) else HINTS.get(t)} for t in TOOLS}
def profiles():
    cfg=HOME/"profiles.json"
    if cfg.is_file():
        try: return json.loads(cfg.read_text(encoding="utf-8"))
        except Exception: return []
    return []
def add_profile(name, package="", output=""):
    items=profiles(); items=[p for p in items if p.get("name")!=name]
    items.append({"name":name,"package":package,"output":output})
    (HOME/"profiles.json").write_text(json.dumps(items,indent=2),encoding="utf-8"); return items

def decode(path):
    p = validate_apk(path)
    if not which("apktool"): raise RuntimeError("apktool is not installed. Install it, then retry.")
    dest = PROJECTS / (p.stem + "-decoded")
    if dest.exists(): raise FileExistsError(f"Project already exists: {dest}")
    rc, out = run(["apktool", "d", "-f", p, "-o", dest])
    if rc: raise RuntimeError(out)
    return dest, out

def build(project):
    d = Path(project).expanduser().resolve()
    if not d.is_dir(): raise ValueError("Decoded project directory not found.")
    if not which("apktool"): raise RuntimeError("apktool is not installed.")
    dest = OUT / (d.name.replace("-decoded","") + "-unsigned.apk")
    rc, out = run(["apktool", "b", d, "-o", dest])
    if rc: raise RuntimeError(out)
    return dest, out

def align(path):
    p = validate_apk(path)
    if not which("zipalign"): raise RuntimeError("zipalign is not installed.")
    dest = OUT / (p.stem + "-aligned.apk")
    rc, out = run(["zipalign", "-f", "-v", "4", p, dest])
    if rc: raise RuntimeError(out)
    return dest, out

def sign(path):
    p = validate_apk(path)
    if not which("apksigner"): raise RuntimeError("apksigner is not installed.")
    ks = Path(os.environ.get("AURORA_KEYSTORE", str(HOME / "aurora-debug.keystore"))).expanduser()
    password = os.environ.get("AURORA_KEYSTORE_PASSWORD") or getpass.getpass("Keystore password (local debug key): ")
    if not password: raise ValueError("A keystore password is required (set AURORA_KEYSTORE_PASSWORD or enter it).")
    if not ks.exists():
        if not which("keytool"): raise RuntimeError("keytool is required to create the local signing key.")
        rc, out = run(["keytool", "-genkeypair", "-v", "-keystore", ks, "-alias", "aurora",
                       "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
                       "-storepass", password, "-keypass", password,
                       "-dname", "CN=AURORA Local Test,O=AURORA,C=BD"])
        if rc: raise RuntimeError(out)
        try: ks.chmod(0o600)
        except OSError: pass
    dest = OUT / (p.stem + "-signed.apk")
    rc, out = run(["apksigner", "sign", "--ks", ks, "--ks-key-alias", "aurora",
                   "--ks-pass", f"pass:{password}", "--key-pass", f"pass:{password}",
                   "--out", dest, p])
    if rc: raise RuntimeError(out)
    return dest, out

def verify_signature(path):
    p = validate_apk(path)
    if not which("apksigner"): raise RuntimeError("apksigner is not installed.")
    return run(["apksigner", "verify", "--verbose", "--print-certs", p])
