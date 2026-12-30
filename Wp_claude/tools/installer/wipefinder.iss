; Package 80 part C: the installer of WipeFinder; with /DUpdate the update (only our code and data, without Python and
; Qt). Built by Wp_claude/tools/build_exe.py --installer, which gives: Source (the built folder), Version, RuntimeId,
; FullSize (bytes), Icon, Output. The Russian texts of this script are in wipefinder_ru.isl.
; What is kept at removing is sorted by file (tests/storage/test_p80_installer.py holds it to the program's names):
;   characters  = data\characters
;   interface   = data\settings\app_settings.json*, data\settings\themes.json*, data\settings\images
;   own catalog = data\settings\catalogs
; and the same inside every data\backup-before-<version>.

#ifndef Version
  #error Version is needed (/DVersion=...)
#endif
#define AppGuid "7B0A6E2C-9D3F-4C7E-A4B1-5E0F2D8C9A31"
#define MaxDir "200"
; the name of the release (wp/legal/build.json): "WipeFinder <Release> (<date>)"; without it only the date
#ifdef Release
  #define FullName "WipeFinder " + Release + " (" + Version + ")"
  #define FileStem "WipeFinder-" + FileRelease
#else
  #define FullName "WipeFinder " + Version
  #define FileStem "WipeFinder"
#endif

[Setup]
AppId={{{#AppGuid}}
AppName=WipeFinder
AppVersion={#Version}
AppVerName={#FullName}
AppPublisher=WipeFinder Team
VersionInfoVersion={#Version}
DefaultDirName={localappdata}\Programs\WipeFinder
PrivilegesRequired=lowest
UsePreviousAppDir=yes
AppendDefaultDirName=yes
DirExistsWarning=no
DisableProgramGroupPage=yes
AppMutex=WipeFinderAppMutex
CloseApplications=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName={#FullName}
UninstallDisplayIcon={app}\WipeFinder.exe
UninstallDisplaySize={#FullSize}
SetupIconFile={#Icon}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
OutputDir={#Output}
#ifdef Update
OutputBaseFilename={#FileStem}-Update-{#Version}
DisableDirPage=yes
DisableReadyPage=no
#else
OutputBaseFilename={#FileStem}-Setup-{#Version}
DisableDirPage=no
#endif

[Languages]
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl,wipefinder_ru.isl"

#ifndef Update
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
#endif

[InstallDelete]
; files of the old version that are gone are removed; data\ is never touched
Type: filesandordirs; Name: "{app}\app"
#ifndef Update
Type: filesandordirs; Name: "{app}\_internal"
#endif

[Files]
#ifdef Update
Source: "{#Source}\app\*"; DestDir: "{app}\app"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#Source}\WipeFinder.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Source}\*.txt"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
#else
Source: "{#Source}\*"; DestDir: "{app}"; Excludes: "\data"; Flags: recursesubdirs createallsubdirs ignoreversion
#endif

#ifndef Update
[Icons]
Name: "{autoprograms}\WipeFinder"; Filename: "{app}\WipeFinder.exe"; WorkingDir: "{app}"; AppUserModelID: "WipeFinder.CharacterSheet"
Name: "{autodesktop}\WipeFinder"; Filename: "{app}\WipeFinder.exe"; WorkingDir: "{app}"; AppUserModelID: "WipeFinder.CharacterSheet"; Tasks: desktopicon
#endif

[Run]
Filename: "{app}\WipeFinder.exe"; Description: "{cm:LaunchProgram,WipeFinder}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\app"
Type: filesandordirs; Name: "{app}\_internal"

[Code]
const
  UninstKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{{#AppGuid}}_is1';
  MaxDir = {#MaxDir};

var
  KeepChars, KeepUi, KeepCat: Boolean;

{ the last part of the program's folder is always WipeFinder, never doubled }
function WithName(Dir: String): String;
begin
  Result := RemoveBackslashUnlessRoot(Trim(Dir));
  if CompareText(ExtractFileName(Result), 'WipeFinder') <> 0 then
    Result := AddBackslash(Result) + 'WipeFinder';
end;

{ can the program make and write files there? What the check made is removed again }
function CanWrite(Dir: String): Boolean;
var
  Missing, Cur, Up, Probe: String;
begin
  Missing := '';
  Cur := Dir;
  while not DirExists(Cur) do
  begin
    Missing := Cur;
    Up := ExtractFileDir(Cur);
    if (Up = '') or (Up = Cur) then
      break;
    Cur := Up;
  end;
  Result := ForceDirectories(Dir);
  if Result then
  begin
    Probe := AddBackslash(Dir) + 'write_test.tmp';
    Result := SaveStringToFile(Probe, 'x', False);
    DeleteFile(Probe);
  end;
  if Missing <> '' then
  begin
    Cur := Dir;
    while Length(Cur) >= Length(Missing) do
    begin
      RemoveDir(Cur);
      Up := ExtractFileDir(Cur);
      if Up = Cur then
        break;
      Cur := Up;
    end;
  end;
end;

function DirProblem(Dir: String): String;
begin
  Result := '';
  if Length(Dir) > MaxDir then
    Result := FmtMessage(CustomMessage('PathLong'), [IntToStr(MaxDir)])
  else if not CanWrite(Dir) then
    Result := FmtMessage(CustomMessage('NoWrite'), [Dir]);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Problem: String;
begin
  Result := True;
  if CurPageID = wpSelectDir then
  begin
    WizardForm.DirEdit.Text := WithName(WizardForm.DirEdit.Text);
    Problem := DirProblem(WizardForm.DirEdit.Text);
    if Problem <> '' then
    begin
      SuppressibleMsgBox(Problem, mbError, MB_OK, IDOK);
      Result := False;
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := DirProblem(ExpandConstant('{app}'));
end;

#ifdef Update
{ an update needs an installed program with the same Python / Qt part }
function InitializeSetup(): Boolean;
var
  Dir: String;
  Id: AnsiString;
begin
  Dir := '';
  if not RegQueryStringValue(HKCU, UninstKey, 'InstallLocation', Dir) then
    Dir := '';
  Result := (Dir <> '') and FileExists(AddBackslash(Dir) + 'WipeFinder.exe');
  if not Result then
  begin
    SuppressibleMsgBox(CustomMessage('NotInstalled'), mbCriticalError, MB_OK, IDOK);
    exit;
  end;
  Id := '';
  LoadStringFromFile(AddBackslash(Dir) + '_internal\runtime.id', Id);
  Result := Trim(String(Id)) = '{#RuntimeId}';
  if not Result then
    SuppressibleMsgBox(CustomMessage('NeedFull'), mbCriticalError, MB_OK, IDOK);
end;
#endif

{ ---------------------------------------------------------------- removing }
{ /KEEP=chars,ui,cat (or /KEEP=none): the choice without the page, for scripted removing }
function KeepParam(): Boolean;
var
  I: Integer;
  P: String;
begin
  Result := False;
  for I := 1 to ParamCount do
  begin
    P := Lowercase(ParamStr(I));
    if Pos('/keep=', P) = 1 then
    begin
      P := ',' + Copy(P, 7, Length(P)) + ',';
      KeepChars := Pos(',chars,', P) > 0;
      KeepUi := Pos(',ui,', P) > 0;
      KeepCat := Pos(',cat,', P) > 0;
      Result := True;
    end;
  end;
end;

function NewTick(Form: TSetupForm; Top: Integer; Text: String): TNewCheckBox;
begin
  Result := TNewCheckBox.Create(Form);
  Result.Parent := Form;
  Result.Left := ScaleX(16);
  Result.Top := Top;
  Result.Width := Form.ClientWidth - ScaleX(32);
  Result.Height := ScaleY(21);
  Result.Caption := Text;
  Result.Checked := True;
end;

function NewButton(Form: TSetupForm; Left: Integer; Text: String; Value: Integer): TNewButton;
begin
  Result := TNewButton.Create(Form);
  Result.Parent := Form;
  Result.Left := Left;
  Result.Top := Form.ClientHeight - ScaleY(36);
  Result.Width := ScaleX(96);
  Result.Height := ScaleY(26);
  Result.Caption := Text;
  Result.ModalResult := Value;
end;

{ one page "What to keep?" with three ticks, all on }
function AskKeep(): Boolean;
var
  Form: TSetupForm;
  Head: TNewStaticText;
  Chars, Ui, Cat: TNewCheckBox;
  Next, Cancel: TNewButton;
begin
  Form := CreateCustomForm(ScaleX(380), ScaleY(178), False, False);
  try
    Form.Caption := CustomMessage('KeepTitle');
    Head := TNewStaticText.Create(Form);
    Head.Parent := Form;
    Head.Left := ScaleX(16);
    Head.Top := ScaleY(12);
    Head.Width := Form.ClientWidth - ScaleX(32);
    Head.AutoSize := False;
    Head.WordWrap := True;
    Head.Height := ScaleY(34);
    Head.Caption := CustomMessage('KeepText');
    Chars := NewTick(Form, ScaleY(52), CustomMessage('KeepChars'));
    Ui := NewTick(Form, ScaleY(76), CustomMessage('KeepUi'));
    Cat := NewTick(Form, ScaleY(100), CustomMessage('KeepCat'));
    Next := NewButton(Form, Form.ClientWidth - ScaleX(212), CustomMessage('KeepNext'), mrOk);
    Next.Default := True;
    Cancel := NewButton(Form, Form.ClientWidth - ScaleX(108), CustomMessage('KeepCancel'), mrCancel);
    Cancel.Cancel := True;
    Result := Form.ShowModal() = mrOk;
    KeepChars := Chars.Checked;
    KeepUi := Ui.Checked;
    KeepCat := Cat.Checked;
  finally
    Form.Free();
  end;
end;

function InitializeUninstall(): Boolean;
begin
  KeepChars := True;
  KeepUi := True;
  KeepCat := True;
  Result := True;
  { a silent removing keeps everything }
  if (not KeepParam()) and (not UninstallSilent()) then
    Result := AskKeep();
end;

{ the data of one data folder (data itself or a backup inside it), what is not kept }
procedure Cut(Root: String);
var
  S: String;
begin
  if not KeepChars then
    DelTree(Root + '\characters', True, True, True);
  S := Root + '\settings';
  if not KeepUi then
  begin
    DelTree(S + '\app_settings.json*', False, True, False);
    DelTree(S + '\themes.json*', False, True, False);
    DelTree(S + '\images', True, True, True);
  end;
  if not KeepCat then
    DelTree(S + '\catalogs', True, True, True);
  DeleteFile(S + '\wipefinder.lock');
  RemoveDir(S);
end;

procedure RemoveData(Data: String);
var
  Found: TFindRec;
  Left: Boolean;
begin
  if not DirExists(Data) then
    exit;
  DelTree(Data + '\log', True, True, True);
  DelTree(Data + '\roll20', True, True, True);
  DelTree(Data + '\selftest-tmp', True, True, True);
  Left := False;
  if FindFirst(Data + '\backup-before-*', Found) then
  try
    repeat
      if Found.Attributes and FILE_ATTRIBUTE_DIRECTORY <> 0 then
      begin
        Cut(Data + '\' + Found.Name);
        if not RemoveDir(Data + '\' + Found.Name) then
          Left := True;
      end;
    until not FindNext(Found);
  finally
    FindClose(Found);
  end;
  Cut(Data);
  if DirExists(Data + '\characters') or DirExists(Data + '\settings') then
    Left := True;
  { nothing chosen is there: nothing of WipeFinder stays }
  if not (Left and (KeepChars or KeepUi or KeepCat)) then
    DelTree(Data, True, True, True);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Data: String;
begin
  Data := ExpandConstant('{app}\data');
  if CurUninstallStep = usPostUninstall then
  begin
    RemoveData(Data);
    RemoveDir(ExpandConstant('{app}'));
  end;
  if (CurUninstallStep = usDone) and DirExists(Data) and (not UninstallSilent()) then
    MsgBox(FmtMessage(CustomMessage('Kept'), [Data]), mbInformation, MB_OK);
end;
