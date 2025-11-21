import requests
import sys


def quick_test():
    print("🧪 Test rapide des services...")

    # Test du health check
    try:
        response = requests.get('http://localhost:8000/health/', timeout=10)
        if response.status_code == 200:
            print("✅ Health Check: OK")
        else:
            print(f"❌ Health Check: {response.status_code}")
    except Exception as e:
        print(f"❌ Health Check: {e}")

    # Test de l'admin
    try:
        response = requests.get('http://localhost:8000/admin/', timeout=10)
        if response.status_code in [200, 302]:
            print("✅ Admin: OK")
        else:
            print(f"❌ Admin: {response.status_code}")
    except Exception as e:
        print(f"❌ Admin: {e}")

    # Test de l'API
    try:
        response = requests.get('http://localhost:8000/api/catalog/products/', timeout=10)
        if response.status_code == 200:
            print("✅ API Catalogue: OK")
        else:
            print(f"❌ API Catalogue: {response.status_code}")
    except Exception as e:
        print(f"❌ API Catalogue: {e}")


if __name__ == "__main__":
    quick_test()