from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import numpy as np
import json
import os
from datetime import datetime
import time
import logging
import threading
import asyncio
import random
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("EnterpriseAI")

app = FastAPI(
    title="🏭 AI Factory Monitoring Dashboard",
    description="Real-time Anomaly Detection & Equipment Monitoring", 
    version="1.0.0"
)

# Live data storage
live_data = {
    "messages_received": 0,
    "predictions_made": 0,
    "anomalies_detected": 0,
    "recent_alerts": [],
    "mqtt_messages": [],
    "system_health": "✅ Healthy",
    "sensor_readings": [
        {"sensor": "Pressure", "value": "105.2", "status": "OK", "unit": "psi"},
        {"sensor": "Temperature", "value": "210.5", "status": "OK", "unit": "°C"},
        {"sensor": "Motor Current", "value": "12.3", "status": "OK", "unit": "A"}
    ]
}

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        disconnected_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected_connections.append(connection)
        
        for connection in disconnected_connections:
            self.disconnect(connection)

manager = ConnectionManager()

# HTML Dashboard
HTML_DASHBOARD = """
<!DOCTYPE html>
<html>
<head>
    <title>🏭 AI Factory Monitoring Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            line-height: 1.6;
            min-height: 100vh;
            padding: 20px;
        }
        .dashboard {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            background: rgba(255,255,255,0.95);
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            text-align: center;
        }
        .header h1 {
            color: #2c3e50;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 25px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        }
        .stat-number {
            font-size: 2.8em;
            font-weight: bold;
            margin-bottom: 8px;
        }
        .stat-label {
            font-size: 1.1em;
            opacity: 0.9;
        }
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        .card {
            background: rgba(255,255,255,0.95);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        }
        .card h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.4em;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }
        .live-feed {
            height: 300px;
            overflow-y: auto;
            background: #f8f9fa;
            border-radius: 8px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }
        .message {
            margin-bottom: 10px;
            padding: 8px;
            border-radius: 5px;
            background: white;
            border-left: 4px solid #28a745;
        }
        .message.alarm {
            border-left-color: #dc3545;
            background: #f8d7da;
        }
        .message.warning {
            border-left-color: #ffc107;
            background: #fff3cd;
        }
        .alerts-container {
            max-height: 300px;
            overflow-y: auto;
        }
        .alert {
            padding: 12px;
            margin-bottom: 10px;
            border-radius: 8px;
            border-left: 4px solid;
        }
        .alert.alarm {
            background: #f8d7da;
            border-left-color: #dc3545;
        }
        .alert.warning {
            background: #fff3cd;
            border-left-color: #ffc107;
        }
        .alert.normal {
            background: #d1ecf1;
            border-left-color: #17a2b8;
        }
        .sensor-reading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px;
            margin: 8px 0;
            border-radius: 8px;
            background: #f8f9fa;
        }
        .sensor-value {
            font-weight: bold;
            font-size: 1.1em;
        }
        .status-indicator {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 10px;
        }
        .status-ok { background: #28a745; }
        .status-warn { background: #ffc107; }
        .status-alarm { background: #dc3545; }
        .connection-status {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 15px;
            border-radius: 20px;
            font-weight: bold;
            background: #d4edda;
            color: #155724;
        }
        .test-controls {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 15px;
        }
        .test-btn {
            padding: 12px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }
        .test-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }
        .test-critical { background: #dc3545; color: white; }
        .test-warning { background: #ffc107; color: black; }
        .test-normal { background: #28a745; color: white; }
        .test-drift { background: #6f42c1; color: white; }
    </style>
</head>
<body>
    <div class="dashboard">
        <!-- Header -->
        <div class="header">
            <h1>🏭 AI Factory Monitoring Dashboard</h1>
            <p>Real-time Anomaly Detection & Equipment Monitoring</p>
            <div id="connectionStatus" class="connection-status">✅ Connected</div>
        </div>

        <!-- Statistics -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number" id="messagesReceived">0</div>
                <div class="stat-label">MQTT Messages</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="predictionsMade">0</div>
                <div class="stat-label">AI Predictions</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="anomaliesDetected">0</div>
                <div class="stat-label">Anomalies Found</div>
            </div>
        </div>

        <!-- Main Content -->
        <div class="main-grid">
            <!-- Left Column -->
            <div>
                <!-- Live MQTT Feed -->
                <div class="card">
                    <h2>📡 Live MQTT Data Feed</h2>
                    <div class="live-feed" id="mqttFeed">
                        <div class="message">🚀 Starting live data feed...</div>
                    </div>
                </div>

                <!-- Test Controls -->
                <div class="card">
                    <h2>🧪 Test Scenarios</h2>
                    <p>Simulate different machine conditions:</p>
                    <div class="test-controls">
                        <button class="test-btn test-critical" onclick="sendTest('critical')">
                            🔴 Critical Failure
                        </button>
                        <button class="test-btn test-warning" onclick="sendTest('warning')">
                            🟡 Warning Condition
                        </button>
                        <button class="test-btn test-normal" onclick="sendTest('normal')">
                            🟢 Normal Operation
                        </button>
                        <button class="test-btn test-drift" onclick="sendTest('drift')">
                            📈 Gradual Drift
                        </button>
                    </div>
                </div>
            </div>

            <!-- Right Column -->
            <div>
                <!-- Recent Alerts -->
                <div class="card">
                    <h2>🚨 Recent Anomaly Alerts</h2>
                    <div class="alerts-container" id="alertsContainer">
                        <div class="alert normal">
                            <strong>✅ System Ready</strong><br>
                            Waiting for sensor data...
                        </div>
                    </div>
                </div>

                <!-- Sensor Readings -->
                <div class="card">
                    <h2>📈 Current Sensor Readings</h2>
                    <div id="sensorReadings">
                        <!-- Will be populated by JavaScript -->
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let websocket = null;
        
        function connectWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/ws`;
            
            websocket = new WebSocket(wsUrl);
            
            websocket.onopen = function() {
                console.log('✅ Connected to WebSocket');
                addMessage('🔗 Connected to live data feed');
            };
            
            websocket.onmessage = function(event) {
                const data = JSON.parse(event.data);
                updateDashboard(data);
            };
            
            websocket.onclose = function() {
                console.log('🔴 WebSocket disconnected');
                setTimeout(connectWebSocket, 3000);
            };
        }

        function updateDashboard(data) {
            // Update statistics
            document.getElementById('messagesReceived').textContent = data.messages_received.toLocaleString();
            document.getElementById('predictionsMade').textContent = data.predictions_made.toLocaleString();
            document.getElementById('anomaliesDetected').textContent = data.anomalies_detected.toLocaleString();
            
            // Update MQTT feed
            if (data.mqtt_messages && data.mqtt_messages.length > 0) {
                const feed = document.getElementById('mqttFeed');
                feed.innerHTML = '';
                data.mqtt_messages.slice(-10).forEach(msg => {
                    const div = document.createElement('div');
                    div.className = 'message';
                    if (msg.includes('🔴')) div.className += ' alarm';
                    else if (msg.includes('🟡')) div.className += ' warning';
                    div.textContent = msg;
                    feed.appendChild(div);
                });
                feed.scrollTop = feed.scrollHeight;
            }
            
            // Update alerts
            if (data.recent_alerts && data.recent_alerts.length > 0) {
                const container = document.getElementById('alertsContainer');
                container.innerHTML = '';
                data.recent_alerts.forEach(alert => {
                    const div = document.createElement('div');
                    div.className = `alert ${alert.status === 'ALARM' ? 'alarm' : alert.status === 'WARN' ? 'warning' : 'normal'}`;
                    div.innerHTML = `
                        <strong>${alert.status} - ${alert.sensor}</strong><br>
                        Value: ${alert.value} | Score: ${alert.score}<br>
                        <small>${alert.timestamp}</small>
                    `;
                    container.appendChild(div);
                });
            } else {
                document.getElementById('alertsContainer').innerHTML = 
                    '<div class="alert normal"><strong>✅ All Systems Normal</strong></div>';
            }
            
            // Update sensor readings
            if (data.sensor_readings) {
                const container = document.getElementById('sensorReadings');
                container.innerHTML = '';
                data.sensor_readings.forEach(reading => {
                    const div = document.createElement('div');
                    div.className = 'sensor-reading';
                    div.innerHTML = `
                        <div style="display: flex; align-items: center;">
                            <div class="status-indicator status-${reading.status.toLowerCase()}"></div>
                            <span>${reading.sensor}:</span>
                        </div>
                        <span class="sensor-value">${reading.value} ${reading.unit}</span>
                    `;
                    container.appendChild(div);
                });
            }
        }

        function addMessage(message) {
            const feed = document.getElementById('mqttFeed');
            const div = document.createElement('div');
            div.className = 'message';
            if (message.includes('🔴')) div.className += ' alarm';
            else if (message.includes('🟡')) div.className += ' warning';
            div.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
            feed.appendChild(div);
            feed.scrollTop = feed.scrollHeight;
        }

        function sendTest(scenario) {
            if (websocket && websocket.readyState === WebSocket.OPEN) {
                websocket.send(JSON.stringify({
                    type: 'test',
                    scenario: scenario
                }));
                addMessage(`🧪 Sent test scenario: ${scenario}`);
            } else {
                addMessage('❌ WebSocket not connected');
            }
        }

        // Initialize
        connectWebSocket();
        
        // Add some initial demo messages
        setTimeout(() => {
            addMessage('🏭 Starting factory simulation...');
            addMessage('🔧 Monitoring 3 extrusion machines');
            addMessage('📊 AI models loaded successfully');
        }, 1000);
    </script>
</body>
</html>
"""

