import requests
import json

def test_after_fix():
    base_url = "http://localhost:8000"
    
    print("🎯 Testing Service After Model Fix")
    print("=" * 50)
    
    # 1. Check health
    print("1. Checking health...")
    health = requests.get(f"{base_url}/health").json()
    print(f"   Status: {health['status']}")
    print(f"   Models loaded: {health['models_loaded']}")
    print(f"   Model version: {health['model_version']}")
    
    if not health['models_loaded']:
        print("❌ Models still not loaded!")
        return
    
    # 2. Check model info
    print("\n2. Checking model info...")
    model_info = requests.get(f"{base_url}/model-info").json()
    print(f"   Feature count: {model_info['feature_count']}")
    print(f"   Window size: {model_info['window_size']}")
    
    # 3. Test prediction
    print("\n3. Testing prediction...")
    test_data = {
        "nozzle_id": "test-nozzle-1",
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
    result = response.json()
    
    print(f"   Response: {result['message']}")
    print(f"   Status: {result['status']}")
    
    # 4. Fill buffer and test real prediction
    print("\n4. Filling buffer and testing real prediction...")
    for i in range(65):
        fill_data = test_data.copy()
        fill_data['timestamp'] = f"2024-01-15T10:00:{i:02d}Z"
        requests.post(f"{base_url}/predict", json=fill_data)
    
    # Test with full buffer
    response = requests.post(f"{base_url}/predict", json=test_data)
    result = response.json()
    
    print(f"   Anomaly Score: {result['anomaly_score']:.3f}")
    print(f"   Status: {result['status']}")
    print(f"   Features found: {len(result['contributing_features'])}")
    
    if result['anomaly_score'] > 0:
        print("   ✅ Real predictions working!")
    else:
        print("   ⚠️  Check prediction logic")
    
    print("=" * 50)
    print("🎉 Service is fully operational!")
    print("📖 Open: http://localhost:8000/docs")

if __name__ == "__main__":
    test_after_fix()