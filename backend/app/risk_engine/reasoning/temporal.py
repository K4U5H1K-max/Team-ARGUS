"""
Temporal Reasoning Module.

Leverages Redis Sorted Sets to maintain rolling time windows of events (e.g., sensor telemetry, 
alarms) to detect trends (rising gas, repeated violations) over time.
"""

import time
from redis.asyncio import Redis

from app.risk_engine.evidence.graph import ReasoningGraph, TemporalTrend


class TemporalReasoner:
    """
    Evaluates temporal patterns and time-series trends using Redis.
    """
    def __init__(self, redis: Redis) -> None:
        self.redis = redis
        self.window_seconds = 300  # 5 minute rolling window

    async def record_value(self, entity_id: str, metric: str, value: float) -> None:
        """Record a time-series data point."""
        key = f"temporal:{entity_id}:{metric}"
        now = time.time()
        # Add to sorted set: score=timestamp, member=timestamp:value
        await self.redis.zadd(key, {f"{now}:{value}": now})
        # Prune old data outside window
        await self.redis.zremrangebyscore(key, "-inf", now - self.window_seconds)

    async def evaluate_trend(self, entity_id: str, metric: str) -> TemporalTrend | None:
        """Evaluate the trend for a specific metric over the rolling window."""
        key = f"temporal:{entity_id}:{metric}"
        now = time.time()
        
        # Ensure we only look at the window
        await self.redis.zremrangebyscore(key, "-inf", now - self.window_seconds)
        
        # Fetch all remaining points
        data = await self.redis.zrange(key, 0, -1)
        if len(data) < 2:
            return None
            
        # Parse points
        points = []
        for item in data:
            if isinstance(item, bytes):
                item = item.decode('utf-8')
            t_str, v_str = item.split(":")
            points.append((float(t_str), float(v_str)))
            
        # Sort by time just to be safe
        points.sort(key=lambda x: x[0])
        
        first_val = points[0][1]
        last_val = points[-1][1]
        
        rate_of_change = last_val - first_val
        if rate_of_change > 0:
            trend_dir = "RISING"
        elif rate_of_change < 0:
            trend_dir = "FALLING"
        else:
            trend_dir = "STABLE"
            
        return TemporalTrend(
            entity_id=entity_id,
            metric=metric,
            trend=trend_dir,
            rate_of_change=rate_of_change
        )

    async def process(self, graph: ReasoningGraph) -> None:
        """
        Extract numeric values from the changeset, record them, and evaluate trends.
        """
        for change in graph.changeset.changes:
            # E.g., Sensor readings
            if change.entity_type == "Sensor":
                val = change.payload.get("current_value")
                typ = change.payload.get("sensor_type", "unknown")
                if val is not None:
                    try:
                        f_val = float(val)
                        await self.record_value(change.entity_id, typ, f_val)
                        trend = await self.evaluate_trend(change.entity_id, typ)
                        if trend:
                            graph.add_temporal(trend)
                    except ValueError:
                        pass
