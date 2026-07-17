"""
Demo Scenarios (Phase 8).

Defines the exact event sequences for high-impact hackathon demos.
"""

EXPLOSION_SCENARIO = [
    {"delay_sec": 0, "event_type": "GasSensorReading", "payload": {"sensor_id": "G14", "value": 45, "zone": "Zone-A"}},
    {"delay_sec": 2, "event_type": "WorkerMovement", "payload": {"worker_id": "W12", "location": "Zone-A"}},
    {"delay_sec": 2, "event_type": "PermitStatusChange", "payload": {"permit_id": "P-HotWork", "status": "ACTIVE", "zone": "Zone-A"}},
    {"delay_sec": 4, "event_type": "GasSensorReading", "payload": {"sensor_id": "G14", "value": 85, "zone": "Zone-A"}}
]

GAS_LEAK_SCENARIO = [
    {"delay_sec": 0, "event_type": "GasSensorReading", "payload": {"sensor_id": "G22", "value": 20, "zone": "Zone-C"}},
    {"delay_sec": 3, "event_type": "GasSensorReading", "payload": {"sensor_id": "G22", "value": 95, "zone": "Zone-C"}}
]
