@echo off
echo 🤖 Starting LeetCode Discord Bot...
echo.

REM Check if .env file exists
if not exist .env (
    echo ❌ .env file not found!
    echo Please copy .env.example to .env and configure your settings.
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if exist venv\Scripts\activate.bat (
    echo 📦 Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Install/update dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

echo.
echo 🚀 Starting bot...
echo Press Ctrl+C to stop the bot
echo.

python main.py

pause
