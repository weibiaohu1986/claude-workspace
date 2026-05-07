@echo off
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python。请先安装 Python 3.9 或以上版本：https://www.python.org/downloads/
    pause
    exit /b 1
)

python -c "import PyQt6" >nul 2>&1
if errorlevel 1 (
    echo [提示] 首次运行，正在安装依赖 PyQt6...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败，请检查网络后重试。
        pause
        exit /b 1
    )
)

where pythonw >nul 2>&1
if errorlevel 1 (
    start "" python main.py
) else (
    start "" pythonw main.py
)
exit /b 0
