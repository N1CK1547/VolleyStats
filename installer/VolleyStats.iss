#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{8F24C853-9D48-4E02-9A83-6B420A67D3B9}
AppName=VolleyStats
AppVersion={#AppVersion}
AppPublisher=VolleyStats contributors
AppPublisherURL=https://github.com/N1CK1547/VolleyStats
DefaultDirName={localappdata}\Programs\VolleyStats
DefaultGroupName=VolleyStats
PrivilegesRequired=lowest
OutputDir=..\build\installer\output
OutputBaseFilename=VolleyStats-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\VolleyStats.exe
LicenseFile=..\LICENSE
InfoBeforeFile=InstallerInfo.txt

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "ffmpeg"; Description: "Install FFmpeg using winget (requires internet)"; Flags: unchecked; Check: HasWinget

[Files]
Source: "..\build\installer\dist\VolleyStats\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\build\installer\notices\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}\licenses"; Flags: ignoreversion
Source: "..\video_assets\HLS-LICENSE.txt"; DestDir: "{app}\licenses"; Flags: ignoreversion

[Icons]
Name: "{group}\VolleyStats"; Filename: "{app}\VolleyStats.exe"
Name: "{group}\Uninstall VolleyStats"; Filename: "{uninstallexe}"
Name: "{autodesktop}\VolleyStats"; Filename: "{app}\VolleyStats.exe"; Tasks: desktopicon

[Run]
Filename: "{localappdata}\Microsoft\WindowsApps\winget.exe"; Parameters: "install --id Gyan.FFmpeg.Essentials --exact --accept-package-agreements --accept-source-agreements"; Tasks: ffmpeg; Flags: runasoriginaluser
Filename: "{app}\VolleyStats.exe"; Description: "{cm:LaunchProgram,VolleyStats}"; Flags: nowait postinstall skipifsilent

[Code]
function HasWinget: Boolean;
begin
  Result := FileExists(ExpandConstant('{localappdata}\Microsoft\WindowsApps\winget.exe'));
end;
