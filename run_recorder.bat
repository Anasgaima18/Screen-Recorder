@echo off
setlocal
cd /d "%~dp0"
title Screen Recorder Pro
echo Starting Screen Recorder...
echo.

REM Prefer the Windows py launcher if available
where py >nul 2>nul
if %ERRORLEVEL%==0 (
	py -3 screen_recorder.py
) else (
	REM Fallback to python from PATH
	where python >nul 2>nul
	if %ERRORLEVEL%==0 (
		python screen_recorder.py
	) else (
		echo Python not found. Please install Python 3 and ensure it's on PATH.
		pause
		exit /b 1
	)
)

endlocal
pause
