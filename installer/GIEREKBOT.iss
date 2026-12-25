#define MyAppName "GIEREKBOT"
#define MyAppVersion "2.0.0"
#define MyAppPublisher "GIEREKBOT"
#define MyAppExeName "GIEREKBOT.exe"

[Setup]
AppId={{B1A56C90-5BA9-47B9-A07B-1C3A6BFE6A20}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\GIEREKBOT
DefaultGroupName=GIEREKBOT
OutputDir=..\dist
OutputBaseFilename=GIEREKBOT_SETUP
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupLogging=yes

[Tasks]
Name: "desktopicon"; Description: "Utwórz skrót na pulpicie"; GroupDescription: "Dodatkowe skróty:"
Name: "autostart"; Description: "Uruchamiaj GIEREKBOT po zalogowaniu do Windows"; GroupDescription: "Opcje uruchamiania:"

[Files]
Source: "..\dist\GIEREKBOT\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\GIEREKBOT"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{autodesktop}\GIEREKBOT"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{userstartup}\GIEREKBOT"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: autostart

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Uruchom GIEREKBOT"; Flags: postinstall nowait skipifsilent
