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
    def __init__(self, home, *args):
        self.p = subprocess.Popen([EXE, "--home", home, *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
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
    home = tmp / "home"
    home.mkdir()
    s = Server(home)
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

        nudge = lambda: user32.mouse_event(1, 3, 0, 0, 0)
        where = lambda: (user32.GetCursorPos(ctypes.byref(spot)), (spot.x, spot.y))[1]
        spot = wintypes.POINT()
        user32.SetCursorPos(1000, 900)
        time.sleep(0.6)
        view = s.view()[0]
        threading.Timer(0.6, nudge).start()
        text, _, error = s.call("act", view=view, steps=[{"action": "wait", "ms": 1500}, {"action": "click", **at("Count")}])
        until = time.monotonic() + 1
        while state()[0] != "2" and time.monotonic() < until:
            time.sleep(0.05)
        check("a person can use the mouse while a button is pressed", not error and "without the mouse" in text and state()[0] == "2" and where()[0] > 990, (text, state(), where()))
        view = s.view()[0]
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("a second click in the same place is a real one", not error and "without the mouse" not in text and state()[0] == "3", text)
        check("the mouse goes back to the person", where()[0] > 990 and where()[1] > 890, where())
        view = s.view()[0]
        nudge()
        began = time.monotonic()
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Ask")}])
        took = time.monotonic() - began
        check("a button that opens a question does not block", not error and state()[5] == "1" and took < 4, (text, took))
        question = user32.FindWindowW(None, "Blood Drive test question")
        user32.PostMessageW(wintypes.HWND(question), 0x0010, 0, 0)
        time.sleep(0.6)
        s.call("act", view=s.view()[0], steps=[{"action": "focus", "window": window}])
        view = s.view()[0]
        gap = found["Ask"][0] - found["Delete"][0]
        blank = {"x": found["Ask"][0] + gap * 3 // 4, "y": found["Ask"][1]}
        threading.Timer(1.0, lambda: [(nudge(), time.sleep(0.02)) for _ in range(20)]).start()
        text, _, error = s.call("act", view=view, steps=[{"action": "drag", **blank, "to_x": blank["x"] + 5, "to_y": blank["y"] + 3}] * 12)
        check("taking the mouse during a drag stops it", error and "took the mouse" in text, text)
        time.sleep(0.6)
        view = s.view()[0]
        threading.Timer(1.2, lambda: (user32.keybd_event(0x7C, 0, 0, 0), user32.keybd_event(0x7C, 0, 2, 0))).start()
        text, _, error = s.call("act", view=view, steps=[{"action": "wait", "ms": 3000}, {"action": "click", **at("Count")}])
        check("the keyboard stops everything", error and "keyboard" in text and state()[0] == "3", text)

        time.sleep(0.6)
        s.call("act", view=s.view()[0], steps=[{"action": "focus", "window": window}])
        quick = lambda *words: subprocess.run([EXE, "--home", home, "quick", *words]).returncode
        user32.SetCursorPos(1000, 900)
        began = time.monotonic()
        code = quick("scroll-down")
        took = time.monotonic() - began
        user32.SetCursorPos(1000, 900)
        check("the quick commands that do not fit are handed back", quick("new-tab") == 3 and quick("back") == 3 and quick("open", "No Such App") == 3 and quick("nonsense") == 3)
        x, y = found["Lines"]
        view = s.view()[0]
        s.call("act", view=view, steps=[{"action": "move", "x": x, "y": y + 12}])
        time.sleep(0.6)
        line = int(state()[4])
        code = code or quick("scroll-down")
        time.sleep(0.4)
        check("quick scroll moves the list", code == 0 and int(state()[4]) > line, (code, line, state()))
        print(f"      quick scroll took {took * 1000:.0f} ms")
        time.sleep(0.6)
        view = s.view()[0]
        x, y = found["Notes"]
        _, text, picture = s.view(zoom={"view": view, "x": max(x - 55, 0), "y": max(y - 25, 0), "w": 235, "h": 110})
        (ROOT / "build" / "zoom.jpg").write_bytes(picture)
        check("zoom returns a sharper picture", "View" in text, text)

        corner = wintypes.RECT()
        user32.GetWindowRect(wintypes.HWND(window), ctypes.byref(corner))
        whole = [corner.left, corner.top, corner.right, corner.bottom]
        (home / "settings.json").write_text(json.dumps({"private_areas": [whole], "activity_log": True}))
        view, text, picture = s.view()
        size = Image.open(io.BytesIO(picture)).size
        scale = user32.GetSystemMetrics(0) / size[0]
        dark = Image.open(io.BytesIO(picture)).convert("L").crop([int(n / scale) + d for n, d in zip(whole, (4, 4, -4, -4))])
        check("a private area is black", dark.getextrema()[1] < 30 and "private" in text, (dark.getextrema(), text))
        check("the controls in it are not listed", not {"Count", "Notes"} & set(spots(s.call("controls", view=view)[0])))
        check("the title of a private window is hidden", "Blood Drive test window" not in s.call("status")[0] + text)
        before = state()
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("a private area cannot be clicked", error and "private" in text and state()[0] == before[0], text)
        text, _, error = s.call("act", view=s.view()[0], steps=[{"action": "type", "text": "hello"}])
        check("a private text box cannot be typed into", error and state()[2] == before[2], text)
        (home / "settings.json").write_text("{")
        text, pictures, error = s.call("look")
        check("damaged settings stop the pictures", error and not pictures, text)
        (home / "settings.json").write_text(json.dumps({"activity_log": True}))
        view = s.view()[0]
        text, _, error = s.call("act", view=view, steps=[{"action": "click", **at("Notes")}, {"action": "type", "text": "my diary"}])
        log = (home / "activity.txt").read_text(encoding="utf-8")
        check("the log lists steps without the typed text", not error and "took a picture" in log and "type 8 characters" in log and "diary" not in log, log)
        (home / "settings.json").unlink()

        windows.append(subprocess.Popen([tmp / "KeePass.exe", hidden_file, "Vault", "900"]))
        time.sleep(1.2)
        text = s.view()[1]
        check("a password manager is painted black", "painted black" in text, text)
        check("its title is hidden", "Vault" not in s.call("status")[0])

        import tkinter
        tray = tkinter.Tk()
        tray.title("Blood Drive tray")
        tray.withdraw()
        tray.update()
        shelf = user32.FindWindowW(None, "Blood Drive tray")
        user32.GetPropW.restype = ctypes.c_size_t
        seen = lambda: user32.GetPropW(wintypes.HWND(shelf), "BloodDriveSeen")
        helper = Server(home, "--app")
        check("the app gets a sixth tool", "watch" in [t["name"] for t in helper.ask("tools/list", {})["tools"]])
        helper.view()
        text, _, error = helper.call("watch", window=window)
        time.sleep(0.5)
        check("a watch starts", not error and user32.GetPropW(wintypes.HWND(shelf), "BloodDriveWatch") == 1, text)
        cover = subprocess.Popen([tmp / "TestWindow.exe", tmp / "cover.txt", "Cover", "300"])
        windows.append(cover)
        time.sleep(7)
        check("covering a watched window is not a change", seen() == 0, seen())
        (tmp / "state.txt.done").write_text("x")
        until = time.monotonic() + 20
        while seen() == 0 and time.monotonic() < until:
            time.sleep(0.2)
        check("a change in a covered window calls back", seen() == 1, seen())
        text, pictures, error = helper.call("look", watched=True)
        r, g, b = Image.open(io.BytesIO(pictures[0])).convert("RGB").getpixel((250, 60))
        check("the covered window can be seen", not error and g > r + 40, (text, r, g, b))
        windows[0].kill()
        until = time.monotonic() + 6
        while seen() == 1 and time.monotonic() < until:
            time.sleep(0.2)
        text = helper.call("look", watched=True)[0]
        check("closing the window ends the watch", seen() == 2 and "closed" in text, text)
        helper.close()
        tray.destroy()

        quiet = Server(home, "--mode", "look")
        view = quiet.view()[0]
        text, _, error = quiet.call("act", view=view, steps=[{"action": "click", **at("Count")}])
        check("look mode never sends input", error and "look mode" in text, text)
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
