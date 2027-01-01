# Blood Drive guide

## Use it

A red drop sits at the top of your main screen until you drag it somewhere else. What you say and what the assistant answers appear in a dark bubble under it,
which leaves once you have had time to read it.

| Do this | To |
|---|---|
| Hold right Ctrl (configurable in Settings) | Talk. Let go to send |
| Press Ctrl+Alt+Space | Type a request from anywhere |
| Say "Hey Blood Drive" | Talk hands free, if you turn it on in the settings. You can go on in one breath: "Hey Blood Drive, open my notes" |
| Keep talking | Go on without the phrase. After a hands-free request the drop keeps a red ring, and you can add to the job, change it or ask for the next thing, even while it works or speaks |
| Say "Scroll down", "Go back", "New tab", "Zoom in", "Volume up" or "Open Spotify" | Do it at once, without the assistant. See [Instant commands](#instant-commands) |
| Say "Tell me when the download is done" | Have a window watched. The drop has a small red dot until it is over. "Stop watching" ends it |
| Say "Remember that..." or "Forget that..." | Change the notes that the assistant keeps |
| Say "Stop" | Stop at once, in the middle of a step |
| Say "That's all" | End the conversation. 20 quiet seconds do the same |
| Click the drop | Talk hands free. A pause sends it. While the assistant works, a click stops it |
| Right-click the drop or the tray icon | Type a request, show or hide the drop, open the settings, or quit |
| Drag the drop | Move it, on any monitor. It stays there after a restart |
| Click the bubble | Dismiss it |
| Press Esc twice | Stop the assistant |
| Talk again | Interrupt with something new |
| Click the tray icon | Show or hide the drop. Right Ctrl and the wake phrase still work while it is hidden |

`demo` shows every state of the drop and the settings without the microphone or an assistant. `blood-drive.exe demo` shows
the drawings and the approval card. `--show-in-captures` lets screen recordings show the drop. `--home FOLDER` keeps the
settings and the voice in another folder.

## Instant commands

These run on your PC. Say only the command, with "please" or "a bit" if you like. A longer sentence goes to the assistant.

| Command | Works in |
|---|---|
| Scroll up or down, page up or down | Any window |
| Go back, go forward | Browsers and File Explorer |
| New tab, next tab, previous tab, reopen the tab | Browsers |
| Go to the top, go to the bottom | Browsers |
| Zoom in, zoom out, reset the zoom | Browsers |
| Volume up, volume down, mute, unmute | Everywhere |
| Play, pause, next track, previous track | Everywhere |
| Minimize, maximize, switch window | Everywhere |
| Open, and the exact name of an app in the Start menu | Everywhere |

When a command does not fit the window in front, the assistant gets it instead.

## Settings

- **Assistant and model.** Pick any installed assistant (`Claude`, `Antigravity`, `OpenCode`) or **Local** for any OpenAI-compatible server (Ollama, llama.cpp, vLLM, LM Studio) with 1-click server presets, a custom URL, and an optional API key. Enable **Smaller screenshots (1024 px)** for faster local and cloud turns.
- **Push-to-talk key, microphone, and GPU speech.** Pick the push-to-talk key (`Right Ctrl`, `Right Alt`, `F8`, `F9`, or `Pause`), select a specific Windows microphone, customize the wake phrase, or enable Vulkan GPU acceleration for speech recognition.
- **Safety mode.** Switch between `Look only`, `Guarded`, and `Strict` directly on the Privacy page.
- **Start with Windows.** Starts hidden in the tray at sign-in. This adds one entry for your user under the registry's `Run` key.
- **Let clicks pass through the drop.** Clicks on the drop and its bubble go to the app behind them. Use the tray icon for the menu.
- **Drop position.** Appears after you drag the drop. Reset puts it back at the top middle.
- **Listen for "Hey Blood Drive".** Off by default. You say the phrase three times, so Blood Drive learns how the recognizer
  writes it for your voice and how loud you are. It keeps that text and one number, not the sound. The speech recognizer that
  is already loaded does the checking, and only when someone speaks.
- **Keep listening during a conversation.** On by default. It starts with a hands-free request, never with right Ctrl.
- **Remember between conversations.** On by default. Blood Drive keeps up to 30 notes that you asked for, and your last 12 requests
  with short answers. The Memory page lists the notes. Remove one, or press Forget all twice to delete everything at once.
- **Private areas.** On the Privacy page, press Add area and drag over a part of the screen. The assistant sees it as black, and it
  cannot click or type there. The area belongs to the screen, so a window that you move out of it can be seen again. Up to 12 areas.
- **Keep an activity log.** Off by default. Blood Drive then writes each step, and each picture it took, to `activity.txt`. The log
  leaves out what was typed and the end of web addresses. Open or clear it on the Privacy page. The oldest half goes when it reaches 1 MB.
- **Read replies aloud.** On or off, with three speeds.
- **Windows or natural voice.** The natural voice is optional: ten Phonon voices, a 76 MB download from the settings window
  or `blood-drive-talk.exe get-voice`. It runs on the processor, on this PC. Every file is checked against a fixed SHA-256.
- **Check for updates.** Asks GitHub for a new release shortly after the start and then twice a day. Nothing is installed until
  you press Update. The download is checked against the SHA-256 that GitHub lists, and if a file cannot be replaced, all of them
  are put back.

Settings, memory, the activity log and the voice are in `%LOCALAPPDATA%\Blood Drive`. Delete that folder to remove them.

## Assistants

| Assistant | What Blood Drive lets it use |
|---|---|
| Claude | Only Blood Drive's tools |
| OpenCode | Only Blood Drive's tools. Its own tools are turned off for these sessions |
| Local | Direct MCP bridge to Blood Drive's tools over any OpenAI-compatible `/v1` server (Ollama, llama.cpp, vLLM, LM Studio). On localhost, nothing leaves this PC |
| Antigravity | Blood Drive's tools. Other requests for permission are refused |

Antigravity can read files on this PC without asking, and it has no setting that turns this off. Blood Drive cancels its turn
as soon as it reports such a read. The only files it may open are the pictures that Blood Drive took in the same conversation. A very fast read could still finish first. Pick Claude or OpenCode if that matters to you.

## Tools

| Tool | What it does |
|---|---|
| `look` | Takes a picture of one monitor, or zooms into the latest picture |
| `controls` | Lists the front window's buttons, links and text boxes with positions |
| `act` | Clicks, drags, draws curves, scrolls, types, presses keys, opens apps and web pages, switches windows. Up to 40 steps in one call |
| `mark` | Draws circles, boxes, arrows and notes to show you something |
| `status` | Lists monitors and windows |
| `watch` | Watches a window, also when others cover it, and calls the assistant when it changes. Only in the Blood Drive app |

## Safety

- The mouse pointer turns red while Blood Drive uses your PC. It turns back when you move the mouse, when the approval card
  waits for you, or 4 seconds after the last step.
- Pressing a key stops the current steps. So does moving the mouse while Blood Drive is using it.
- While you use the mouse for something else, Blood Drive presses buttons, links and tabs without it. Drawing, dragging and typing
  into another box still need the mouse. It then waits until you let go of yours, and puts the pointer back afterwards.
- An approval card appears before the assistant presses Delete, Send, Buy or a button with no name, presses Enter in a chat
  or mail app, or uses a terminal. It also appears before the assistant types an access key or a card number,
  or opens a web address that holds one. The card ignores clicks for its first 0.6 seconds.
- A click is refused if that part of the screen changed after the assistant looked.
- Password fields are never typed into. Known password managers are painted black and cannot be used.
- The assistant cannot see or press Blood Drive's own drop, bubble and card.

Choose a server mode with `--mode`: `look` (no input), `guarded` (the default) or `strict` (asks before every action except moving the pointer).

## Privacy

- Your voice is turned into text on this PC. Sound is never saved or sent. The microphone is open only while you talk,
  unless you turn on the wake phrase. Then it stays open, and what is said without the phrase is thrown away.
- During a conversation, everything the microphone hears is written down and sent to the assistant, also when you talk to
  someone else. The drop has a red ring for as long as that lasts. You can turn it off in the settings.
- The text, and a picture of the whole monitor when the assistant looks, go to the company behind
  the assistant and model you picked. Close anything private first.
- Notes and your last requests are in `memory.json` on this PC, as plain text. The notes go to the assistant you use. Earlier requests
  go only to the assistant that you said them to. You can turn this off.
- Private areas are painted black before a picture leaves your PC, also in a watched window. The names of buttons and text there are
  left out too. If the settings cannot be read, Blood Drive takes no pictures.
- While a window is watched, your PC compares pictures of it. The assistant gets a picture of it only when something changed.
- The check for updates tells GitHub your IP address, like any visit to a web page. You can turn it off.
- Replies are read aloud on this PC. Their text is not sent to a voice service.
- Antigravity and OpenCode keep these conversations in their own history.

## Limits

- A private area stays at the same place on the desktop. Check it after you change the resolution or move a monitor.
- Speech recognition and the natural voice are English only.
- Anyone who says the wake phrase can start Blood Drive, and so can a video. It does not check who is speaking.
- With loudspeakers, two-word remarks in the middle of a spoken reply can be missed. "Stop" is not.
- The assistant starts after you finish talking, not while you talk.
- A watch lasts 60 minutes unless you say otherwise, and 4 hours at most. Each look counts as a request to your assistant.
- A minimized window cannot be watched. The watch goes on when you open it again.
- The assistant sees separate pictures, not live video.
- Risky buttons are found by their English names. Chat apps and sites are found from a fixed list.
- If Blood Drive is stopped by force while the pointer is red, it stays red until Blood Drive starts again or you sign out.
- Blood Drive runs on Windows only.
- Another program on your PC could press the approval card.
- Input that arrives within a few milliseconds of Blood Drive's own can be missed. Keep moving the mouse, or press the key again.
- Apps running as administrator, UAC prompts and the lock screen are out of reach.
