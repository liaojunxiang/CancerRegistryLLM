REM filepath: e:\Yuan\CancerRegistyLLM\script\windows_docker.bat
@echo off
echo Checking Docker status...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Docker is running. Proceeding with build...
echo.

REM 切換到專案根目錄
cd /d "%~dp0\.."

echo Current directory: %cd%
echo.

echo Building Docker image...
docker build -t cancer-registry-llm:latest .

if %errorlevel% neq 0 (
    echo ERROR: Docker build failed!
    pause
    exit /b 1
)

echo.
echo Stopping and removing old container if exists...
docker stop cancer_registry_api 2>nul
docker rm cancer_registry_api 2>nul

echo.
echo Starting new container...
docker run -d ^
  --name cancer_registry_api ^
  -p 8000:8000 ^
  -e OLLAMA_HOST="http://host.docker.internal:11434" ^
  -v "%cd%:/app" ^
  -e PYTHONUNBUFFERED=1 ^
  cancer-registry-llm:latest ^
  uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

if %errorlevel% neq 0 (
    echo ERROR: Failed to start container!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Container started successfully!
echo ========================================
echo Access the API at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo View logs with: docker logs -f cancer_registry_api
echo.
pause