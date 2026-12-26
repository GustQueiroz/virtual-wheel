; Instalador (Inno Setup 6.3 ou mais novo). Use empacotar\construir.bat, que gera o .exe antes.
; Instala só para o usuário atual, então não pede senha de administrador.
#define Versao GetStringFileInfo("..\dist\VirtualWheel.exe", "ProductVersion")

[Setup]
AppId={{6E0B2C57-3B0F-4B0B-9B1E-5C2D7B7B6A41}
AppName=Virtual Wheel
AppVersion={#Versao}
AppPublisher=Virtual Wheel contributors
AppMutex=VolanteVirtual
DefaultDirName={autopf}\Virtual Wheel
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
MinVersion=10.0
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=VirtualWheel-{#Versao}-setup
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\VirtualWheel.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[CustomMessages]
en.Driver=Open the ViGEmBus download page (required driver, not installed yet)
pt.Driver=Abrir a página de download do ViGEmBus (driver necessário, ainda não instalado)
es.Driver=Abrir la página de descarga de ViGEmBus (controlador necesario, aún no instalado)
fr.Driver=Ouvrir la page de téléchargement de ViGEmBus (pilote requis, pas encore installé)

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"

[Files]
Source: "..\dist\VirtualWheel.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Virtual Wheel"; Filename: "{app}\VirtualWheel.exe"
Name: "{autodesktop}\Virtual Wheel"; Filename: "{app}\VirtualWheel.exe"; Tasks: desktopicon

[Run]
Filename: "https://github.com/nefarius/ViGEmBus/releases/latest"; Description: "{cm:Driver}"; Flags: postinstall shellexec nowait skipifsilent; Check: FaltaViGEm
Filename: "{app}\VirtualWheel.exe"; Description: "{cm:LaunchProgram,Virtual Wheel}"; Flags: postinstall nowait skipifsilent

[Code]
function FaltaViGEm: Boolean;
begin
  Result := not RegKeyExists(HKLM, 'SYSTEM\CurrentControlSet\Services\ViGEmBus');
end;
