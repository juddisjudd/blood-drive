"""Puts the icon into a finished program. Run: uv run --no-project scripts/set-icon.py PROGRAM.exe"""
import ctypes, struct, sys
from pathlib import Path

k = ctypes.WinDLL("kernel32", use_last_error=True)
k.BeginUpdateResourceW.restype = ctypes.c_void_p
k.UpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint16, ctypes.c_char_p, ctypes.c_uint32]
k.EndUpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_int]

ico = (Path(__file__).resolve().parent.parent / "assets" / "blood-drive.ico").read_bytes()
count = struct.unpack_from("<H", ico, 4)[0]
update = k.BeginUpdateResourceW(sys.argv[1], False)
group, ok = ico[:6], bool(update)
for i in range(count):
    entry = ico[6 + 16 * i : 22 + 16 * i]
    size, at = struct.unpack_from("<II", entry, 8)
    group += entry[:12] + struct.pack("<H", i + 1)
    ok = ok and k.UpdateResourceW(update, 3, i + 1, 1033, ico[at : at + size], size)
ok = ok and k.UpdateResourceW(update, 14, 1, 1033, group, len(group))
if not (ok and k.EndUpdateResourceW(update, False)):
    sys.exit(f"could not set the icon: Windows error {ctypes.get_last_error()}")
