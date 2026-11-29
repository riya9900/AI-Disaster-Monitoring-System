@echo off
echo === Backend setup ===
cd /d "%~dp0backend"
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo === Frontend setup ===
cd /d "%~dp0frontend"
call npm install
if not exist .env.local copy .env.example .env.local
echo.
echo Done. IMPORTANT: open backend\.env and set SECRET_KEY, ADMIN_PASSWORD and REVIEWER_PASSWORD.
pause
