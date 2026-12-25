@echo off
setlocal
set "STREAM_DIR=%~1"
set "CW_DIR=%~2"
if "%STREAM_DIR%"=="" set "STREAM_DIR=%~dp0..\stream"
if "%CW_DIR%"=="" set "CW_DIR=C:\CodeWalker"

if not exist "%CW_DIR%\CodeWalker.Core.dll" (
    echo [INFO] CodeWalker.Core.dll not found at "%CW_DIR%".
    echo Download CodeWalker from https://github.com/dexyfex/CodeWalker/releases
    exit /b 1
)

where dotnet >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] .NET SDK not found. Use CodeWalker RPF Explorer manually to import .yft.xml and .ytd.xml from:
    echo   "%STREAM_DIR%"
    exit /b 1
)

pushd "%~dp0"
dotnet run -c Release -p:CodeWalkerDir="%CW_DIR%" -- "%STREAM_DIR%"
popd
