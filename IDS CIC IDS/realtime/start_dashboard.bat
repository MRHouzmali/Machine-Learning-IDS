@echo off
REM Lance le dashboard IDS (capture temps reel integree).
REM IMPORTANT : clic droit sur ce fichier -> "Executer en tant qu'administrateur"
REM (necessaire pour la capture reseau).
cd /d "%~dp0\.."
echo === Demarrage du dashboard IDS ===
streamlit run app.py
pause
