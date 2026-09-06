@echo off
rem ============================================================
rem  compile.bat - exam compile helper (default: midkmo round 1)
rem
rem  Usage:
rem    compile                ->  midkmo round 1
rem    compile midkmo 1       ->  midkmo round 1
rem    compile mid1-1 3       ->  mid1-1 (Grade 7, 1st semester) round 3
rem    compile mid2-2         ->  mid2-2 rounds 1-3 (all)
rem    compile all            ->  every semester, every round
rem
rem  PDF output: output\<semester>\<semester>-r<NN>.pdf
rem  (a single-round build opens the PDF when done)
rem ============================================================
setlocal
cd /d "%~dp0"

set "GRADE=%~1"
set "ROUND=%~2"
if "%GRADE%"=="" set "GRADE=midkmo"
if /i "%GRADE%"=="midkmo" if "%ROUND%"=="" set "ROUND=1"

if /i "%GRADE%"=="all" (
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build.ps1
    goto :done
)

if "%ROUND%"=="" (
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build.ps1 %GRADE%
    goto :done
)

powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build.ps1 %GRADE% %ROUND%
if errorlevel 1 goto :fail

rem zero-pad the round number and open the PDF
set "RR=0%ROUND%"
set "RR=%RR:~-2%"
set "PDF=output\%GRADE%\%GRADE%-r%RR%.pdf"
if exist "%PDF%" start "" "%PDF%"
goto :done

:fail
echo.
echo BUILD FAILED - check output\%GRADE%\*.log
pause
exit /b 1

:done
endlocal
