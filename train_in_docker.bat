@echo off
echo Building backend image...
docker-compose build backend

echo Running training inside Docker container...
docker-compose run --rm --entrypoint "python /app/scripts/train_model.py" -v "%~dp0scripts:/app/scripts" -v "%~dp0data:/app/data" -v "%~dp0models:/app/models" backend

echo Training complete. Models saved to ./models
pause
