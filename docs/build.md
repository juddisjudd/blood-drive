# Build Blood Drive

You need uv, Visual Studio's C++ tools and Clang. Run these in Git Bash:

1. `scripts/get-toolchain.sh` gets the pinned Blood compiler.
2. `scripts/get-voice.sh` gets the speech engine and the recognizer.
3. `scripts/build.sh` makes both programs in `build`.
4. `build/blood-drive-talk.exe doctor` checks your PC.

## Tests

- `.toolchain/bin/blood.exe test` checks the rules, the drop, the settings, the assistants and the approval card.
- `uv run --with pillow live/live_test.py` drives a private test window. It moves your mouse for about 20 seconds.
- `live/talk_test.py` types one question into the real app and saves pictures of the answer. Its first lines show how to run it.

## Make a release

1. Change the version in `paint/version.blood` and `drive/package.blood`, and commit.
2. Tag that commit with the same version, such as `v0.0.1`, and push the tag.

GitHub Actions then builds, tests and packages it, and publishes the release. It stops if the tag and the version differ.

The release notes write themselves from the commits since the last tag. Each subject becomes a heading, and each sentence under it
a bullet. Subjects that begin with "Fix" go under Fixed. Commits that only touch docs, tests, scripts, the film or workflows are left out.
To see the notes first, tag the commit and run `uv run --no-project scripts/release-notes.py v1.2.3` before you push the tag.

## The film

`film/blood_drive.blood` draws the video in the README as a 3D scene. `film/screens.py` draws the windows in it and `film/sound.py` makes the music,
so no real desktop was recorded.
The voices are Blood Drive's own natural voice. To render it again, set up [Bloodshot](https://github.com/anomalyco/bloodshot), uv and ffmpeg, and run
`film/render.sh PATH_TO_BLOODSHOT`.
