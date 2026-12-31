; Inno Setup 7 ou 6 : PoE2-Craft-Installation.exe
; Double-clic, installation locale, raccourci bureau + menu Demarrer.
#define MyAppName "PoE2 Craft"
#define MyAppVersion "MK23"
#define MyAppExeName "PoE2-Craft.exe"
[Setup]
AppId={{8F3A2B6E-4C1D-4E7A-9B2F-5D6C7A8E9F01}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\PoE2 Craft
DefaultGroupName=PoE2 Craft
OutputDir=sortie
OutputBaseFilename=PoE2-Craft-Installation
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
[Tasks]
Name: "desktopicon"; Description: "Raccourci sur le bureau"; GroupDescription: "Raccourcis :"
[Files]
Source: "dist\PoE2-Craft\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{group}\PoE2 Craft"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Overlay PoE2"; Filename: "{app}\OverlayPoE2.exe"
Name: "{autodesktop}\PoE2 Craft"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Lancer PoE2 Craft"; Flags: nowait postinstall skipifsilent
