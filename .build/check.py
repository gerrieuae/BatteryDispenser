# Builds or opens a design and treats every feature warning as an error.
#   python check.py ..\AAA_Dispenser.sc             check a saved design
#   python check.py dispenser.json                  build the script on empty.sc and check it
#   python check.py dispenser.json --save ..\X.sc   ... and save it only if it is clean
# Exit code 0: no errors and no warnings; 1: at least one (all are listed).
import json, os, subprocess, sys, tempfile

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
if not os.path.exists(CLI) and os.path.exists("/mnt/c/Program Files/SolidCraft/solidcraft-cli.exe"):
    CLI = "/mnt/c/Program Files/SolidCraft/solidcraft-cli.exe"   # from WSL

def win(p):   # the CLI is a Windows program: give it Windows paths when run from WSL
    if CLI.endswith(".exe") and os.name != "nt":
        return subprocess.run(["wslpath", "-w", p], capture_output=True, text=True).stdout.strip()
    return p

def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__ if __doc__ else "usage: python check.py <design.sc | script.json> [--save out.sc]")
    src, save = args[0].replace("\\", os.sep), None
    if "--save" in args:
        save = args[args.index("--save") + 1].replace("\\", os.sep)
    fd, out = tempfile.mkstemp(suffix=".json", dir=os.path.dirname(os.path.abspath(__file__)))
    os.close(fd)
    try:
        cmd = [CLI, "eval", win(src), "--json-out", win(out)]
        if src.endswith(".json"):
            cmd += ["--in", win(os.path.join(os.path.dirname(os.path.abspath(__file__)), "empty.sc"))]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            sys.exit(f"FAILED: solidcraft-cli eval exited with {r.returncode}")
        with open(out, encoding="utf-8-sig") as f:
            d = json.load(f)
    finally:
        os.remove(out)
    bad = [f for f in d.get("timeline", []) if f.get("error") or f.get("warning")]
    for f in bad:
        kind = "ERROR" if f.get("error") else "WARNING"
        print(f"{kind:8} {f.get('name')}: {f.get('error') or f.get('warning')}")
    n = len(d.get("timeline", []))
    if bad:
        sys.exit(f"FAILED: {len(bad)} of {n} features have errors or warnings")
    print(f"OK: {n} features, no errors, no warnings")
    if save:
        r = subprocess.run([CLI, "run", win(src), "--in", win(os.path.join(os.path.dirname(os.path.abspath(__file__)), "empty.sc")),
                            "--save", win(save), "--quiet"])
        if r.returncode != 0:
            sys.exit(f"FAILED: saving {save}")
        print("saved", save)

main()
