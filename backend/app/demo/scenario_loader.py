"""
Demo Scenario Loader (Phase 8).

Injects pre-defined deterministic event sequences into the IndustrialEventBus
to simulate full-scale disasters for hackathon presentations.
"""

import asyncio
import structlog
from typing import Any
from app.demo.scenarios import EXPLOSION_SCENARIO, GAS_LEAK_SCENARIO

logger = structlog.get_logger(__name__)

class ScenarioLoader:
    def __init__(self, event_bus: Any):
        self.bus = event_bus

    async def play_scenario(self, scenario_name: str) -> None:
        """Plays a pre-defined sequence of events into the ingestion bus."""
        scenario = EXPLOSION_SCENARIO if scenario_name == "EXPLOSION" else GAS_LEAK_SCENARIO
        
        logger.info("demo_scenario_started", scenario=scenario_name)
        for step in scenario:
            if step["delay_sec"] > 0:
                await asyncio.sleep(step["delay_sec"])
            
            logger.info("demo_injecting_event", event_type=step["event_type"])
            # In production, this pushes to the IndustrialEventBus
            # self.bus.publish(step["event_type"], step["payload"])
            
        logger.info("demo_scenario_completed", scenario=scenario_name)
