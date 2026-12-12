@echo off
rem ---------------------------------------------------------------------------
rem  L3 smoke: run the Maya resolved by docs\tools\maya_env.py unattended and
rem  produce GUI evidence (PNG + manifest)
rem
rem  Usage:
rem      l3_smoke.bat                      - output repo\.smoke-evidence\TIMESTAMP\
rem      l3_smoke.bat %TEMP%\l3-out       - custom output directory
rem      l3_smoke.bat --force-fail         - TEST HOOK: force status=FAIL
rem                                          (only to verify the exit code path)
rem      l3_smoke.bat %TEMP%\l3-out --force-fail
rem
rem  Exit code: 0 = manifest summary.status PASS, 1 = FAIL or manifest missing.
rem  (Maya's own process exit code is unreliable, so this script reads the
rem   manifest written by l3_smoke.py and decides from that.)
rem
rem  Requires: a Maya install. Resolution order (docs\tools\maya_env.py):
rem      MAYA_EXE env  >  .maya-version  >  the only install on this machine
rem ---------------------------------------------------------------------------
setlocal

rem Repo root from this script's own location (docs\tools\..\..), so the repo
rem can live anywhere; no path has to be edited when it moves.
for %%I in ("%~dp0..\..") do set "REPO=%%~fI"
set "SMOKE=%REPO%\docs\tools\l3_smoke.py"
rem MEL strings treat backslash as an escape (\t would become a tab), so the
rem path that goes inside python("...") has to use forward slashes.
set "SMOKE_MEL=%SMOKE:\=/%"
rem Maya from maya_env.py (MAYA_EXE env > .maya-version > single install).
rem No hardcoded install path here: the repo can move, Maya can be any version.
set "PY=python"
where python >nul 2>nul || set "PY=py -3"
if not defined MAYA_EXE for /f "usebackq delims=" %%i in (`%PY% "%~dp0maya_env.py" --maya --quiet 2^>nul`) do set "MAYA_EXE=%%i"
set "L3_OUT="
set "L3_FORCE_FAIL="
set "RUNDIR="
set "STATUS="

rem ---- arguments -----------------------------------------------------------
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

rem Clear this first: if inherited, Maya skips userSetup.py (we do not need the
rem commandPort for an unattended run, but we do not want a half-initialised Maya).
set "MAYA_SKIP_USERSETUP_PY="
set "PYTHONIOENCODING=utf-8"

if not exist "%MAYA_EXE%" (
    echo [l3_smoke] NOT RUN: no Maya install resolved on this machine
    echo [l3_smoke] check: python docs\tools\maya_env.py --check
    echo [l3_smoke] fix: install Maya, run maya_env.py --pin 2027, or set MAYA_EXE
    endlocal
    exit /b 3
)
if not exist "%REPO%\docs\tools\l3_smoke.py" (
    echo [l3_smoke] FAIL: smoke script not found
    endlocal
    exit /b 1
)

if defined L3_OUT (
    echo [l3_smoke] launching Maya, output: %L3_OUT%
) else (
    echo [l3_smoke] launching Maya, output: repo\.smoke-evidence\TIMESTAMP
)
if defined L3_FORCE_FAIL echo [l3_smoke] TEST HOOK active: --force-fail
echo [l3_smoke] Maya quits itself when the run finishes.

rem ---- run Maya ------------------------------------------------------------
rem Do not build long paths on the command line: one python() call that runs the
rem absolute-path script. The escaped quote is unescaped by the CRT argument
rem parser, so MEL receives python("..."). cmd waits for the process to exit.
"%MAYA_EXE%" -command "python(\"import runpy;runpy.run_path(r'%SMOKE_MEL%',run_name='__main__')\")"

echo [l3_smoke] Maya exited.

rem ---- decide from the manifest -------------------------------------------
if not defined L3_OUT (
    for /f "usebackq delims=" %%d in (`powershell -NoProfile -Command "(Get-ChildItem -Directory '%REPO%\.smoke-evidence' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName"`) do set "RUNDIR=%%d"
) else (
    set "RUNDIR=%L3_OUT%"
)

if not defined RUNDIR (
    echo [l3_smoke] RESULT: FAIL - no run directory found
    endlocal
    exit /b 1
)
if not exist "%RUNDIR%\manifest.json" (
    echo [l3_smoke] RESULT: FAIL - manifest not found: %RUNDIR%\manifest.json
    endlocal
    exit /b 1
)

for /f "usebackq delims=" %%s in (`powershell -NoProfile -Command "try { (Get-Content -Raw -Encoding UTF8 -LiteralPath '%RUNDIR%\manifest.json' | ConvertFrom-Json).summary.status } catch { 'UNREADABLE' }"`) do set "STATUS=%%s"

if /i "%STATUS%"=="PASS" (
    echo [l3_smoke] RESULT: PASS
    echo [l3_smoke] manifest: %RUNDIR%\manifest.json
    endlocal
    exit /b 0
)

echo [l3_smoke] RESULT: FAIL - manifest summary.status=[%STATUS%]
echo [l3_smoke] manifest: %RUNDIR%\manifest.json
endlocal
exit /b 1
