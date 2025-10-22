import requests
import time

def fill_buffer():
    base_url = "http://localhost:8000"
    
    print("🚀 Filling buffer with 65 requests...")
    
    for i in range(65):
        payload = {
            "nozzle_id": "nozzle-1",
            "timestamp": f"2024-01-15T10:00:{i:02d}Z",
            "sensors": {
                "pressure": 125.5 + (i * 0.1),
                "temperature": 185.2,
                "flow_rate": 45.3,
                "motor_current": 12.8,
                "vibration": 2.1
            }
        }
        
        response = requests.post(f"{base_url}/predict", json=payload)
        
        if i < 5:  # Show first few
            data = response.json()
            if data.get('message'):
                print(f"Request {i+1}: {data['message']}")
            else:
                print(f"Request {i+1}: Score: {data['anomaly_score']:.3f}")
    
    print("✅ Buffer filled! Now test in Swagger UI")

if __name__ == "__main__":
    fill_buffer()