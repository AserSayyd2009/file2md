#define MyAppName "File2MD"
#define MyAppVersion "2.0.0"

[Setup]
AppId={{4F5687C0-B7D1-4C80-94F2-2D3170264BA0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=File2MD
DefaultDirName={localappdata}\Programs\File2MD
DefaultGroupName=File2MD
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64
SetupIconFile=dist\File2MD\_internal\assets\File-to-Markdown-Conversion-Icon.ico
OutputDir=dist
OutputBaseFilename=File2MD-2.0.0-Setup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
Uninstallable=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\File2MD\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\File2MD"; Filename: "{app}\File2MD.exe"
Name: "{autodesktop}\File2MD"; Filename: "{app}\File2MD.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\File2MD.exe"; Description: "Launch File2MD"; Flags: postinstall nowait skipifsilent
