import pytest

from app.spatial_intelligence.heatmap import HeatmapComposer, HeatmapLayer, HeatmapPoint


def test_compose_heatmap():
    composer = HeatmapComposer()
    
    gas_layer = HeatmapLayer(
        layer_name="gas",
        points=[
            HeatmapPoint(longitude=10.1234, latitude=20.1234, intensity=5.0),
            HeatmapPoint(longitude=10.12345, latitude=20.12341, intensity=2.0), # Will snap to same grid at 4 decimal places
        ]
    )
    
    worker_layer = HeatmapLayer(
        layer_name="worker",
        points=[
            HeatmapPoint(longitude=10.1234, latitude=20.1234, intensity=1.0),
            HeatmapPoint(longitude=10.9999, latitude=20.9999, intensity=1.0),
        ]
    )
    
    weights = {"gas": 2.0, "worker": 1.0}
    
    composite = composer.compose("plant-1", [gas_layer, worker_layer], weights)
    
    assert composite.plant_id == "plant-1"
    
    # Gas points: 5.0 and 2.0 snap to same grid. Weighted: (5.0 + 2.0) * 2.0 = 14.0
    # Worker point: 1.0 snaps to same grid. Weighted: 1.0 * 1.0 = 1.0
    # Total for 10.1234, 20.1234 = 15.0
    
    assert len(composite.composite_points) == 2
    
    for pt in composite.composite_points:
        if pt.longitude == 10.1234 and pt.latitude == 20.1234:
            assert pt.intensity == 15.0
        elif pt.longitude == 10.9999 and pt.latitude == 20.9999:
            assert pt.intensity == 1.0
        else:
            pytest.fail("Unexpected point in composite heatmap")
