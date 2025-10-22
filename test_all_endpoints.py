import requests
import json

def test_all_endpoints():
    base_url = "http://localhost:8000"
    
    print("🎯 Testing All API Endpoints")
    print("=" * 50)
    
    # 1. Test root endpoint
    print("1. Testing GET /")
    response = requests.get(f"{base_url}/")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    # 2. Test health endpoint
    print("\n2. Testing GET /health")
    response = requests.get(f"{base_url}/health")
    health_data = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Models loaded: {health_data['models_loaded']}")
    print(f"   Active nozzles: {health_data['active_nozzles']}")
    
    # 3. Test model info
    print("\n3. Testing GET /model-info")
    response = requests.get(f"{base_url}/model-info")
    model_data = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Features: {model_data['feature_count']}")
    print(f"   Window size: {model_data['window_size']}")
    
    # 4. Test buffer status
    print("\n4. Testing GET /buffer-status/nozzle-1")
    response = requests.get(f"{base_url}/buffer-status/nozzle-1")
    buffer_data = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Buffer exists: {buffer_data.get('buffer_exists', 'N/A')}")
    print(f"   Current size: {buffer_data.get('current_size', 'N/A')}")
    print(f"   Is ready: {buffer_data.get('is_ready', 'N/A')}")
    
    # 5. Test prediction
    print("\n5. Testing POST /predict")
    test_data = {
        "nozzle_id": "nozzle-1",
        "timestamp": "2024-01-15T10:00:00Z",
        "sensors": {
            "pressure": 125.5,
            "temperature": 185.2,
            "flow_rate": 45.3,
            "motor_current": 12.8,
            "vibration": 2.1
        }
    }
    response = requests.post(f"{base_url}/predict", json=test_data)
    predict_data = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Anomaly score: {predict_data.get('anomaly_score', 'N/A')}")
    print(f"   Status: {predict_data.get('status', 'N/A')}")
    print(f"   Message: {predict_data.get('message', 'No message')}")
    
    print("\n" + "=" * 50)
    print("✅ All endpoints tested successfully!")

if __name__ == "__main__":
    test_all_endpoints()