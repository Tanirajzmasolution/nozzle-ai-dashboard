
## **2. docs/DATA_README.md**

```markdown
# Data Sources and Mapping Specification
## Nozzle Degradation Service

## Primary Data Source

### Extrusion Process Dataset
The service uses synthetic extrusion process data representing normal operation patterns, modeled after real industrial extrusion processes.

### Data Generation Methodology
Synthetic data is generated to simulate healthy extrusion operation with realistic:
- **Seasonal patterns** (process cycles)
- **Sensor correlations** (pressure-temperature relationships)  
- **Normal noise** (sensor measurement variations)
- **Process variations** (normal operating range fluctuations)

## Sensor Specifications

### Canonical Sensor Mapping
| Physical Sensor | Canonical Name | Units | Normal Range | Critical Limits | Description |
|-----------------|----------------|-------|--------------|-----------------|-------------|
| Nozzle Pressure | `pressure` | bar | 100-150 bar | 0-200 bar | Hydraulic pressure at extrusion nozzle |
| Melt Temperature | `temperature` | °C | 175-195 °C | 0-300 °C | Polymer melt temperature |
| Material Flow Rate | `flow_rate` | L/min | 40-50 L/min | 0-100 L/min | Throughput measurement |
| Drive Motor Current | `motor_current` | A | 10-15 A | 0-25 A | Main extruder motor load |
| Mechanical Vibration | `vibration` | mm/s | 1.5-2.5 mm/s | 0-10 mm/s | Vibration intensity |

### Field Mappings from Source Data
| Source Field | Canonical Name | Transformation | Notes |
|--------------|----------------|----------------|-------|
| Air temperature [K] | `temperature` | K → °C: `value - 273.15` | Process temperature |
| Process temperature [K] | `process_temp` | K → °C: `value - 273.15` | Secondary temperature |
| Rotational speed [rpm] | `rotational_speed` | Direct mapping | Screw rotation speed |
| Torque [Nm] | `torque` | Direct mapping | Motor torque |
| Tool wear [min] | `tool_wear` | Direct mapping | Cumulative wear time |

## Data Characteristics

### Temporal Properties
- **Sampling Frequency**: 1 Hz (1 sample per second)
- **Window Size**: 60 seconds for feature extraction
- **Data Continuity**: Continuous real-time streaming
- **Timestamp Format**: ISO 8601 (YYYY-MM-DDTHH:MM:SSZ)

### Statistical Properties (Normal Operation)
| Sensor | Mean | Standard Deviation | Minimum | Maximum | Trend |
|--------|------|-------------------|---------|---------|-------|
| Pressure | 120.5 bar | ±3.2 bar | 110.1 bar | 135.2 bar | Stable |
| Temperature | 180.8 °C | ±2.1 °C | 175.2 °C | 190.5 °C | Stable |
| Flow Rate | 45.2 L/min | ±1.5 L/min | 41.8 L/min | 49.1 L/min | Stable |
| Motor Current | 12.3 A | ±0.8 A | 10.5 A | 14.2 A | Stable |
| Vibration | 2.1 mm/s | ±0.3 mm/s | 1.5 mm/s | 2.8 mm/s | Stable |

## Data Validation Rules

### Input Validation
```python
VALIDATION_RULES = {
    "pressure": {
        "required": True,
        "type": "float",
        "range": [0, 200],
        "description": "Nozzle pressure in bar"
    },
    "temperature": {
        "required": True, 
        "type": "float",
        "range": [0, 300],
        "description": "Melt temperature in °C"
    },
    "flow_rate": {
        "required": True,
        "type": "float", 
        "range": [0, 100],
        "description": "Flow rate in L/min"
    },
    "motor_current": {
        "required": True,
        "type": "float",
        "range": [0, 25],
        "description": "Motor current in Amps"
    },
    "vibration": {
        "required": True,
        "type": "float",
        "range": [0, 10],
        "description": "Vibration in mm/s"
    }
}