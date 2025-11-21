@echo off
echo ====================================
echo Démarrage des services AfriStyle
echo ====================================

echo Vérification de Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERREUR: Docker n'est pas installé ou démarré
    pause
    exit /b 1
)

echo Démarrage des services avec Docker Compose...
docker-compose -f docker-compose.windows.yml up -d

echo.
echo Attente du démarrage des services...
timeout /t 10 /nobreak >nul

echo Vérification de l'état des services...
echo.

echo PostgreSQL...
docker-compose -f docker-compose.windows.yml exec -T db pg_isready -U postgres
if %errorlevel% equ 0 (echo ✅ PostgreSQL - OK) else (echo ❌ PostgreSQL - ERREUR)

echo Redis...
docker-compose -f docker-compose.windows.yml exec -T redis redis-cli ping
if %errorlevel% equ 0 (echo ✅ Redis - OK) else (echo ❌ Redis - ERREUR)

echo Elasticsearch...
curl -s http://localhost:9200/_cluster/health >nul 2>&1
if %errorlevel% equ 0 (echo ✅ Elasticsearch - OK) else (echo ❌ Elasticsearch - ERREUR)

echo MailHog...
curl -s http://localhost:8025 >nul 2>&1
if %errorlevel% equ 0 (echo ✅ MailHog - OK) else (echo ❌ MailHog - ERREUR)

echo.
echo ====================================
echo Services démarrés avec succès!
echo ====================================
echo.
echo URLs d'accès:
echo - PostgreSQL: localhost:5432
echo - Redis: localhost:6379
echo - Elasticsearch: localhost:9200
echo - MailHog Web: http://localhost:8025
echo - MailHog SMTP: localhost:1025
echo.
echo Vous pouvez maintenant lancer Django avec: python manage.py runserver
echo.

pause