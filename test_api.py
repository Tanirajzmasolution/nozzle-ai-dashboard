# test_api.py
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None):
    """Test a single endpoint"""
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
        else:
            response = requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=10)
        
        print(f"🔍 {method} {endpoint}")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success")
            return True, data
        else:
            print(f"   ❌ Failed: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False, None

def run_complete_test():
    print("🎯 Nozzle Degradation Service - Complete API Test")
    print("=" * 60)
    
    # Test 1: Basic endpoints
    print("\n1. 🏠 Testing Basic Endpoints")
    test_endpoint("GET", "/")
    test_endpoint("GET", "/health")
    test_endpoint("GET", "/model-info")
    test_endpoint("GET", "/buffer-status/test-nozzle-1")
    
    # Test 2: First prediction (buffer empty)
    print("\n2. 📥 Testing First Prediction (Buffer Empty)")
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
    success, result = test_endpoint("POST", "/predict", test_data)
    
    if success and result.get('message'):
        print(f"   📝 Message: {result['message']}")
    
    # Test 3: Fill buffer
    print("\n3. 📊 Filling Buffer (65 requests)...")
    success_count = 0
    for i in range(65):
        fill_data = {
            "nozzle_id": "test-nozzle-1",
            "timestamp": f"2024-01-15T10:00:{i:02d}Z",
            "sensors": {
                "pressure": 125.5 + (i * 0.1),
                "temperature": 185.2,
                "flow_rate": 45.3,
                "motor_current": 12.8,
                "vibration": 2.1
            }
        }
        
        response = requests.post(f"{BASE_URL}/predict", json=fill_data, timeout=5)
        if response.status_code == 200:
            success_count += 1
        
        if i % 20 == 0:  # Progress every 20 requests
            print(f"   ⏳ Progress: {i+1}/65")
    
    print(f"   ✅ Buffer filled: {success_count}/65 successful")
    
    # Test 4: Prediction with full buffer
    print("\n4. 🎯 Testing Prediction with Full Buffer")
    success, result = test_endpoint("POST", "/predict", test_data)
    
    if success:
        print(f"   📊 Anomaly Score: {result.get('anomaly_score', 'N/A')}")
        print(f"   🎯 Status: {result.get('status', 'N/A')}")
        print(f"   🔧 Model Version: {result.get('model_version', 'N/A')}")
        
        features = result.get('contributing_features', [])
        if features:
            print(f"   📈 Top Features:")
            for feature in features[:3]:
                print(f"      - {feature.get('feature', 'N/A')}: {feature.get('contribution', 'N/A')}")
    
    # Test 5: Buffer status after filling
    print("\n5. 📋 Testing Buffer Status")
    success, result = test_endpoint("GET", "/buffer-status/test-nozzle-1")
    
    if success:
        print(f"   📦 Buffer exists: {result.get('buffer_exists', 'N/A')}")
        print(f"   📏 Current size: {result.get('current_size', 'N/A')}")
        print(f"   ✅ Ready: {result.get('is_ready', 'N/A')}")
    
    print("\n" + "=" * 60)
    print("🎉 API Testing Completed!")
    print("📖 Open http://localhost:8000/docs for interactive testing")

if __name__ == "__main__":
    run_complete_test()