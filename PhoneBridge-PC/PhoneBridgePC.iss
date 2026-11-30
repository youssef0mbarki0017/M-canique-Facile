[Setup]
AppId={{B6A6A1C4-5A4C-4B8C-8B5B-123456789000}
AppName=PhoneBridge PC
AppVersion=1.0.0
AppPublisher=PhoneBridge
DefaultDirName={autopf}\PhoneBridge PC
DefaultGroupName=PhoneBridge PC
OutputDir=.
OutputBaseFilename=PhoneBridge-PC-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
MinVersion=10.0
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\PhoneBridgePC.exe

[Files]
Source: "dist\PhoneBridgePC\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\PhoneBridge PC"; Filename: "{app}\PhoneBridgePC.exe"
Name: "{autodesktop}\PhoneBridge PC"; Filename: "{app}\PhoneBridgePC.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Run]
Filename: "{app}\PhoneBridgePC.exe"; Description: "Launch PhoneBridge PC"; Flags: postinstall nowait skipifsilent
