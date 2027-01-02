<div align="center">

<img src="assets/logo.png" width="88" alt="">

# Blood Drive

**Talk to your PC. It takes the wheel.**

[Download](https://github.com/juddisjudd/blood-drive/releases/latest) &nbsp; [Guide](docs/guide.md) &nbsp; [Build it](docs/build.md) &nbsp; [Support](https://ko-fi.com/ohitsjudd)

<a href="docs/blood-drive.mp4"><img src="docs/blood-drive.webp" width="820" alt="Blood Drive draws a red sports car in Paint, adds a sunset and birds, circles a post on X, and turns on dark mode in Windows Settings"></a>

<sub><a href="docs/blood-drive.mp4">Watch with sound</a></sub>

</div>

Blood Drive is a desktop assistant for Windows. Say what you want, and it looks at your screen, clicks and types for you.
It runs on Claude Code, Antigravity, OpenCode, or a local OpenAI-compatible server (Ollama, llama.cpp, vLLM, LM Studio).

- **Just keep talking.** Say "Hey Blood Drive" once, then add to the job, change it, or say "undo that".
- **Quick things are instant.** "Scroll down", "go back" and "open Spotify" run on your PC, without the AI.
- **Walk away.** Say "tell me when the download is done", and it speaks up when it is.
- **It remembers.** Tell it once: "In Outlook, never send, only draft." Read and delete its notes in the settings.
- **Talk or type.** Your speech is turned into text on your PC. Sound never leaves it.
- **See what it does.** The pointer turns red while Blood Drive uses your PC. Say "stop" or press a key, and it stops.
- **Stay in charge.** It asks before it sends, buys or deletes something, and it never types into password fields.
- **Share the mouse.** While you use the mouse, it presses buttons without it.
- **Get shown around.** Ask where something is, and it circles it on your screen.
- **Hear the answer.** Pick a Windows voice, or one of ten natural voices that run on your PC.

> [!WARNING]
> Early release. Your assistant's provider sees your screen, so close anything private.

## Install

You need 64-bit Windows and either a local model server (Ollama, llama.cpp, vLLM, LM Studio) or one of [Claude Code](https://claude.com/claude-code), Antigravity or [OpenCode](https://opencode.ai), signed in.

1. Run `blood-drive-setup-x64.exe` from the [latest release](https://github.com/juddisjudd/blood-drive/releases/latest) (or unpack the portable `blood-drive-windows-x64.zip` and run `get-speech.cmd`).
2. Let the installer download the speech recognizer (~730 MB) and launch Blood Drive.

Windows may warn about an unknown publisher, because the programs are not signed yet.

## Use it

| Do this | To |
|---|---|
| Hold **right Ctrl** (configurable) | Talk. Let go to send |
| Press **Ctrl+Alt+Space** | Type a request from anywhere |
| Say **"Hey Blood Drive"** | Start a hands-free conversation. Turn this on in the settings |
| Say **"Stop"** or **"That's all"** | Stop the job, or end the conversation |
| Click the red drop | Talk hands free. Click again to send, or to stop a job |
| Right-click the drop | Type, open the settings, or quit |
| Press **Esc** twice | Stop the assistant |

The [guide](docs/guide.md) covers settings, safety and privacy in full.

## Use it from Claude Code

Give any Claude Code session the same eyes and hands:

```sh
claude mcp add blood-drive -- C:\path\to\blood-drive.exe
```

## About

Written in [Blood](https://blood-lang.org/). [MIT licensed](LICENSE), with [notices](NOTICES.md) for the parts by others.
If it helps you, you can [support the project on Ko-fi](https://ko-fi.com/ohitsjudd).