@app.get("/")
async def root():
    return {"message": "🏭 AI Factory Monitoring System", "version": "1.0.0"}

@app.get("/dashboard")
async def dashboard():
    return HTMLResponse(content=HTML_DASHBOARD)

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial data
        await websocket.send_json(live_data)
        
        while True:
            # Wait for messages (keep connection alive)
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                if message.get('type') == 'test':
                    # Handle test scenarios
                    scenario = message.get('scenario', 'normal')
                    handle_test_scenario(scenario)
            except:
                pass
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

def handle_test_scenario(scenario: str):
    """Handle different test scenarios"""
    if scenario == "critical":
        # Critical failure
        alert = {
            "sensor": "Pressure",
            "value": "50 psi",
            "status": "ALARM", 
            "score": 0.98,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
        live_data["recent_alerts"].insert(0, alert)
        live_data["anomalies_detected"] += 1
        live_data["mqtt_messages"].append(f"🔴 CRITICAL: Pressure dropped to 50 psi (ALARM)")
        
    elif scenario == "warning":
        # Warning condition
        alert = {
            "sensor": "Temperature", 
            "value": "285 °C",
            "status": "WARN",
            "score": 0.76,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
        live_data["recent_alerts"].insert(0, alert)
        live_data["anomalies_detected"] += 1
        live_data["mqtt_messages"].append(f"🟡 WARNING: Temperature high at 285°C")
        
    elif scenario == "normal":
        # Normal operation
        live_data["mqtt_messages"].append(f"🟢 NORMAL: All sensors operating within range")
        
    elif scenario == "drift":
        # Gradual drift
        live_data["mqtt_messages"].append(f"📈 DRIFT: Pressure gradually increasing + monitoring")
        
    # Keep only latest messages
    live_data["mqtt_messages"] = live_data["mqtt_messages"][-20:]
    live_data["recent_alerts"] = live_data["recent_alerts"][:5]

async def background_data_generator():
    """Generate realistic factory data in background"""
    while True:
        try:
            # Simulate incoming MQTT messages
            live_data["messages_received"] += random.randint(1, 3)
            live_data["predictions_made"] += random.randint(1, 2)
            
            # Occasionally generate random alerts (5% chance)
            if random.random() < 0.05:
                sensors = ["Pressure", "Temperature", "Motor Current", "Vibration"]
                problems = [
                    ("slightly high", "WARN", 0.72),
                    ("slightly low", "WARN", 0.68), 
                    ("spike detected", "WARN", 0.81)
                ]
                
                sensor = random.choice(sensors)
                problem, status, score = random.choice(problems)
                
                alert = {
                    "sensor": sensor,
                    "value": f"{problem}",
                    "status": status,
                    "score": score,
                    "timestamp": datetime.now().strftime("%H:%M:%S")
                }
                live_data["recent_alerts"].insert(0, alert)
                live_data["anomalies_detected"] += 1
                live_data["mqtt_messages"].append(f"🟡 {sensor} {problem} - AI monitoring")
            
            # Normal operation messages (95% of time)
            else:
                messages = [
                    "🟢 Pressure: 105.2 psi (Normal)",
                    "🟢 Temperature: 210.5°C (Normal)", 
                    "🟢 Motor Current: 12.3A (Normal)",
                    "🟢 Vibration: 2.1 m/s² (Normal)",
                    "📊 AI analyzing sensor patterns...",
                    "🔧 System health: Optimal",
                    "🏭 Machine 1: Running smoothly",
                    "🏭 Machine 2: Operating normally"
                ]
                live_data["mqtt_messages"].append(random.choice(messages))
            
            # Update sensor readings with realistic values
            live_data["sensor_readings"] = [
                {
                    "sensor": "Pressure",
                    "value": f"{105 + random.uniform(-2, 2):.1f}",
                    "status": "OK",
                    "unit": "psi"
                },
                {
                    "sensor": "Temperature", 
                    "value": f"{210 + random.uniform(-1, 1):.1f}",
                    "status": "OK", 
                    "unit": "°C"
                },
                {
                    "sensor": "Motor Current",
                    "value": f"{12 + random.uniform(-0.3, 0.3):.1f}",
                    "status": "OK",
                    "unit": "A"
                }
            ]
            
            # Broadcast to all connected clients
            await manager.broadcast(live_data)
            
            # Keep lists manageable
            live_data["mqtt_messages"] = live_data["mqtt_messages"][-15:]
            live_data["recent_alerts"] = live_data["recent_alerts"][:5]
            
            await asyncio.sleep(2)  # Update every 2 seconds
            
        except Exception as e:
            logger.error(f"Background data error: {e}")
            await asyncio.sleep(5)

@app.on_event("startup")
async def startup_event():
    # Start background data generator
    asyncio.create_task(background_data_generator())
    logger.info("🚀 AI Factory Monitoring Dashboard Started")
    logger.info("🌐 Dashboard available at: http://localhost:8000/dashboard")

if __name__ == "__main__":
    print("🚀 Starting AI Factory Monitoring System...")
    print("🌐 Dashboard: http://localhost:8000/dashboard")
    print("🔧 Health: http://localhost:8000/health")
    print("📊 Live data: WebSocket connected automatically")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")