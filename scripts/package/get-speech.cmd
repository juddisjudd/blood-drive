@echo off
setlocal
cd /d "%~dp0"
set "NAME=parakeet-unified-en-0.6b-Q8_0.gguf"
set "SHA=4b50b6dd862bf6e346929aaf4f5eaacec003bfa3f56462d6c874b41ef2f38795"
set "URL=https://huggingface.co/handy-computer/parakeet-unified-en-0.6b-gguf/resolve/7e948f21b7bdbac698d3318db9d350f1096f3b6c/%NAME%"
if not exist models mkdir models
if exist "models\%NAME%" (
  echo The speech recognizer is already here.
  goto end
)
echo Downloading the speech recognizer, about 730 MB...
"%SystemRoot%\System32\curl.exe" -fL --retry 3 --proto =https -o "models\%NAME%.part" "%URL%"
if errorlevel 1 (
  echo The download failed. Check your connection and run this again.
  goto end
)
"%SystemRoot%\System32\certutil.exe" -hashfile "models\%NAME%.part" SHA256 | "%SystemRoot%\System32\findstr.exe" /i /x "%SHA%" >nul
if errorlevel 1 (
  del "models\%NAME%.part"
  echo The download was damaged. Run this again.
  goto end
)
move /y "models\%NAME%.part" "models\%NAME%" >nul
echo Ready. Start blood-drive-talk.exe. If it is already open, quit it first.
:end
pause
