import requests
import time
import sys

def test_api():
    base_url = "http://localhost:8000"
    
    # Wait for server to start
    print("Waiting for server to start...")
    for _ in range(10):
        try:
            response = requests.get(f"{base_url}/")
            if response.status_code == 200:
                print("Server is up!")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
    else:
        print("Server failed to start.")
        sys.exit(1)

    # Test Ingest
    print("\nTesting /ingest...")
    response = requests.post(f"{base_url}/ingest")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    # Test Query
    print("\nTesting /query...")
    query = {"query": "What is this project about?"}
    response = requests.post(f"{base_url}/query", json=query)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_api()
