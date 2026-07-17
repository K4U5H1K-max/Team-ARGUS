import pytest

from app.digital_twin.entities.plant import Plant
from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.entities.zone import Zone


def test_plant_mutation():
    plant = Plant(id="plant-1", name="Main Plant")
    assert plant.version == 1
    
    plant.update_status("maintenance")
    assert plant.status == "maintenance"
    assert plant.version == 2
    
    plant.add_zone("zone-1")
    assert "zone-1" in plant.zone_ids
    assert plant.version == 3
    
    # Adding same zone should not bump version
    plant.add_zone("zone-1")
    assert plant.version == 3


def test_zone_mutation():
    zone = Zone(id="zone-1", plant_id="plant-1", name="Hazard Zone")
    assert zone.risk_level == "low"
    
    zone.update_risk_level("high")
    assert zone.risk_level == "high"
    assert zone.version == 2
    
    zone.add_worker("w-1")
    assert "w-1" in zone.worker_ids
    assert zone.version == 3


def test_sensor_mutation():
    sensor = Sensor(id="sensor-1", plant_id="plant-1", zone_id="zone-1", sensor_type="temperature")
    assert sensor.status == "online"
    assert sensor.current_value is None
    
    sensor.update_reading(45.5, "C", "good")
    assert sensor.current_value == 45.5
    assert sensor.status == "online"
    assert sensor.version == 2
    
    sensor.set_fault("ERR_123")
    assert sensor.status == "fault"
    assert sensor.metadata["fault_code"] == "ERR_123"
    assert sensor.version == 3
