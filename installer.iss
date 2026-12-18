#ifndef AppVer
  #define AppVer "0.7.0"
#endif

[Setup]
AppId={{B7C2D1E4-5A3F-4C8B-9E21-7D4F6A1B2C30}
AppName=Synora Pro
AppVersion={#AppVer}
AppPublisher=B-Mix
DefaultDirName={autopf}\Synora Pro
DefaultGroupName=Synora Pro
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=Synora-Pro-Setup
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\Synora Pro.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Files]
Source: "dist\Synora Pro\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Synora Pro"; Filename: "{app}\Synora Pro.exe"
Name: "{autodesktop}\Synora Pro"; Filename: "{app}\Synora Pro.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Synora Pro.exe"; Description: "Abrir Synora Pro"; Flags: nowait postinstall skipifsilent
