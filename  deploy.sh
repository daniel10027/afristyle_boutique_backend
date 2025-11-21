#!/bin/bash

set -e

echo "🚀 Déploiement AfriStyle Boutique..."

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Fonctions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Vérification des prérequis
check_requirements() {
    log_info "Vérification des prérequis..."

    if ! command -v docker &> /dev/null; then
        log_error "Docker n'est pas installé"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose n'est pas installé"
        exit 1
    fi

    if [ ! -f .env.prod ]; then
        log_error "Fichier .env.prod manquant"
        exit 1
    fi
}

# Sauvegarde de la base de données
backup_database() {
    log_info "Sauvegarde de la base de données..."

    BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p $BACKUP_DIR

    docker-compose -f docker-compose.prod.yml exec -T db pg_dump -U postgres afristyle_db > $BACKUP_DIR/backup.sql

    if [ $? -eq 0 ]; then
        log_info "Sauvegarde créée: $BACKUP_DIR/backup.sql"
    else
        log_error "Échec de la sauvegarde"
        exit 1
    fi
}

# Arrêt propre des services
stop_services() {
    log_info "Arrêt des services..."
    docker-compose -f docker-compose.prod.yml down
}

# Déploiement
deploy() {
    log_info "Démarrage du déploiement..."

    # Pull des dernières images
    log_info "Mise à jour des images..."
    docker-compose -f docker-compose.prod.yml pull

    # Démarrage des services
    log_info "Démarrage des services..."
    docker-compose -f docker-compose.prod.yml up -d

    # Attente que les services soient prêts
    log_info "Attente du démarrage des services..."
    sleep 30

    # Migration de la base de données
    log_info "Application des migrations..."
    docker-compose -f docker-compose.prod.yml exec -T web python manage.py migrate --noinput

    # Collecte des fichiers statiques
    log_info "Collecte des fichiers statiques..."
    docker-compose -f docker-compose.prod.yml exec -T web python manage.py collectstatic --noinput

    # Indexation des produits
    log_info "Indexation des produits..."
    docker-compose -f docker-compose.prod.yml exec -T web python manage.py search_index --rebuild -f

    # Nettoyage du cache
    log_info "Nettoyage du cache..."
    docker-compose -f docker-compose.prod.yml exec -T web python manage.py clear_cache
}

# Vérification du déploiement
verify_deployment() {
    log_info "Vérification du déploiement..."

    # Test de santé
    HEALTH_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/health/ || true)

    if [ "$HEALTH_CHECK" = "200" ]; then
        log_info "✅ Déploiement réussi - Health check OK"
    else
        log_error "❌ Health check échoué - Code: $HEALTH_CHECK"
        exit 1
    fi
}

# Nettoyage
cleanup() {
    log_info "Nettoyage des ressources inutilisées..."
    docker system prune -f
}

# Exécution principale
main() {
    log_info "Début du processus de déploiement"

    check_requirements
    backup_database
    stop_services
    deploy
    verify_deployment
    cleanup

    log_info "✅ Déploiement terminé avec succès!"
}

# Gestion des signaux
trap 'log_error "Déploiement interrompu"; exit 1' INT TERM

main "$@"