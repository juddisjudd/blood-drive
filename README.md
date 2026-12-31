<div align="center">

<img src="assets/logo.png" width="88" alt="">

# Blood Drive

**Talk to your PC. It takes the wheel.**

[Download](https://github.com/juddisjudd/blood-drive/releases/latest) &nbsp; [Guide](docs/guide.md) &nbsp; [Build it](docs/build.md) &nbsp; [Support](https://ko-fi.com/ohitsjudd)

<a href="docs/blood-drive.mp4"><img src="docs/blood-drive.webp" width="820" alt="A night drive down a red road, past screens where Blood Drive turns on dark mode, points out a setting, and asks before it sends an email"></a>

<sub>An illustration, drawn in code. Real tasks take longer. <a href="docs/blood-drive.mp4">Watch it with sound.</a></sub>

</div>

Blood Drive is a desktop assistant for Windows. Hold a key, say what you want, and it looks at your screen, clicks and types for you.
It runs on Claude Code, Antigravity or OpenCode, through the login you already have.

- **Talk or type.** Your speech is turned into text on your PC. Sound never leaves it.
- **See what it does.** The pointer turns red while Blood Drive uses your PC. Touch the mouse and it stops.
- **Stay in charge.** It asks before it sends, buys or deletes something, and it never types into password fields.
- **Get shown around.** Ask where something is, and it circles it on your screen.
- **Hear the answer.** Pick a Windows voice, or one of ten natural voices that run on your PC.

> [!WARNING]
> This is an early release. Close private windows first: the assistant's company receives pictures of your screen when it looks.

## Install

You need 64-bit Windows and one of [Claude Code](https://claude.com/claude-code), Antigravity or [OpenCode](https://opencode.ai), signed in.

1. Download `blood-drive-windows-x64.zip` from the [latest release](https://github.com/juddisjudd/blood-drive/releases/latest) and unpack it.
2. Run `get-speech.cmd` once. It downloads the speech recognizer, about 730 MB.
3. Start `blood-drive-talk.exe`.

Windows may warn about an unknown publisher, because the programs are not signed yet.

## Use it

| Do this | To |
|---|---|
| Hold **right Ctrl** | Talk. Let go to send |
| Click the red drop | Talk hands free. Click again to stop |
| Right-click the drop | Type, open the settings, or quit |
| Press **Esc** twice | Stop the assistant |

You can also turn on "Hey Blood Drive" in the settings. The [guide](docs/guide.md) covers settings, safety and privacy in full.

## Use it from Claude Code

Give any Claude Code session the same eyes and hands:

```sh
claude mcp add blood-drive -- C:\path\to\blood-drive.exe
```

## About

Written in [Blood](https://blood-lang.org/). [MIT licensed](LICENSE), with [notices](NOTICES.md) for the parts by others.
If it helps you, you can [support the project on Ko-fi](https://ko-fi.com/ohitsjudd).
