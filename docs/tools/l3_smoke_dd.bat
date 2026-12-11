@echo off
rem ---------------------------------------------------------------------------
rem  dd L3 smoke: run the dd package UI headless under mayapy, produce PNG +
rem  manifest for the 21 panels plus the main window.
rem
rem  Usage:
rem      docs\tools\l3_smoke_dd.bat                    - repo\.smoke-evidence\dd_<time>
rem      docs\tools\l3_smoke_dd.bat D:\some\dir        - custom output directory
rem      docs\tools\l3_smoke_dd.bat --force-fail       - TEST HOOK: status=FAIL
rem      docs\tools\l3_smoke_dd.bat D:\some\dir --force-fail
rem
rem  Exit code: 0 = manifest summary.status is PASS; 1 = FAIL or no manifest.
rem  (Maya's own process exit code is unreliable, so this script reads the
rem   manifest written by l3_smoke_dd.py and decides from that.)
rem
rem  This uses mayapy, NOT maya.exe: no GUI, no opening the user's Maya,
rem  no file dialogs, no commandPort.
rem  Requires: a Maya install with mayapy. Resolution order:
rem      MAYAPY env > .maya-version > the only install on this machine
rem      (see docs\tools\maya_env.py --check)
rem ---------------------------------------------------------------------------
setlocal

rem Repo root from this script's own location (docs\tools\..\..), so the repo
rem can live anywhere; no path has to be edited when it moves.
for %%I in ("%~dp0..\..") do set "REPO=%%~fI"
set "SMOKE=%REPO%\docs\tools\l3_smoke_dd.py"
rem Maya from maya_env.py (MAYAPY env > .maya-version > single install).
set "PY=python"
where python >nul 2>nul || set "PY=py -3"
if not defined MAYAPY for /f "usebackq delims=" %%i in (`%PY% "%~dp0maya_env.py" --mayapy --quiet 2^>nul`) do set "MAYAPY=%%i"
set "L3_OUT="
set "L3_FORCE_FAIL="
set "RUNDIR="
set "STATUS="
set "RC="

:parse_args
if "%~1"=="" goto :args_done
if /i "%~1"=="--force-fail" (
    set "L3_FORCE_FAIL=1"
    shift
    goto :parse_args
)
set "L3_OUT=%~1"
shift
goto :parse_args
:args_done

rem Unattended: do not let userSetup.py open commandPort 7001 (the user's Maya
rem owns that port; we must not fight over it).
set "MAYA_SKIP_USERSETUP_PY=1"
set "PYTHONIOENCODING=utf-8"
rem Keep Maya's own user files (mayaLog, prefs) out of Documents\maya: point
rem MAYA_APP_DIR at %TEMP% so the run writes nothing outside the repo and TEMP.
if not defined MAYA_APP_DIR set "MAYA_APP_DIR=%TEMP%\opencode\maya_app_dir_l3_dd"
if defined L3_FORCE_FAIL set "L3_FORCE_FAIL=1"

if not exist "%MAYAPY%" (
    echo [l3_smoke_dd] NOT RUN: no mayapy resolved on this machine
    echo [l3_smoke_dd] check: python docs\tools\maya_env.py --check
    echo [l3_smoke_dd] fix: install Maya, run maya_env.py --pin 2027, or set MAYAPY
    endlocal
    exit /b 3
)
if not exist "%SMOKE%" (
    echo [l3_smoke_dd] FAIL: smoke script not found: %SMOKE%
    endlocal
    exit /b 1
)

if defined L3_OUT (
    echo [l3_smoke_dd] mayapy, output: %L3_OUT%
    "%MAYAPY%" "%SMOKE%" --out "%L3_OUT%"
) else (
    echo [l3_smoke_dd] mayapy, output: repo\.smoke-evidence\dd_TIMESTAMP
    "%MAYAPY%" "%SMOKE%"
)
set "RC=%ERRORLEVEL%"
echo [l3_smoke_dd] mayapy exited with %RC%

rem ---- decide from the manifest -------------------------------------------
if not defined L3_OUT (
    for /f "usebackq delims=" %%d in (`powershell -NoProfile -Command "(Get-ChildItem -Directory '%REPO%\.smoke-evidence' -Filter 'dd_*' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName"`) do set "RUNDIR=%%d"
) else (
    set "RUNDIR=%L3_OUT%"
)

if not defined RUNDIR (
    echo [l3_smoke_dd] RESULT: FAIL - no run directory found
    endlocal
    exit /b 1
)
if not exist "%RUNDIR%\manifest.json" (
    echo [l3_smoke_dd] RESULT: FAIL - manifest not found: %RUNDIR%\manifest.json
    endlocal
    exit /b 1
)

for /f "usebackq delims=" %%s in (`powershell -NoProfile -Command "try { (Get-Content -Raw -Encoding UTF8 -LiteralPath '%RUNDIR%\manifest.json' | ConvertFrom-Json).summary.status } catch { 'UNREADABLE' }"`) do set "STATUS=%%s"

if /i "%STATUS%"=="PASS" (
    echo [l3_smoke_dd] RESULT: PASS
    echo [l3_smoke_dd] manifest: %RUNDIR%\manifest.json
    endlocal
    exit /b 0
)

echo [l3_smoke_dd] RESULT: FAIL - manifest summary.status=[%STATUS%]
echo [l3_smoke_dd] manifest: %RUNDIR%\manifest.json
endlocal
exit /b 1
