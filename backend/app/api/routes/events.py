"""
Event ingestion API routes for the ARGUS backend.

Implements all 9 event endpoints:
- POST /api/v1/events/sensor
- POST /api/v1/events/scada
- POST /api/v1/events/permit
- POST /api/v1/events/maintenance
- POST /api/v1/events/shift
- POST /api/v1/events/worker-location
- POST /api/v1/events/cctv
- GET  /api/v1/events/{event_id}
- GET  /api/v1/events

All POST endpoints follow the same contract:
  Receive validated body → pass to EventIngestionService → return 201 with EventResponse.

Routes contain NO business logic. All orchestration is in EventIngestionService.
"""

import uuid
from datetime import datetime
from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.schemas.common import APIResponse, PaginatedResponse
from app.schemas.events.base import (
    EventResponse,
    EventSeverity,
    EventSource,
    EventStatus,
)
from app.schemas.events.cctv import CCTVEventRequest
from app.schemas.events.maintenance import MaintenanceEventRequest
from app.schemas.events.permit import PermitEventRequest
from app.schemas.events.scada import SCADAEventRequest
from app.schemas.events.sensor import SensorEventRequest
from app.schemas.events.shift import ShiftEventRequest
from app.schemas.events.worker_location import WorkerLocationEventRequest
from app.services.event_ingestion import EventIngestionService

logger = structlog.get_logger(__name__)

router = APIRouter(tags=["Events"])

# ---------------------------------------------------------------------------
# Dependency: EventIngestionService scoped to request
# ---------------------------------------------------------------------------


async def get_ingestion_service(
    session: AsyncSession = Depends(get_db),
) -> EventIngestionService:
    """Provide a request-scoped EventIngestionService instance."""
    return EventIngestionService(session)


IngestionServiceDep = Annotated[EventIngestionService, Depends(get_ingestion_service)]


# ===========================================================================
# POST endpoints — one per event source
# ===========================================================================


