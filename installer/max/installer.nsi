Unicode true
!include "MUI2.nsh"

Name "Odaina AI Hub 0.1.0r1 Experimental"
OutFile "..\..\build\Odaina-AI-Hub-0.1.0r1-Setup.exe"
InstallDir "$LOCALAPPDATA\OdainaAIHub"
RequestExecutionLevel user
ShowInstDetails show
Var MacroDir

!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "..\..\LICENSE"
!define MUI_DIRECTORYPAGE_TEXT_TOP "Select the EXISTING 3ds Max 2026 usermacros folder for this Windows account. Start 3ds Max once before installation."
!define MUI_DIRECTORYPAGE_VARIABLE $MacroDir
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE CheckMacroDir
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
    StrCpy $MacroDir "$LOCALAPPDATA\Autodesk\3dsMax\2026 - 64bit\ENU\usermacros"
FunctionEnd

Function CheckMacroDir
    IfFileExists "$MacroDir\*.*" done
    MessageBox MB_ICONSTOP "The selected usermacros folder does not exist. Start 3ds Max 2026 once, then select its existing usermacros folder."
    Abort
    done:
FunctionEnd

Section "Install"
    IfFileExists "$MacroDir\*.*" macro_dir_ok
    SetErrorLevel 2
    Abort "3ds Max usermacros folder does not exist. Start Max and select its folder."
    macro_dir_ok:
    SetOutPath "$INSTDIR"
    File /r "..\..\build\max-payload\*"
    SetOutPath "$MacroDir"
    File "OdainaAIHub.mcr"
    WriteRegStr HKCU "Software\OdainaAIHub" "MacroDir" "$MacroDir"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OdainaAIHub" "DisplayName" "Odaina AI Hub 0.1.0r1 Experimental"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OdainaAIHub" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    IfSilent +2
    MessageBox MB_OK "Installed for this Windows account. Restart 3ds Max. In Customize User Interface, use category Odaina AI Hub to add the command. This build is experimental and unsigned."
SectionEnd

Section "Uninstall"
    ReadRegStr $0 HKCU "Software\OdainaAIHub" "MacroDir"
    StrCmp $0 "" +2
    Delete "$0\OdainaAIHub.mcr"
    Delete "$INSTDIR\launch.py"
    Delete "$INSTDIR\LICENSE"
    Delete "$INSTDIR\skills\max\SKILL_PACK.md"
    RMDir "$INSTDIR\skills\max"
    RMDir "$INSTDIR\skills"
    Delete "$INSTDIR\src\odaina_hub\ui\*.py"
    Delete "$INSTDIR\src\odaina_hub\core\*.py"
    Delete "$INSTDIR\src\odaina_hub\adapters\max_adapter\*.py"
    Delete "$INSTDIR\src\odaina_hub\adapters\*.py"
    Delete "$INSTDIR\src\odaina_hub\*.py"
    RMDir /r "$INSTDIR\src\odaina_hub\ui\__pycache__"
    RMDir /r "$INSTDIR\src\odaina_hub\core\__pycache__"
    RMDir /r "$INSTDIR\src\odaina_hub\adapters\max_adapter\__pycache__"
    RMDir /r "$INSTDIR\src\odaina_hub\adapters\__pycache__"
    RMDir /r "$INSTDIR\src\odaina_hub\__pycache__"
    RMDir "$INSTDIR\src\odaina_hub\ui"
    RMDir "$INSTDIR\src\odaina_hub\core"
    RMDir "$INSTDIR\src\odaina_hub\adapters\max_adapter"
    RMDir "$INSTDIR\src\odaina_hub\adapters"
    RMDir "$INSTDIR\src\odaina_hub"
    RMDir "$INSTDIR\src"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    DeleteRegKey HKCU "Software\OdainaAIHub"
    DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OdainaAIHub"
SectionEnd
