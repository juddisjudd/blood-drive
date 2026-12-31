"""Saves pictures of the windows one program draws. Run: uv run --with pillow live/shot.py OUT_DIR SECONDS,SECONDS PROGRAM ARGS"""
import ctypes, subprocess, sys, time
from ctypes import wintypes
from pathlib import Path
from PIL import Image

u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
for f in (u.GetDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap, g.SelectObject):
    f.restype = ctypes.c_void_p
P = ctypes.c_void_p


def windows(pid):
    out = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def each(h, _):
        owner, r, title = wintypes.DWORD(), wintypes.RECT(), ctypes.create_unicode_buffer(99)
        u.GetWindowThreadProcessId(h, ctypes.byref(owner))
        if owner.value == pid and u.IsWindowVisible(h):
            u.GetWindowRect(h, ctypes.byref(r))
            u.GetWindowTextW(h, title, 99)
            out.append((h, title.value, r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True

    u.EnumWindows(each, 0)
    return out


def picture(h, w, ht):
    screen = u.GetDC(None)
    dc = g.CreateCompatibleDC(P(screen))
    bmp = g.CreateCompatibleBitmap(P(screen), w, ht)
    g.SelectObject(P(dc), P(bmp))
    u.PrintWindow(wintypes.HWND(h), P(dc), 2)
    head = (ctypes.c_uint32 * 10)(40, w, (-ht) & 0xFFFFFFFF, 1 | 32 << 16)
    data = ctypes.create_string_buffer(w * ht * 4)
    g.GetDIBits(P(dc), P(bmp), 0, ht, data, head, 0)
    g.DeleteObject(P(bmp))
    g.DeleteDC(P(dc))
    u.ReleaseDC(None, P(screen))
    top = Image.frombuffer("RGBA", (w, ht), data, "raw", "BGRA", 0, 1)
    back = Image.new("RGBA", (w, ht), (150, 160, 170, 255))
    return Image.alpha_composite(back, top.convert("RGBA")).convert("RGB")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(sys.argv[3:])
    began = time.monotonic()
    for n, at in enumerate(map(float, sys.argv[2].split(","))):
        time.sleep(max(0, began + at - time.monotonic()))
        for h, title, x, y, w, ht in windows(p.pid):
            name = f"{n}-{title.replace(' ', '-').lower()}.png"
            picture(h, w, ht).save(out / name)
            print(at, title, x, y, w, ht, name, flush=True)
    p.kill()
