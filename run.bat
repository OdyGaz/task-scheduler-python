@echo off
title Task Scheduler Starter
echo ======================================================
echo 🚀 Ξεκινάει η εφαρμογή Task Scheduler...
echo ======================================================

:: 1. Εκκίνηση του FastAPI Backend σε νέο ξεχωριστό παράθυρο
echo [1/2] Εκκίνηση Backend (FastAPI)...
start cmd /k "poetry run uvicorn src.main:app --reload"

:: 2. Αναμονή 3 δευτερολέπτων για να προλάβει να σηκωθεί ο server
timeout /t 3 /nobreak > nul

:: 3. Εκκίνηση του Streamlit Frontend στο τρέχον παράθυρο
echo [2/2] Εκκίνηση Frontend (Streamlit)...
poetry run streamlit run src/ui/app.py

pause