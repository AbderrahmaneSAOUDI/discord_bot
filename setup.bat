@echo off
echo Installing Discord bot dependencies...
pip install discord.py>=2.3.0
pip install python-dotenv>=1.0.0
echo.
echo Setup complete! 
echo.
echo Next steps:
echo 1. Edit .env file with your bot token
echo 2. Edit config.py with your role names
echo 3. Run: python bot.py
echo.
pause