@router.post(
    "/sensor",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest an IoT Sensor event",
    description=(
        "Accepts a validated IoT sensor reading and runs it through the full "
        "ARGUS ingestion pipeline: validate → normalise → route → persist."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_sensor_event(
    body: SensorEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest an IoT sensor reading event."""
    event = await service.ingest_event(body, EventSource.IOT_SENSOR)
    return APIResponse(
        success=True,
        message="Sensor event ingested successfully.",
        data=event,
    )


@router.post(
    "/scada",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a SCADA system event",
    description=(
        "Accepts a validated SCADA tag-change or alarm event and runs it "
        "through the ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_scada_event(
    body: SCADAEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a SCADA system event."""
    event = await service.ingest_event(body, EventSource.SCADA)
    return APIResponse(
        success=True,
        message="SCADA event ingested successfully.",
        data=event,
    )


@router.post(
    "/permit",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a Permit-to-Work event",
    description=(
        "Accepts a validated Permit-to-Work lifecycle event (creation, "
        "approval, rejection, closure, etc.) and runs it through the "
        "ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_permit_event(
    body: PermitEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a Permit-to-Work event."""
    event = await service.ingest_event(body, EventSource.PERMIT_TO_WORK)
    return APIResponse(
        success=True,
        message="Permit event ingested successfully.",
        data=event,
    )


@router.post(
    "/maintenance",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a Maintenance event",
    description=(
        "Accepts a validated maintenance work order lifecycle event and "
        "runs it through the ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_maintenance_event(
    body: MaintenanceEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a maintenance work order event."""
    event = await service.ingest_event(body, EventSource.MAINTENANCE)
    return APIResponse(
        success=True,
        message="Maintenance event ingested successfully.",
        data=event,
    )


@router.post(
    "/shift",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a Shift Log event",
    description=(
        "Accepts a validated shift log event (start, handover, end) and "
        "runs it through the ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_shift_event(
    body: ShiftEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a shift log event."""
    event = await service.ingest_event(body, EventSource.SHIFT_LOG)
    return APIResponse(
        success=True,
        message="Shift event ingested successfully.",
        data=event,
    )


@router.post(
    "/worker-location",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a Worker Location event",
    description=(
        "Accepts a validated worker location or access control event "
        "(zone entry/exit, muster check-in, panic alarm) and runs it "
        "through the ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_worker_location_event(
    body: WorkerLocationEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a worker location event."""
    event = await service.ingest_event(body, EventSource.WORKER_LOCATION)
    return APIResponse(
        success=True,
        message="Worker location event ingested successfully.",
        data=event,
    )


@router.post(
    "/cctv",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a CCTV Analytics event",
    description=(
        "Accepts a validated CCTV analytics detection event (PPE violation, "
        "fire/smoke, intrusion, person detection) and runs it through the "
        "ARGUS ingestion pipeline."
    ),
    responses={
        201: {"description": "Event successfully ingested and persisted."},
        422: {"description": "Validation error — malformed request body."},
        500: {"description": "Internal pipeline error."},
    },
)
async def ingest_cctv_event(
    body: CCTVEventRequest,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Ingest a CCTV analytics detection event."""
    event = await service.ingest_event(body, EventSource.CCTV)
    return APIResponse(
        success=True,
        message="CCTV event ingested successfully.",
        data=event,
    )


# ===========================================================================
# GET endpoints
# ===========================================================================


@router.get(
    "/{event_id}",
    response_model=APIResponse[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="Retrieve a single event by ID",
    description="Returns the full event record for the given UUID.",
    responses={
        200: {"description": "Event found and returned."},
        404: {"description": "No event found with the given ID."},
    },
)
async def get_event(
    event_id: uuid.UUID,
    service: IngestionServiceDep,
) -> APIResponse[EventResponse]:
    """Retrieve a persisted event by its UUID."""
    event = await service.get_event(event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID '{event_id}' was not found.",
        )

    return APIResponse(
        success=True,
        message="Event retrieved successfully.",
        data=event,
    )


@router.get(
    "",
    response_model=PaginatedResponse[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="List events with optional filtering",
    description=(
        "Returns a paginated list of industrial events. Supports filtering by "
        "source, event_type, plant_id, zone_id, time range, status, and severity."
    ),
)
async def list_events(
    service: IngestionServiceDep,
    source: Annotated[
        EventSource | None,
        Query(description="Filter by event source."),
    ] = None,
    event_type: Annotated[
        str | None,
        Query(description="Filter by event type string."),
    ] = None,
    plant_id: Annotated[
        str | None,
        Query(description="Filter by plant identifier."),
    ] = None,
    zone_id: Annotated[
        str | None,
        Query(description="Filter by zone identifier."),
    ] = None,
    from_timestamp: Annotated[
        datetime | None,
        Query(description="Include events at or after this UTC timestamp."),
    ] = None,
    to_timestamp: Annotated[
        datetime | None,
        Query(description="Include events at or before this UTC timestamp."),
    ] = None,
    event_status: Annotated[
        EventStatus | None,
        Query(alias="status", description="Filter by pipeline processing status."),
    ] = None,
    severity: Annotated[
        EventSeverity | None,
        Query(description="Filter by severity level."),
    ] = None,
    limit: Annotated[
        int,
        Query(ge=1, le=200, description="Maximum number of results per page."),
    ] = 50,
    offset: Annotated[
        int,
        Query(ge=0, description="Number of records to skip (for pagination)."),
    ] = 0,
) -> PaginatedResponse[EventResponse]:
    """List events with filtering and pagination."""
    result = await service.list_events(
        source=source,
        event_type=event_type,
        plant_id=plant_id,
        zone_id=zone_id,
        from_timestamp=from_timestamp,
        to_timestamp=to_timestamp,
        status=event_status,
        severity=severity,
        limit=limit,
        offset=offset,
    )

    return PaginatedResponse(
        success=True,
        message=f"Retrieved {len(result['items'])} event(s).",
        data=result["items"],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )
