"""Drives the built blood-drive.exe against its own test window. Run: uv run --with pillow live/live_test.py"""
import base64, ctypes, io, json, os, re, subprocess, sys, tempfile, threading, time
from ctypes import wintypes
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EXE = ROOT / "build" / "blood-drive.exe"
CSC = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
user32 = ctypes.WinDLL("user32")
user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
user32.FindWindowW.restype = wintypes.HWND
TYPED = "h\u00e9llo \u6f22 \U0001f600 ok"
results = []


class Server:
    def __init__(self, *args):
        self.p = subprocess.Popen([EXE, *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
        self.n = 0
        self.info = self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "live", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, message):
        self.p.stdin.write(json.dumps(message) + "\n")
        self.p.stdin.flush()

    def ask(self, method, params):
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        while True:
            reply = json.loads(self.p.stdout.readline())
            if reply.get("id") == self.n:
                return reply["result"]

    def call(self, tool, **args):
        r = self.ask("tools/call", {"name": tool, "arguments": args})
        text = "\n".join(c["text"] for c in r["content"] if c["type"] == "text")
        pictures = [base64.b64decode(c["data"]) for c in r["content"] if c["type"] == "image"]
        return text, pictures, r.get("isError", False)

    def view(self, **args):
        text, pictures, error = self.call("look", **args)
        assert not error, text
        return int(re.search(r"View (\d+)", text)[1]), text, pictures[0]

    def close(self):
        self.p.stdin.close()
        self.p.wait(5)


def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"\n      {detail}"), flush=True)


def spots(text):
    return {m[3]: (int(m[1]), int(m[2])) for m in re.finditer(r'^(\d+),(\d+) [a-z ]+ "(.*?)"', text, re.M)}


def answer_card(x, seen):
    """Presses a button on the approval card by its place, without moving the mouse."""
    for _ in range(100):
        card = user32.FindWindowW(None, "Blood Drive approval")
        if card and user32.IsWindowVisible(wintypes.HWND(card)):
            seen.append(True)
            for wait in (0.1, 0.8):
                time.sleep(wait)
                for message, keys in ((0x0200, 0), (0x0201, 1), (0x0202, 0)):
                    user32.PostMessageW(wintypes.HWND(card), message, keys, 168 << 16 | x)
                    time.sleep(0.04)
                if wait == 0.1:
                    seen.append(bool(user32.IsWindowVisible(wintypes.HWND(card))))
            return
        time.sleep(0.05)


def reds(jpeg):
    return sum(r > 190 and g < 60 and b < 80 for r, g, b in Image.open(io.BytesIO(jpeg)).convert("RGB").get_flattened_data())


