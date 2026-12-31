# Notices

`scripts/get-voice.sh` downloads these. They are not part of this repository.

- **transcribe.cpp**, prebuilt for Windows by the [Hex](https://github.com/anomalyco/hex) project. MIT License. It is linked into `blood-drive-talk.exe`.
- **Parakeet Unified English 0.6B** by NVIDIA, converted to GGUF by handy-computer.
  [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).

The choice of speech engine and model follows Hex, by Christopher Langton. MIT License. No Hex source code is included.
Ideas for the server came from DeskDive, opensky and freefall.

The settings window downloads these when you ask for the natural voice. They are not part of this repository.

- **Phonon 31M English** by Gradium. Apache License 2.0.
- **Phonon voices** by Gradium. Apache License 2.0.
- **ptts 0.10.2**, the program that runs Phonon. MIT License or Apache License 2.0.

These are in `assets`:

- **Inter** by The Inter Project Authors. SIL Open Font License 1.1, in `assets/Inter-OFL.txt`.
- The Blood Drive logo, traced from the project owner's picture.

Release packages also contain these:

- **ggml**, inside transcribe.cpp. MIT License.
- The **Blood** runtime and its libraries. See `licenses/blood.txt` and `licenses/blood-third-party.md`.
- Microsoft's Visual C++ runtime files, unchanged.

The film's titles use **Bodoni Moda** by The Bodoni Moda Project Authors. SIL Open Font License 1.1, in `film/BodoniModa-OFL.txt`.
The film was made with [Bloodshot](https://github.com/anomalyco/bloodshot), MIT License. Its voices were made with Phonon.

The GitHub workflows follow ideas from [Switchblade](https://github.com/anomalyco/switchblade) and Hex.
