#define AppName "Music Manager"
#define AppVersion "2.0.0"
[Setup]
AppId={{BA4A82E3-9A2B-44E9-A51C-3AC9F47250ED}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={autopf}\Music Manager
DefaultGroupName=Music Manager
OutputDir=..\..\dist
OutputBaseFilename=MusicManager-Setup-windows-x64
SetupIconFile=..\..\desktop\assets\music-manager.ico
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
[Files]
Source: "..\..\dist\MusicManager\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{autoprograms}\Music Manager"; Filename: "{app}\MusicManager.exe"
Name: "{autodesktop}\Music Manager"; Filename: "{app}\MusicManager.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci Bureau"; Flags: unchecked
[Run]
Filename: "{app}\MusicManager.exe"; Description: "Démarrer Music Manager"; Flags: nowait postinstall skipifsilent
