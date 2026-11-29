@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo MOMENTS · 摄影作品集
echo 启动后会自动打开浏览器：http://127.0.0.1:8765
echo 保持这个窗口开启；按 Ctrl+C 停止本地预览。
echo.
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
  "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "%~dp0serve.py"
) else (
  python "%~dp0serve.py"
)
pause
