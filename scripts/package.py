"""Makes dist/blood-drive-windows-x64.zip from build/. Run: uv run --no-project --with pefile==2024.8.26 scripts/package.py"""
import hashlib, os, re, subprocess, sys, zipfile
from pathlib import Path

import pefile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "blood-drive-windows-x64.zip"
RUNTIME = ["msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"]


def runtime_folder():
    where = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    found = subprocess.run([where, "-latest", "-products", "*", "-property", "installationPath"], capture_output=True, text=True, check=True)
    folders = Path(found.stdout.strip()).glob("VC/Redist/MSVC/*/x64/Microsoft.VC*.CRT")
    return max(folders, key=lambda f: [int(n) for n in re.findall(r"\d+", f.parents[1].name)])


def check_imports(program):
    """Every library must come with Windows or with the package."""
    pe = pefile.PE(program, fast_load=True)
    pe.parse_data_directories([pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
    names = {e.dll.decode().lower() for e in pe.DIRECTORY_ENTRY_IMPORT}
    if "vulkan-1.dll" in names:
        sys.exit(f"{program.name} needs vulkan-1.dll to start, and some PCs do not have it")
    missing = {n for n in names if re.match(r"(msvcp|vcruntime|vcomp|concrt)", n)} - set(RUNTIME)
    if missing:
        sys.exit(f"{program.name} needs {missing}, which the package leaves out")


files = {f"assets/{f.name}": f for f in (ROOT / "assets").iterdir() if f.suffix in (".ttf", ".txt")}
for name in ("blood-drive.exe", "blood-drive-talk.exe"):
    files[name] = ROOT / "build" / name
    check_imports(files[name])
for name in RUNTIME:
    files[name] = runtime_folder() / name
for f in (ROOT / "scripts" / "package").iterdir():
    files[f.name] = f
for f in (ROOT / "licenses").iterdir():
    files[f"licenses/{f.name}"] = f
files["licenses/blood.txt"] = ROOT / ".toolchain" / "LICENSE"
files["licenses/blood-third-party.md"] = ROOT / ".toolchain" / "THIRD-PARTY-NOTICES.md"
files["NOTICES.md"] = ROOT / "NOTICES.md"
files["LICENSE.txt"] = ROOT / "LICENSE"

OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name in sorted(files):
        z.write(files[name], name)
digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
(OUT.parent / "SHA256SUMS.txt").write_text(f"{digest}  {OUT.name}\n", newline="\n")
print(f"{OUT.name}: {len(files)} files, {OUT.stat().st_size / 1e6:.1f} MB, {digest}")
