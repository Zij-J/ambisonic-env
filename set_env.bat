@echo off

REM variables
REM %~dp0: d:the drive letter (e.g., C:), p: path (e.g., \Users\Name\Scripts\), %0: batch file name (e.g., set_env.bat), ~: removes any surrounding quotes
set JYPAD_DIR=%~dp0JYPAD
set VST3_DIR=%CommonProgramFiles%\VST3

REM executions

REM JYPad build
REM find the latest Visual Studio installation path and set the VS_DIR variable
for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -property installationPath`) do set VS_DIR=%%i
call "%VS_DIR%\Common7\Tools\VsDevCmd.bat" -arch=amd64

cmake -B "%JYPAD_DIR%\build" -S "%JYPAD_DIR%"
cmake --build "%JYPAD_DIR%\build" --config Release

REM /E copies all subdirectories (empty included)
REM /I assumes that destination exists, creates it if it does not
REM /Y confirms overwrite of existing destination files
xcopy /E /I /Y "%JYPAD_DIR%\build\PlugDataCustomObject_artefacts\Release\VST3\JYPad.vst3" "%VST3_DIR%\JYPad.vst3"
echo JYPad.vst3 has been copied to %VST3_DIR%

pause
