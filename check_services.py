#!/usr/bin/env python
"""
Script de vérification des services AfriStyle Boutique pour Windows
"""

import requests
import time
import sys
import psycopg2
from redis import Redis
from elasticsearch import Elasticsearch


def check_service(service_name, check_func):
    """Vérifie un service et affiche le résultat"""
    try:
        result = check_func()
        print(f"✅ {service_name}: OK")
        return True
    except Exception as e:
        print(f"❌ {service_name}: ÉCHEC - {e}")
        return False


def check_web():
    """Vérifie le service web Django"""
    response = requests.get('http://localhost:8000/health/', timeout=10)
    return response.status_code == 200


def check_database():
    """Vérifie la base de données PostgreSQL"""
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        database='afristyle_db',
        user='postgres',
        password='postgres'
    )
    conn.close()
    return True


def check_redis():
    """Vérifie Redis"""
    redis = Redis(host='localhost', port=6379, db=0)
    return redis.ping()


def check_elasticsearch():
    """Vérifie Elasticsearch"""
    es = Elasticsearch(['http://localhost:9200'])
    return es.ping()


def check_mailhog():
    """Vérifie MailHog"""
    response = requests.get('http://localhost:8025', timeout=5)
    return response.status_code == 200


def main():
    print("🔍 Vérification des services AfriStyle Boutique (Windows)...")
    print("-" * 50)

    services = [
        ("🌐 Service Web Django", check_web),
        ("🗄️  Base de données PostgreSQL", check_database),
        ("🔴 Redis", check_redis),
        ("🔍 Elasticsearch", check_elasticsearch),
        ("📧 MailHog", check_mailhog),
    ]

    all_ok = True
    for service_name, check_func in services:
        if not check_service(service_name, check_func):
            all_ok = False
        time.sleep(1)

    print("-" * 50)
    if all_ok:
        print("🎉 Tous les services fonctionnent correctement!")
        print("\n📊 URLs d'accès :")
        print("   • Site principal: http://localhost:8000")
        print("   • Admin Django: http://localhost:8000/admin")
        print("   • API Docs: http://localhost:8000/api/docs")
        print("   • Health Check: http://localhost:8000/health")
        print("   • MailHog (Emails): http://localhost:8025")
        print("   • Elasticsearch: http://localhost:9200")
    else:
        print("⚠️  Certains services ont des problèmes")
        print("💡 Utilisez 'start-services.bat' pour redémarrer les services")
        sys.exit(1)


if __name__ == "__main__":
    main()