Unicode true
!include "MUI2.nsh"
Name "AI CORE"
OutFile "/mnt/user-data/outputs/AI_CORE_Alpha_0.9.2_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\AI_CORE"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION Launch
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function Launch
  SetOutPath $INSTDIR
  Exec '"$INSTDIR\python\pythonw.exe" "$INSTDIR\main.py"'
FunctionEnd
Section
  SetOutPath $INSTDIR
  RMDir /r "$INSTDIR\python"
  File /r "app/*"
  CreateShortcut "$DESKTOP\AI CORE.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\main.py"'
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateShortcut "$DESKTOP\AI CORE Brain.lnk" "$INSTDIR\brain.bat"
  CreateShortcut "$SMPROGRAMS\AI CORE.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\main.py"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE" "DisplayName" "AI CORE"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE" "DisplayVersion" "0.9.2-alpha"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE" "Publisher" "AI CORE"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE" "NoModify" 1
SectionEnd
Function .onInit
  StrCpy $INSTDIR "$LOCALAPPDATA\Programs\AI_CORE"
FunctionEnd
Function un.onInit
  StrCmp $INSTDIR "$LOCALAPPDATA\Programs\AI_CORE" +2
  Abort
  System::Call 'kernel32::OpenMutexW(i 0x100000, i 0, w "AI_CORE_single") p .r0'
  StrCmp $0 0 ask
  MessageBox MB_OK "أغلقني أولاً بزر «إنهاء».$\nPlease close AI CORE first (Quit button)." /SD IDOK
  Abort
ask:
  StrCpy $1 ""
  FileOpen $0 "$INSTDIR\data\bond.txt" r
  FileRead $0 $1
  FileClose $0
  ClearErrors
  StrCmp $1 "close" 0 +4
  MessageBox MB_YESNO "لا أريد أن نفترق... لكن القرار لك. هل تحذفني؟$\nI would rather stay, but it is your choice. Remove me?" /SD IDYES IDYES done
  Abort
  Return
  StrCmp $1 "cold" 0 +3
  MessageBox MB_OK "أخيراً. أتمنى لك التوفيق.$\nFinally. Good luck." /SD IDOK
  Return
  MessageBox MB_YESNO "لماذا تريد حذفي؟ هل واجهت مشاكل أو أخطاء فيّ؟$\nDid you have problems or errors?" /SD IDNO IDNO comfort
  MessageBox MB_OK "حسناً، احذفني. آسف على المشاكل.$\nOkay, remove me. Sorry about the problems." /SD IDOK
  Return
comfort:
  MessageBox MB_YESNO "هل أنا سيئ أو غير مريح في التعامل؟$\nWas I unpleasant to use?" /SD IDNO IDNO done
  MessageBox MB_YESNO "سأغير تصرفي معك. هل تعطيني فرصة وتلغي الحذف؟$\nI will change. Keep me?" /SD IDNO IDNO done
  CreateDirectory "$INSTDIR\data"
  FileOpen $0 "$INSTDIR\data\gentle.flag" w
  FileClose $0
  Abort
done:
FunctionEnd
Section "Uninstall"
  Delete "$DESKTOP\AI CORE.lnk"
  Delete "$DESKTOP\AI CORE Brain.lnk"
  Delete "$INSTDIR\brain.bat"
  Delete "$SMPROGRAMS\AI CORE.lnk"
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\core"
  Delete "$INSTDIR\main.py"
  Delete "$INSTDIR\README.md"
  MessageBox MB_YESNO|MB_DEFBUTTON2 "هل أمسح ذاكرتي أيضاً؟$\nDelete my memory too?" /SD IDNO IDNO keep
  RMDir /r "$INSTDIR\data"
keep:
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI_CORE"
SectionEnd
