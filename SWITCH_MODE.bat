@echo off
echo ===============================================================================
echo                    WAR ROOM SYSTEM - MODE SWITCHER
echo ===============================================================================
echo.
echo Choose decision mode:
echo.
echo [1] ALGORITHM MODE (Fast, Free, Reliable) - RECOMMENDED
echo     - Weighted scoring ^& statistical analysis
echo     - Instant results (^< 1 second)
echo     - No API costs
echo     - Perfect for demos
echo.
echo [2] LLM MODE (AI-Enhanced with GPT-4)
echo     - Uses OpenAI GPT-4 for decision synthesis
echo     - Natural language reasoning
echo     - Requires API key in .env file
echo     - Costs ~$0.03 per run
echo.
echo [3] Cancel
echo.
set /p choice="Enter your choice (1, 2, or 3): "

if "%choice%"=="1" goto algorithm_mode
if "%choice%"=="2" goto llm_mode
if "%choice%"=="3" goto cancel
echo Invalid choice!
pause
exit /b

:algorithm_mode
echo.
echo [*] Setting ALGORITHM MODE...
powershell -Command "(Get-Content config.py) -replace 'USE_LLM = True', 'USE_LLM = False' | Set-Content config.py"
echo.
echo [OK] Mode set to: ALGORITHM-BASED
echo.
echo To run the system:
echo   python src\main.py
echo.
echo You will see: "Decision Mode: ALGORITHM-BASED"
echo.
pause
exit /b

:llm_mode
echo.
echo [*] Setting LLM MODE...
powershell -Command "(Get-Content config.py) -replace 'USE_LLM = False', 'USE_LLM = True' | Set-Content config.py"
echo.
echo [OK] Mode set to: LLM-ENHANCED (GPT-4)
echo.
echo Make sure you have OPENAI_API_KEY in .env file!
echo.
echo To run the system:
echo   python src\main.py
echo.
echo You will see: "LLM Enhancement: ENABLED - Using GPT-4"
echo.
pause
exit /b

:cancel
echo.
echo Cancelled.
echo.
pause
exit /b
