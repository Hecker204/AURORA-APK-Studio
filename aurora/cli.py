import argparse, json, sys, os, subprocess
from pathlib import Path
from . import __version__
from . import core

def choose_apk():
    candidates = []
    roots = [Path.home()/"storage"/"downloads", Path.home()/"Downloads", Path.home()/"storage"/"shared"]
    seen = set()
    for root in roots:
        if root.exists():
            try:
                for p in root.rglob("*.apk"):
                    if p.is_file() and str(p) not in seen:
                        candidates.append(p); seen.add(str(p))
                    if len(candidates) >= 150: break
            except (PermissionError, OSError): pass
    print("\nAPK files found:")
    for i,p in enumerate(candidates,1): print(f" {i:>3}. {p}")
    print("  0. Enter a path manually")
    while True:
        s = input("\nSelect APK number: ").strip()
        if s == "0":
            raw = input("APK full path: ").strip().strip('"').strip("'")
            return Path(raw).expanduser()
        if s.isdigit() and 1 <= int(s) <= len(candidates): return candidates[int(s)-1]
        print("Invalid selection.")

def pause():
    input("\nPress Enter to continue...")

def menu():
    while True:
        print("\n" + "="*52)
        print("             A U R O R A  APK  STUDIO")
        print(f"                    Termux Edition v{__version__}")
        print("="*52)
        print(" 1. Select APK and inspect")
        print(" 2. List APK contents")
        print(" 3. Extract APK")
        print(" 4. Extract DEX printable strings")
        print(" 5. Decode APK with APKTool")
        print(" 6. Build decoded project")
        print(" 7. Align APK")
        print(" 8. Sign APK")
        print(" 9. Verify APK signature")
        print("10. Check installed tools")
        print("11. Open AURORA workspace")
        print(" 0. Exit")
        choice = input("\nAURORA > ").strip()
        try:
            if choice == "0": print("AURORA closed."); return
            if choice == "10":
                for k,v in core.doctor().items(): print(f"{k:14} {v['path'] or 'NOT FOUND — '+str(v['hint'])}")
            elif choice == "11":
                os.system(f'ls -la "{core.HOME}"')
            elif choice in {"1","2","3","4","5","7","8","9"}:
                p = choose_apk()
                if choice == "1":
                    r = core.inspect(p); print(json.dumps(r, indent=2, ensure_ascii=False))
                    saved = core.save_report(r); print(f"\nReport saved: {saved}")
                elif choice == "2":
                    for name,size,compressed in core.list_archive(p):
                        print(f"{size:>10} B  {name}")
                elif choice == "3": print("Extracted to:", core.extract(p))
                elif choice == "4":
                    dest,n = core.dex_strings(p); print(f"Saved {n} lines to: {dest}")
                elif choice == "5":
                    dest,out = core.decode(p); print(out); print("Decoded project:", dest)
                elif choice == "7": print("Aligned APK:", core.align(p)[0])
                elif choice == "8": print("Signed APK:", core.sign(p)[0])
                elif choice == "9":
                    rc,out = core.verify_signature(p); print(out); print("Exit code:",rc)
            elif choice == "6":
                raw = input("Decoded project directory: ").strip().strip('"').strip("'")
                print(core.build(raw)[0])
            else: print("Unknown option.")
        except KeyboardInterrupt: print("\nCancelled.")
        except Exception as e: print(f"\n[ERROR] {e}")
        pause()

def main():
    parser = argparse.ArgumentParser(prog="aurora", description="AURORA APK Studio — Termux Edition")
    sub = parser.add_subparsers(dest="cmd")
    for cmd in ("inspect","list","extract","dex-strings","decode","align","sign","verify"):
        sp = sub.add_parser(cmd); sp.add_argument("apk")
    sub.add_parser("doctor"); bp=sub.add_parser("build"); bp.add_argument("project"); pp=sub.add_parser("profiles"); pp.add_argument("--add"); pp.add_argument("--package",default=""); pp.add_argument("--output",default="")
    args = parser.parse_args()
    if not args.cmd: return menu()
    try:
        if args.cmd == "doctor":
            for k,v in core.doctor().items(): print(f"{k:14} {v['path'] or 'NOT FOUND — '+str(v['hint'])}")
        elif args.cmd == "inspect":
            r=core.inspect(args.apk); print(json.dumps(r,indent=2,ensure_ascii=False)); print("Report:",core.save_report(r))
        elif args.cmd == "list":
            for n,s,c in core.list_archive(args.apk): print(f"{s:>10} {n}")
        elif args.cmd == "extract": print(core.extract(args.apk))
        elif args.cmd == "dex-strings": print(core.dex_strings(args.apk)[0])
        elif args.cmd == "decode": print(core.decode(args.apk)[0])
        elif args.cmd == "align": print(core.align(args.apk)[0])
        elif args.cmd == "sign": print(core.sign(args.apk)[0])
        elif args.cmd == "build": print(core.build(args.project)[0])
        elif args.cmd == "profiles":
            items=core.add_profile(args.add,args.package,args.output) if args.add else core.profiles()
            print(json.dumps(items,indent=2,ensure_ascii=False))
        elif args.cmd == "verify":
            rc,out=core.verify_signature(args.apk); print(out); sys.exit(rc)
    except Exception as e:
        print(f"AURORA error: {e}",file=sys.stderr); sys.exit(1)

if __name__ == "__main__": main()
