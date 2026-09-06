@echo off
rem ==========================================================================
rem  build.bat - compile wrapper (Geukhan-Dolpa mock exams)
rem  Usage:
rem    build              -> build all 72 exams
rem    build mid1         -> all 12 rounds of mid1
rem    build mid1 1       -> mid1 round 1 only
rem  Output: output\<grade>\<grade>-r<NN>.pdf
rem ==========================================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build.ps1" %*
if errorlevel 1 (
  echo.
  echo [BUILD FAILED - check the log above]
)
pause
