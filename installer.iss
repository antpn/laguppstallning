; Inno Setup-script for Laguppställning.
; Built by:  python build.py --installer
; (or directly by: iscc /DMyAppVersion=1.0.0 installer.iss)
; The file is saved with UTF-8 encoding with BOM to enable å, ä och ö.

#ifndef MyAppVersion
  #define MyAppVersion "dev"
#endif
#define MyAppName "Laguppställning"
#define MyAppExe "Laguppstallning.exe"

[Setup]
; Never change AppId. It makes sure that a new version is installed over
; a old one, insted of next to it.
AppId={{F44EB880-DD2B-46BA-964B-C4687949ADF2}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
;AppPublisher=Name
DefaultDirName={autopf}\Laguppstallning
DisableProgramGroupPage=yes
; Intall per user as standard, without admin rights.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=dist
OutputBaseFilename=Laguppstallning-{#MyAppVersion}-setup
SetupIconFile=resources\icon.ico
UninstallDisplayIcon={app}\{#MyAppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
#if FileExists(CompilerPath + "Languages\Swedish.isl")
Name: "swedish"; MessagesFile: "compiler:Languages\Swedish.isl"
#else
Name: "english"; MessagesFile: "compiler:Default.isl"
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; Clean up old libraries
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\Laguppstallning\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExe}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent
