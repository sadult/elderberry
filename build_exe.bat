@echo off
title ELDERBERRY v2.1.0 - EXE Builder
echo.
echo  =============================================
echo    ELDERBERRY v2.1.0  -  Windows EXE Builder
echo  =============================================
echo.
echo  [1/2] Installing requirements...
pip install -r requirements.txt
if errorlevel 1 goto :error
echo.
echo  [2/2] Building Elderberry.exe ...
pyinstaller --clean --onefile --name Elderberry --icon elderberry.ico --version-file version_info.txt Elderberry.py
if errorlevel 1 goto :error
echo.
echo  =============================================
echo    DONE!  Your exe is here:  dist\Elderberry.exe
echo  =============================================
echo.
pause
exit /b 0

:error
echo.
echo  Build failed - check the messages above.
pause
exit /b 1
