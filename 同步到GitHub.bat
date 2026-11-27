@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   Commit and push this folder to GitHub
echo   repo: github.com/ajdadjk/geo-python
echo ============================================================
echo.
echo [1/3] Changed files:
git status --short
echo.
set "msg="
set /p msg=Commit message (Chinese is OK), then press Enter: 
if not defined msg (
  echo.
  echo Cancelled - nothing was committed.
  echo.
  pause
  exit /b 1
)
echo.
echo [2/3] Committing...
git add -A
git commit -m "%msg%"
if errorlevel 1 (
  echo.
  echo Commit FAILED. Most likely there is nothing to commit.
  echo Read the git message above for the reason.
  echo.
  pause
  exit /b 1
)
echo.
echo [3/3] Pushing to GitHub...
git push
if errorlevel 1 (
  echo.
  echo Push FAILED. Check your network first.
  echo If git says "rejected", GitHub has commits you do not have locally.
  echo Run this once, then try again:  git pull --rebase
  echo.
  pause
  exit /b 1
)
echo.
echo Done. Open https://github.com/ajdadjk/geo-python
echo.
pause