"""Makes dist/blood-drive-windows-x64.zip and dist/blood-drive-setup-x64.exe from build/.
Run: uv run --no-project --with pefile==2024.8.26 scripts/package.py [--require-installer]"""
import hashlib, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

import pefile

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ZIP_OUT = DIST / "blood-drive-windows-x64.zip"
SETUP_OUT = DIST / "blood-drive-setup-x64.exe"
STAGE = DIST / "stage"
RUNTIME = ["msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"]


def app_version():
    text = (ROOT / "paint" / "version.blood").read_text(encoding="utf-8")
    match = re.search(r'^pub const VERSION: str = "([^"]+)"', text, re.M)
    if not match:
        sys.exit("paint/version.blood has no VERSION")
    return match.group(1)


def runtime_folder():
    where = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    found = subprocess.run([where, "-latest", "-products", "*", "-property", "installationPath"], capture_output=True, text=True, check=True)
    folders = Path(found.stdout.strip()).glob("VC/Redist/MSVC/*/x64/Microsoft.VC*.CRT")
    return max(folders, key=lambda f: [int(n) for n in re.findall(r"\d+", f.parents[1].name)])


def find_iscc():
    found = shutil.which("iscc")
    if found:
        return Path(found)
    for base in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""), os.environ.get("LOCALAPPDATA", "")):
        if not base:
            continue
        for rel in ("Inno Setup 6/ISCC.exe", "Programs/Inno Setup 6/ISCC.exe"):
            candidate = Path(base) / rel
            if candidate.is_file():
                return candidate
    return None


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


require_installer = "--require-installer" in sys.argv[1:]
version = app_version()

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

DIST.mkdir(exist_ok=True)
if STAGE.exists():
    shutil.rmtree(STAGE)
for rel, src in sorted(files.items()):
    dst = STAGE / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for rel in sorted(files):
        z.write(STAGE / rel, rel)

artifacts = [ZIP_OUT]
iscc = find_iscc()
if iscc:
    if SETUP_OUT.exists():
        SETUP_OUT.unlink()
    subprocess.run(
        [
            str(iscc),
            "/Q",
            f"/DAppVersion={version}",
            f"/DStageDir={STAGE}",
            f"/DOutputDir={DIST}",
            str(ROOT / "scripts" / "installer.iss"),
        ],
        check=True,
    )
    artifacts.append(SETUP_OUT)
elif require_installer:
    sys.exit("Inno Setup (ISCC.exe) is not installed")
else:
    print("note: Inno Setup (ISCC.exe) not found; skipped installer build")

shutil.rmtree(STAGE)

lines = []
for artifact in artifacts:
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    lines.append(f"{digest}  {artifact.name}")
    print(f"{artifact.name}: {artifact.stat().st_size / 1e6:.1f} MB, {digest}")
(DIST / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", newline="\n")
