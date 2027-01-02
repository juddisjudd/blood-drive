#ifndef AppVersion
  #define AppVersion "0.0.5"
#endif
#ifndef StageDir
  #define StageDir "..\dist\stage"
#endif
#ifndef OutputDir
  #define OutputDir "..\dist"
#endif

[Setup]
AppId={{8E9B7D4C-4B6A-4F8B-9F2E-7C5A1E3D2A01}
AppName=Blood Drive
AppVersion={#AppVersion}
AppVerName=Blood Drive {#AppVersion}
AppPublisher=Blood Drive
AppPublisherURL=https://github.com/juddisjudd/blood-drive
AppSupportURL=https://github.com/juddisjudd/blood-drive/issues
AppUpdatesURL=https://github.com/juddisjudd/blood-drive/releases
DefaultDirName={autopf}\Blood Drive
DefaultGroupName=Blood Drive
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=blood-drive-setup-x64
SetupIconFile=..\assets\blood-drive.ico
UninstallDisplayIcon={app}\blood-drive-talk.exe
UninstallDisplayName=Blood Drive
LicenseFile=..\LICENSE
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=force
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
Name: "startup"; Description: "Start Blood Drive when Windows starts"; GroupDescription: "Startup:"; Flags: unchecked

[Files]
Source: "{#StageDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Blood Drive"; Filename: "{app}\blood-drive-talk.exe"
Name: "{group}\Download Speech Recognizer"; Filename: "{app}\get-speech.cmd"
Name: "{group}\Uninstall Blood Drive"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Blood Drive"; Filename: "{app}\blood-drive-talk.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Blood Drive"; ValueData: """{app}\blood-drive-talk.exe"" --in-tray"; Flags: uninsdeletevalue; Tasks: startup

[Run]
Filename: "{app}\get-speech.cmd"; Parameters: "/nopause"; Description: "Download speech recognizer (~730 MB)"; Flags: postinstall skipifsilent; Check: SpeechModelMissing
Filename: "{app}\blood-drive-talk.exe"; Description: "Launch Blood Drive"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\.update"
Type: filesandordirs; Name: "{app}\models"

[Code]
function SpeechModelMissing: Boolean;
begin
  Result := not FileExists(ExpandConstant('{app}\models\parakeet-unified-en-0.6b-Q8_0.gguf'));
end;
