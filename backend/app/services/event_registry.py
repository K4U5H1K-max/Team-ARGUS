"""
Event Registry — maps event sources to their normalisers and valid event types.

The registry uses a class-level dictionary to store registrations so the
mappings persist across instantiations and are accessible as class methods.
This is intentional — the registry is a singleton by design.

New event sources are registered by calling ``EventRegistry.register()``
in ``app/services/registry_setup.py`` during application startup. No
modification to this module is required to add a new source.

Design pattern: Service Locator / Registry.
"""

import structlog

from app.schemas.events.base import EventSource
from app.services.normalizers.base import BaseNormalizer

logger = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# Valid event type sets per source
# These are the only string values accepted in each source's event_type field.
# ---------------------------------------------------------------------------

SENSOR_EVENT_TYPES: frozenset[str] = frozenset({
    "temperature_reading",
    "pressure_reading",
    "flow_rate_reading",
    "level_reading",
    "vibration_reading",
    "gas_concentration_reading",
    "humidity_reading",
    "voltage_reading",
    "current_reading",
    "power_reading",
    "threshold_breach",
    "sensor_fault",
    "sensor_offline",
})

SCADA_EVENT_TYPES: frozenset[str] = frozenset({
    "tag_change",
    "alarm_raised",
    "alarm_cleared",
    "alarm_acknowledged",
    "setpoint_change",
    "operator_action",
    "controller_fault",
    "communication_loss",
})

PERMIT_EVENT_TYPES: frozenset[str] = frozenset({
    "permit_created",
    "permit_submitted",
    "permit_approved",
    "permit_rejected",
    "permit_activated",
    "permit_suspended",
    "permit_resumed",
    "permit_closed",
    "permit_expired",
    "permit_cancelled",
})

MAINTENANCE_EVENT_TYPES: frozenset[str] = frozenset({
    "work_order_created",
    "work_order_assigned",
    "work_order_started",
    "work_order_on_hold",
    "work_order_completed",
    "work_order_closed",
    "work_order_cancelled",
    "inspection_scheduled",
    "inspection_completed",
    "breakdown_reported",
    "parts_requested",
})

SHIFT_EVENT_TYPES: frozenset[str] = frozenset({
    "shift_started",
    "shift_handover",
    "shift_ended",
    "incident_reported",
    "production_update",
    "safety_briefing",
})

WORKER_LOCATION_EVENT_TYPES: frozenset[str] = frozenset({
    "zone_entry",
    "zone_exit",
    "muster_checkin",
    "location_update",
    "lone_worker_checkin",
    "panic_alarm",
    "access_denied",
    "unauthorised_zone_access",
})

CCTV_EVENT_TYPES: frozenset[str] = frozenset({
    "person_detected",
    "ppe_violation",
    "ppe_compliant",
    "intrusion_detected",
    "fire_detected",
    "smoke_detected",
    "crowd_detected",
    "vehicle_detected",
    "fall_detected",
    "abandoned_object",
    "loitering_detected",
})


class EventRegistry:
    """
    Registry of all supported event sources and their normalisers.

    Responsibilities:
    - Maps each ``EventSource`` to a normaliser class.
    - Maps each ``EventSource`` to its set of valid event type strings.
    - Validates event types at ingestion time.
    - Provides normaliser instances on demand.

    Usage::

        normaliser = EventRegistry.get_normaliser(EventSource.IOT_SENSOR)
        event = normaliser.normalize(request, received_at)
    """

    _normalisers: dict[EventSource, type[BaseNormalizer]] = {}
    _event_types: dict[EventSource, frozenset[str]] = {}

    @classmethod
    def register(
        cls,
        source: EventSource,
        normaliser_class: type[BaseNormalizer],
        event_types: frozenset[str],
    ) -> None:
        """
        Register an event source with its normaliser and valid event types.

        Args:
            source: The ``EventSource`` enum member to register.
            normaliser_class: The normaliser class (not instance) for this source.
            event_types: Frozenset of valid event type strings for this source.
        """
        cls._normalisers[source] = normaliser_class
        cls._event_types[source] = event_types

        logger.debug(
            "event_source_registered",
            source=source.value,
            normaliser=normaliser_class.__name__,
            event_type_count=len(event_types),
        )

    @classmethod
    def get_normaliser(cls, source: EventSource) -> BaseNormalizer:
        """
        Return a fresh normaliser instance for the given source.

        Args:
            source: The source to look up.

        Returns:
            An instantiated ``BaseNormalizer`` subclass.

        Raises:
            ValueError: If no normaliser is registered for this source.
        """
        normaliser_class = cls._normalisers.get(source)
        if normaliser_class is None:
            raise ValueError(
                f"No normaliser registered for source '{source.value}'. "
                f"Registered sources: {[s.value for s in cls._normalisers]}"
            )
        return normaliser_class()

    @classmethod
    def is_valid_event_type(cls, source: EventSource, event_type: str) -> bool:
        """
        Return True if ``event_type`` is a valid type for ``source``.

        Args:
            source: The event source.
            event_type: The event type string to validate.

        Returns:
            ``True`` if the event type is registered, ``False`` otherwise.
        """
        return event_type in cls._event_types.get(source, frozenset())

    @classmethod
    def get_valid_event_types(cls, source: EventSource) -> frozenset[str]:
        """
        Return the complete set of valid event types for a source.

        Args:
            source: The event source.

        Returns:
            A frozenset of valid event type strings.
        """
        return cls._event_types.get(source, frozenset())

    @classmethod
    def registered_sources(cls) -> list[EventSource]:
        """
        Return all currently registered event sources.

        Returns:
            List of ``EventSource`` enum members that have been registered.
        """
        return list(cls._normalisers.keys())

    @classmethod
    def is_registered(cls, source: EventSource) -> bool:
        """Return True if the source has a registered normaliser."""
        return source in cls._normalisers
