; built by build_release.py, which passes AppVersion and AppFiles

[Setup]
AppId={{7B0E5C52-3E0B-4C55-9C0E-5B1D6B6C7A41}
AppName=Treasure Hunter
AppVersion={#AppVersion}
AppPublisher=Treasure Hunter
AppPublisherURL=https://github.com/Archaonpash22/Treasure_Hunter
DefaultDirName={localappdata}\Programs\Treasure Hunter
DefaultGroupName=Treasure Hunter
DisableProgramGroupPage=yes
; per user: needs no administrator rights
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputBaseFilename=TreasureHunter-Setup-{#AppVersion}
SetupIconFile=app.ico
UninstallDisplayIcon={app}\TreasureHunter.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; an update asks before it closes the installed app; other copies are not touched
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#AppFiles}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Treasure Hunter"; Filename: "{app}\TreasureHunter.exe"
Name: "{autodesktop}\Treasure Hunter"; Filename: "{app}\TreasureHunter.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TreasureHunter.exe"; Description: "{cm:LaunchProgram,Treasure Hunter}"; Flags: nowait postinstall skipifsilent
; after an update the app comes back if it was running
Filename: "{app}\TreasureHunter.exe"; Flags: nowait skipifnotsilent; Check: Relaunch

[Code]
function Relaunch: Boolean;
begin
  Result := ExpandConstant('{param:RELAUNCH|0}') = '1';
end;

// Started by the app itself (/UPDATE=1): wait until it has ended before its files are replaced.
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Exe: String;
  Lock: TFileStream;
  I: Integer;
begin
  Result := '';
  Exe := ExpandConstant('{app}\TreasureHunter.exe');
  if (ExpandConstant('{param:UPDATE|0}') <> '1') or not FileExists(Exe) then
    exit;
  for I := 1 to 60 do
  begin
    try
      Lock := TFileStream.Create(Exe, fmOpenReadWrite or fmShareExclusive);
      Lock.Free;
      exit;
    except
      Sleep(500);
    end;
  end;
  Result := 'Treasure Hunter läuft noch.';
end;