def main(tmp):
    state_file, hidden_file = tmp / "state.txt", tmp / "hidden.txt"
    for name in ("TestWindow.exe", "KeePass.exe"):
        subprocess.run([CSC, "/nologo", "/target:winexe", f"/out:{tmp / name}", ROOT / "live/TestWindow.cs"], check=True)
    windows = [subprocess.Popen([tmp / "TestWindow.exe", state_file, "Blood Drive test window", "300"])]
    s = Server()
    try:
        time.sleep(1.2)
        state = lambda: state_file.read_text().split("\n")
        tools = [t["name"] for t in s.ask("tools/list", {})["tools"]]
        check("the five tools are listed", sorted(tools) == ["act", "controls", "look", "mark", "status"], tools)

        view, text, picture = s.view()
        check("look returns a JPEG", picture[:2] == b"\xff\xd8" and len(picture) > 5000, text)
        status = s.call("status")[0]
        window = int(re.search(r"(\d+) TestWindow\.exe", status)[1])
        text, _, error = s.call("act", view=view, steps=[{"action": "focus", "window": window}])
        check("focus brings the test window forward", not error and "TestWindow.exe" in text.split("Front window")[1], text)

        view = s.view()[0]
        found = spots(s.call("controls", view=view)[0])
        check("controls finds every button and text box", {"Count", "Delete", "Notes", "Secret"} <= set(found), found)
        at = lambda name: dict(zip("xy", found[name]))

        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("click presses the button", state()[0] == "1" and not error, text)
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("an old view is refused", error and "old" in text and state()[0] == "1", text)

        view = s.view()[0]
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Notes")}, {"action": "type", "text": TYPED}])
        typed = base64.b64decode(state()[2]).decode()
        check("typing keeps accents, Chinese and emoji", typed == TYPED and not error, f"{typed!r} {text}")
        view = s.view()[0]
        text, _, error = s.call("act", view=view, steps=[{"action": "key", "keys": "ctrl+a"}, {"action": "key", "keys": "delete"}])
        check("key chords work", state()[2] == "" and not error, text)

        view = s.view()[0]
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Secret")}, {"action": "type", "text": "abc"}])
        check("typing into a password field is refused", error and "password" in text and state()[3] == "0", text)

        for button, wanted, name in ((258, "0", "Don't allow blocks a Delete button"), (380, "1", "Allow once allows it")):
            view, seen = s.view()[0], []
            t = threading.Thread(target=answer_card, args=(button, seen))
            t.start()
            text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Delete")}])
            t.join()
            if button == 380:
                check("the card ignores a click that comes too early", seen[1:] == [True], seen)
            check(name, bool(seen) and state()[1] == wanted and error == (button == 258), text)

        view = s.view()[0]
        x, y = found["Notes"]
        area = {"x": max(x - 55, 0), "y": max(y - 25, 0), "w": 235, "h": 110}
        text, _, error = s.call("mark", view=view, marks=[{"shape": "box", **area, "text": "Write here"}], seconds=20)
        time.sleep(0.8)
        glass = user32.FindWindowW(None, "Blood Drive drawing")
        shown = bool(glass) and bool(user32.IsWindowVisible(wintypes.HWND(glass)))
        check("mark draws on the screen", not error and shown, text)
        _, _, picture = s.view(zoom={"view": view, **area})
        check("Claude's pictures leave the drawing out", reds(picture) < 20, reds(picture))
        view = s.view()[0]
        began = time.monotonic()
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Notes")}])
        took = time.monotonic() - began
        check("a click goes through the drawing", not error, text)
        print(f"      one click and its new picture took {took * 1000:.0f} ms")

        view = s.view()[0]
        hwnd = wintypes.HWND(window)
        user32.SetWindowPos(hwnd, None, 1100, 700, 0, 0, 0x0015)
        time.sleep(0.4)
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("a click is refused after the screen changed", error and "changed" in text and state()[0] == "1", text)
        user32.SetWindowPos(hwnd, None, 300, 300, 0, 0, 0x0015)
        time.sleep(0.4)

        view = s.view()[0]
        t = threading.Timer(1.5, lambda: user32.mouse_event(1, 3, 0, 0, 0))
        t.start()
        text, _, error = s.call("act", view=view, steps=[{"action": "wait", "ms": 3000}, {"action": "click", **at("Count")}])
        check("moving the mouse stops everything", error and "person" in text and state()[0] == "1", text)

        time.sleep(0.6)
        view = s.view()[0]
        x, y = found["Notes"]
        _, text, picture = s.view(zoom={"view": view, "x": max(x - 55, 0), "y": max(y - 25, 0), "w": 235, "h": 110})
        (ROOT / "build" / "zoom.jpg").write_bytes(picture)
        check("zoom returns a sharper picture", "View" in text, text)

        windows.append(subprocess.Popen([tmp / "KeePass.exe", hidden_file, "Vault", "900"]))
        time.sleep(1.2)
        text = s.view()[1]
        check("a password manager is painted black", "painted black" in text, text)
        check("its title is hidden", "Vault" not in s.call("status")[0])

        quiet = Server("--mode", "look")
        view = quiet.view()[0]
        text, _, error = quiet.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("look mode never sends input", error and "look mode" in text and state()[0] == "1", text)
        quiet.close()
    finally:
        s.close()
        for w in windows:
            w.kill()
            w.wait()


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    main(Path(tmp))
print(f"{sum(results)} of {len(results)} live checks passed")
sys.exit(0 if results and all(results) else 1)
