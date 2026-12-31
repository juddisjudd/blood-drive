"""Types one question into the real app and saves pictures of the answer. Uses your own login for that assistant.
Run: uv run --with pillow live/talk_test.py OUT_DIR HOME_DIR WAIT_SECONDS QUESTION
HOME_DIR/settings.json picks the assistant and the voice."""
import ctypes, subprocess, sys, time
from ctypes import wintypes
from pathlib import Path

from shot import picture, u, windows

u.FindWindowW.restype = ctypes.c_void_p
u.GetForegroundWindow.restype = ctypes.c_void_p

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
EXE = Path(__file__).resolve().parent.parent / "build" / "blood-drive-talk.exe"
p = subprocess.Popen([EXE, "--home", sys.argv[2], "--show-in-captures"])

def window(name):
    return next((w for w in windows(p.pid) if w[1] == f"Blood Drive {name}"), None)


def wait_for(name, seconds=8):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if window(name):
            return window(name)
        time.sleep(0.05)
    raise SystemExit(f"no {name} window")


def snap(name, pane):
    h, _, _, _, w, ht = wait_for(pane)
    picture(h, w, ht).save(out / f"{name}.png")


def menu(downs):
    """Opens the drop's own menu and picks an item with the keyboard."""
    drop, tray = wintypes.HWND(wait_for("drop")[0]), wintypes.HWND(u.FindWindowW(None, "Blood Drive tray"))
    for message, keys in ((0x0200, 0), (0x0204, 2), (0x0205, 0)):
        u.PostMessageW(drop, message, keys, 28 << 16 | 28)
        time.sleep(0.05)
    time.sleep(0.5)
    for k in [0x28] * downs + [0x0D]:
        u.PostMessageW(tray, 0x0100, k, 0)
        time.sleep(0.1)


try:
    wait_for("drop")
    time.sleep(2)
    before = u.GetForegroundWindow()
    menu(1)
    box = wintypes.HWND(wait_for("typing")[0])
    time.sleep(0.4)
    for c in sys.argv[4]:
        u.PostMessageW(box, 0x0102, ord(c), 0)
    time.sleep(0.3)
    snap("t1-typed", "typing")
    u.PostMessageW(box, 0x0100, 0x0D, 0)
    u.PostMessageW(box, 0x0101, 0x0D, 0)
    time.sleep(0.5)
    snap("t2-sent", "message")
    print("the keyboard went back:", u.GetForegroundWindow() == before)
    time.sleep(float(sys.argv[3]))
    snap("t3-answer", "message")
    menu(4)
    print("exit", p.wait(8))
finally:
    if p.poll() is None:
        p.kill()
