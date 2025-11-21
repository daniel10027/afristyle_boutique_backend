@echo off
echo Arrêt des services AfriStyle...
docker-compose -f docker-compose.windows.yml down
echo Services arrêtés.
pause