#!/usr/bin/env python3
"""
Travel Itinerary REST API Server
Full-featured API for managing travel itineraries with granular access control.
"""

from __future__ import annotations
import logging
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any, Union, Literal, Set
from uuid import UUID
from enum import Enum

from fastapi import FastAPI, HTTPException, Query, Path, Body, Depends, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

# Import our itinerary models (from travel_itinerary.py)
from travel_itinerary import (
    ItineraryManager,
    Itinerary,
    ItineraryStatus,
    Traveler,
    TravelerType,
    Segment,
    SegmentType,
    SegmentStatus,
    FlightSegment,
    HotelSegment,
    MeetingSegment,
    ActivitySegment,
    TransferSegment,
    CustomSegment,
    Location,
    Company,
    Money,
    Address,
    LoyaltyProgram,
    TravelPreferences,
    ValidationResult
)

# Import Pydantic models after travel_itinerary to avoid conflicts
from pydantic import BaseModel, Field, ConfigDict, field_validator

# ============== API Models ==============

class APIResponse(BaseModel):
    """Standard API response wrapper"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
    errors: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None


class ItinerarySummary(BaseModel):
    """Lightweight itinerary summary for list views"""
    id: UUID
    title: str
    status: ItineraryStatus
    start_date: date
    end_date: date
    traveler_count: int
    segment_count: int
    total_price: Optional[Money] = None
    trip_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    version: int


class ItineraryFilter(BaseModel):
    """Filters for searching itineraries"""
    status: Optional[ItineraryStatus] = None
    trip_type: Optional[Literal["LEISURE", "BUSINESS", "MIXED"]] = None
    start_date_from: Optional[date] = None
    start_date_to: Optional[date] = None
    end_date_from: Optional[date] = None
    end_date_to: Optional[date] = None
    traveler_email: Optional[str] = None
    destination: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    tags: Optional[List[str]] = None


class ItineraryPatch(BaseModel):
    """Partial update model for itineraries"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ItineraryStatus] = None
    trip_type: Optional[Literal["LEISURE", "BUSINESS", "MIXED"]] = None
    cost_center: Optional[str] = None
    project_code: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class SegmentPatch(BaseModel):
    """Partial update model for segments"""
    status: Optional[SegmentStatus] = None
    confirmation_number: Optional[str] = None
    notes: Optional[str] = None
    total_price: Optional[Money] = None
    metadata: Optional[Dict[str, Any]] = None


class SegmentReorder(BaseModel):
    """Request model for reordering segments"""
    segment_ids: List[UUID] = Field(..., min_length=1)
    strategy: Literal["manual", "chronological"] = "manual"


class TravelerUpdate(BaseModel):
    """Update model for travelers"""
    email: Optional[str] = None
    phone: Optional[str] = None
    loyalty_programs: Optional[List[LoyaltyProgram]] = None
    special_requests: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class ViewOptions(BaseModel):
    """Options for controlling what data to return"""
    include_segments: bool = True
    include_travelers: bool = True
    include_metadata: bool = False
    include_preferences: bool = False
    include_financial: bool = True
    fields: Optional[Set[str]] = None  # Specific fields to include


class PaginationParams(BaseModel):
    """Pagination parameters"""
    offset: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
    sort_by: Literal["created_at", "updated_at", "start_date", "title"] = "updated_at"
    sort_order: Literal["asc", "desc"] = "desc"


# ============== Rebuild Models ==============
# Rebuild Pydantic models to resolve forward references
APIResponse.model_rebuild()
ItinerarySummary.model_rebuild()
ItineraryFilter.model_rebuild()
ItineraryPatch.model_rebuild()
SegmentPatch.model_rebuild()
SegmentReorder.model_rebuild()
TravelerUpdate.model_rebuild()
ViewOptions.model_rebuild()
PaginationParams.model_rebuild()

# ============== API Server ==============

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Travel Itinerary API",
    description="Complete REST API for managing travel itineraries",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize manager (singleton)
manager = ItineraryManager()


# ============== Dependency Functions ==============

def get_pagination(
    offset: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of items to return"),
    sort_by: str = Query("updated_at", description="Field to sort by"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)")
) -> PaginationParams:
    """Parse pagination parameters"""
    return PaginationParams(
        offset=offset,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order
    )


def get_view_options(
    include_segments: bool = Query(True, description="Include segments in response"),
    include_travelers: bool = Query(True, description="Include travelers in response"),
    include_metadata: bool = Query(False, description="Include metadata fields"),
    include_preferences: bool = Query(False, description="Include preferences"),
    include_financial: bool = Query(True, description="Include financial information"),
    fields: Optional[str] = Query(None, description="Comma-separated list of fields to include")
) -> ViewOptions:
    """Parse view options"""
    return ViewOptions(
        include_segments=include_segments,
        include_travelers=include_travelers,
        include_metadata=include_metadata,
        include_preferences=include_preferences,
        include_financial=include_financial,
        fields=set(fields.split(",")) if fields else None
    )


# ============== Helper Functions ==============

def apply_view_options(itinerary: Itinerary, options: ViewOptions) -> Dict[str, Any]:
    """Apply view options to filter itinerary data"""
    data = itinerary.model_dump(mode='json')
    
    # Remove fields based on options
    if not options.include_segments:
        data.pop('segments', None)
    if not options.include_travelers:
        data.pop('travelers', None)
    if not options.include_metadata:
        data.pop('metadata', None)
        if 'segments' in data:
            for seg in data['segments']:
                seg.pop('metadata', None)
    if not options.include_preferences:
        data.pop('preferences', None)
    if not options.include_financial:
        data.pop('total_price', None)
        data.pop('currency', None)
        if 'segments' in data:
            for seg in data['segments']:
                seg.pop('price', None)
                seg.pop('total_price', None)
    
    # Apply field filtering if specified
    if options.fields:
        filtered = {}
        for field in options.fields:
            if field in data:
                filtered[field] = data[field]
        data = filtered
    
    return data


def create_summary(itinerary: Itinerary) -> ItinerarySummary:
    """Create a summary view of an itinerary"""
    return ItinerarySummary(
        id=itinerary.id,
        title=itinerary.title,
        status=itinerary.status,
        start_date=itinerary.start_date,
        end_date=itinerary.end_date,
        traveler_count=len(itinerary.travelers),
        segment_count=len(itinerary.segments),
        total_price=itinerary.total_price,
        trip_type=itinerary.trip_type,
        created_at=itinerary.created_at,
        updated_at=itinerary.updated_at,
        version=itinerary.version
    )


# ============== ROOT & HEALTH ==============

@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "name": "Travel Itinerary API",
        "version": "1.0.0",
        "endpoints": {
            "documentation": "/docs",
            "health": "/health",
            "itineraries": "/api/v1/itineraries"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "travel-itinerary-api"
    }


# ============== ITINERARY ENDPOINTS ==============

@app.get("/api/v1/itineraries", response_model=APIResponse, tags=["Itineraries"])
async def list_itineraries(
    pagination: PaginationParams = Depends(get_pagination),
    status: Optional[ItineraryStatus] = Query(None),
    trip_type: Optional[str] = Query(None),
    start_date_from: Optional[date] = Query(None),
    start_date_to: Optional[date] = Query(None),
    traveler_email: Optional[str] = Query(None),
    summary_only: bool = Query(True, description="Return only summaries")
):
    """
    List all itineraries with optional filters.
    
    - **summary_only**: If true, returns lightweight summaries instead of full itineraries
    - **Pagination**: Use offset and limit for pagination
    - **Filtering**: Filter by status, trip type, dates, traveler email
    """
    try:
        all_ids = manager.list_itineraries()
        itineraries = []
        
        # Load and filter
        for itin_id in all_ids:
            itin = manager.get_itinerary(itin_id)
            if not itin:
                continue
            
            # Apply filters
            if status and itin.status != status:
                continue
            if trip_type and itin.trip_type != trip_type:
                continue
            if start_date_from and itin.start_date < start_date_from:
                continue
            if start_date_to and itin.start_date > start_date_to:
                continue
            if traveler_email:
                emails = {t.email for t in itin.travelers if t.email}
                if traveler_email not in emails:
                    continue
            
            itineraries.append(itin)
        
        # Sort
        reverse = pagination.sort_order == "desc"
        itineraries.sort(
            key=lambda x: getattr(x, pagination.sort_by),
            reverse=reverse
        )
        
        # Paginate
        start = pagination.offset
        end = start + pagination.limit
        paginated = itineraries[start:end]
        
        # Convert to appropriate format
        if summary_only:
            data = [create_summary(itin) for itin in paginated]
        else:
            data = paginated
        
        return APIResponse(
            success=True,
            data=data,
            metadata={
                "total": len(itineraries),
                "offset": pagination.offset,
                "limit": pagination.limit,
                "returned": len(paginated)
            }
        )
    except Exception as e:
        logger.error(f"Error listing itineraries: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/itineraries", response_model=APIResponse, status_code=status.HTTP_201_CREATED, tags=["Itineraries"])
async def create_itinerary(itinerary: Itinerary):
    """
    Create a new itinerary.
    
    Provide a complete itinerary object with at least:
    - title
    - start_date and end_date
    - at least one traveler
    """
    try:
        # Validate
        validator = manager.validator
        validation = validator.validate(itinerary)
        
        if not validation.is_valid:
            return APIResponse(
                success=False,
                message="Validation failed",
                errors=[{"code": e.code, "message": e.message} for e in validation.errors]
            )
        
        # Save
        saved_id = manager.storage.save(itinerary)
        saved = manager.get_itinerary(saved_id)
        
        return APIResponse(
            success=True,
            message="Itinerary created successfully",
            data=saved
        )
    except Exception as e:
        logger.error(f"Error creating itinerary: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/itineraries/{itinerary_id}", response_model=APIResponse, tags=["Itineraries"])
async def get_itinerary(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    options: ViewOptions = Depends(get_view_options)
):
    """
    Get a specific itinerary by ID.
    
    Use query parameters to control what data is included in the response.
    """
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        data = apply_view_options(itinerary, options)
        
        return APIResponse(
            success=True,
            data=data
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting itinerary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/v1/itineraries/{itinerary_id}", response_model=APIResponse, tags=["Itineraries"])
async def update_itinerary(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    itinerary: Itinerary = Body(..., description="Complete updated itinerary")
):
    """
    Replace an entire itinerary with a new version.
    
    This is a full replacement. For partial updates, use PATCH.
    """
    try:
        existing = manager.get_itinerary(itinerary_id)
        if not existing:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Ensure IDs match
        itinerary.id = itinerary_id
        
        # Update
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Itinerary updated",
            data=updated
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating itinerary: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.patch("/api/v1/itineraries/{itinerary_id}", response_model=APIResponse, tags=["Itineraries"])
async def patch_itinerary(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    patch: ItineraryPatch = Body(..., description="Fields to update")
):
    """
    Partially update an itinerary.
    
    Only the provided fields will be updated.
    """
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Apply patches
        update_data = patch.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(itinerary, field, value)
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Itinerary patched",
            data=updated
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error patching itinerary: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/v1/itineraries/{itinerary_id}", response_model=APIResponse, tags=["Itineraries"])
async def delete_itinerary(
    itinerary_id: UUID = Path(..., description="Itinerary ID")
):
    """Delete an itinerary."""
    try:
        success = manager.delete_itinerary(itinerary_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        return APIResponse(
            success=True,
            message=f"Itinerary {itinerary_id} deleted"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting itinerary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== SEGMENT ENDPOINTS ==============

@app.get("/api/v1/itineraries/{itinerary_id}/segments", response_model=APIResponse, tags=["Segments"])
async def list_segments(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment_type: Optional[SegmentType] = Query(None, description="Filter by segment type"),
    status: Optional[SegmentStatus] = Query(None, description="Filter by status"),
    date_from: Optional[datetime] = Query(None, description="Start date filter"),
    date_to: Optional[datetime] = Query(None, description="End date filter")
):
    """List all segments in an itinerary with optional filters."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        segments = itinerary.segments
        
        # Apply filters
        if segment_type:
            segments = [s for s in segments if s.type == segment_type]
        if status:
            segments = [s for s in segments if s.status == status]
        if date_from:
            segments = [s for s in segments if s.start_datetime >= date_from]
        if date_to:
            segments = [s for s in segments if s.end_datetime <= date_to]
        
        return APIResponse(
            success=True,
            data=segments,
            metadata={"total": len(segments)}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing segments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/itineraries/{itinerary_id}/segments", response_model=APIResponse, status_code=status.HTTP_201_CREATED, tags=["Segments"])
async def add_segment(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment: Segment = Body(..., description="Segment to add")
):
    """Add a new segment to an itinerary."""
    try:
        updated = manager.add_segment(itinerary_id, segment)
        
        return APIResponse(
            success=True,
            message=f"Segment {segment.id} added",
            data=segment
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error adding segment: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/itineraries/{itinerary_id}/segments/{segment_id}", response_model=APIResponse, tags=["Segments"])
async def get_segment(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment_id: UUID = Path(..., description="Segment ID")
):
    """Get a specific segment by ID."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        segment = next((s for s in itinerary.segments if s.id == segment_id), None)
        if not segment:
            raise HTTPException(status_code=404, detail=f"Segment {segment_id} not found")
        
        return APIResponse(
            success=True,
            data=segment
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting segment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/v1/itineraries/{itinerary_id}/segments/{segment_id}", response_model=APIResponse, tags=["Segments"])
async def update_segment(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment_id: UUID = Path(..., description="Segment ID"),
    segment: Segment = Body(..., description="Updated segment")
):
    """Replace a segment with an updated version."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Find and replace segment
        segment_index = next((i for i, s in enumerate(itinerary.segments) if s.id == segment_id), None)
        if segment_index is None:
            raise HTTPException(status_code=404, detail=f"Segment {segment_id} not found")
        
        # Ensure ID matches
        segment.id = segment_id
        itinerary.segments[segment_index] = segment
        
        # Re-sort by time
        itinerary.segments.sort(key=lambda s: s.start_datetime)
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Segment updated",
            data=segment
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating segment: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.patch("/api/v1/itineraries/{itinerary_id}/segments/{segment_id}", response_model=APIResponse, tags=["Segments"])
async def patch_segment(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment_id: UUID = Path(..., description="Segment ID"),
    patch: SegmentPatch = Body(..., description="Fields to update")
):
    """Partially update a segment."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Find segment
        segment = next((s for s in itinerary.segments if s.id == segment_id), None)
        if not segment:
            raise HTTPException(status_code=404, detail=f"Segment {segment_id} not found")
        
        # Apply patches
        update_data = patch.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(segment, field, value)
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Segment patched",
            data=segment
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error patching segment: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/v1/itineraries/{itinerary_id}/segments/{segment_id}", response_model=APIResponse, tags=["Segments"])
async def delete_segment(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    segment_id: UUID = Path(..., description="Segment ID")
):
    """Delete a segment from an itinerary."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Remove segment
        original_count = len(itinerary.segments)
        itinerary.segments = [s for s in itinerary.segments if s.id != segment_id]
        
        if len(itinerary.segments) == original_count:
            raise HTTPException(status_code=404, detail=f"Segment {segment_id} not found")
        
        # Save
        manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message=f"Segment {segment_id} deleted"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting segment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/itineraries/{itinerary_id}/segments/reorder", response_model=APIResponse, tags=["Segments"])
async def reorder_segments(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    reorder: SegmentReorder = Body(..., description="Reorder request")
):
    """
    Reorder segments in an itinerary.
    
    - **manual**: Segments will be ordered according to the provided list
    - **chronological**: Segments will be sorted by start time
    """
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        if reorder.strategy == "chronological":
            # Sort by start time
            itinerary.segments.sort(key=lambda s: s.start_datetime)
        else:
            # Manual reorder
            segment_map = {s.id: s for s in itinerary.segments}
            new_segments = []
            
            for seg_id in reorder.segment_ids:
                if seg_id not in segment_map:
                    raise HTTPException(status_code=400, detail=f"Segment {seg_id} not found")
                new_segments.append(segment_map[seg_id])
            
            # Add any segments not in the reorder list at the end
            for segment in itinerary.segments:
                if segment.id not in reorder.segment_ids:
                    new_segments.append(segment)
            
            itinerary.segments = new_segments
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Segments reordered",
            data=[s.id for s in updated.segments]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reordering segments: {e}")
        raise HTTPException(status_code=400, detail=str(e))


# ============== TRAVELER ENDPOINTS ==============

@app.get("/api/v1/itineraries/{itinerary_id}/travelers", response_model=APIResponse, tags=["Travelers"])
async def list_travelers(
    itinerary_id: UUID = Path(..., description="Itinerary ID")
):
    """List all travelers in an itinerary."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        return APIResponse(
            success=True,
            data=itinerary.travelers,
            metadata={"total": len(itinerary.travelers)}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing travelers: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/itineraries/{itinerary_id}/travelers", response_model=APIResponse, status_code=status.HTTP_201_CREATED, tags=["Travelers"])
async def add_traveler(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    traveler: Traveler = Body(..., description="Traveler to add")
):
    """Add a new traveler to an itinerary."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Check for duplicate
        if any(t.id == traveler.id for t in itinerary.travelers):
            raise HTTPException(status_code=400, detail=f"Traveler {traveler.id} already exists")
        
        itinerary.travelers.append(traveler)
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message=f"Traveler {traveler.id} added",
            data=traveler
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding traveler: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}", response_model=APIResponse, tags=["Travelers"])
async def get_traveler(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    traveler_id: UUID = Path(..., description="Traveler ID")
):
    """Get a specific traveler by ID."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        traveler = next((t for t in itinerary.travelers if t.id == traveler_id), None)
        if not traveler:
            raise HTTPException(status_code=404, detail=f"Traveler {traveler_id} not found")
        
        return APIResponse(
            success=True,
            data=traveler
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting traveler: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}", response_model=APIResponse, tags=["Travelers"])
async def update_traveler(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    traveler_id: UUID = Path(..., description="Traveler ID"),
    update: TravelerUpdate = Body(..., description="Fields to update")
):
    """Update a traveler's information."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Find traveler
        traveler = next((t for t in itinerary.travelers if t.id == traveler_id), None)
        if not traveler:
            raise HTTPException(status_code=404, detail=f"Traveler {traveler_id} not found")
        
        # Apply updates
        update_data = update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(traveler, field, value)
        
        # Save
        updated = manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message="Traveler updated",
            data=traveler
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating traveler: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}", response_model=APIResponse, tags=["Travelers"])
async def remove_traveler(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    traveler_id: UUID = Path(..., description="Traveler ID")
):
    """Remove a traveler from an itinerary."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Check if traveler is referenced in segments
        for segment in itinerary.segments:
            if traveler_id in segment.traveler_ids:
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot remove traveler {traveler_id} - referenced in segments"
                )
        
        # Remove traveler
        original_count = len(itinerary.travelers)
        itinerary.travelers = [t for t in itinerary.travelers if t.id != traveler_id]
        
        if len(itinerary.travelers) == original_count:
            raise HTTPException(status_code=404, detail=f"Traveler {traveler_id} not found")
        
        # Save
        manager.update_itinerary(itinerary)
        
        return APIResponse(
            success=True,
            message=f"Traveler {traveler_id} removed"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing traveler: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== ANALYTICS ENDPOINTS ==============

@app.get("/api/v1/itineraries/{itinerary_id}/analytics", response_model=APIResponse, tags=["Analytics"])
async def get_itinerary_analytics(
    itinerary_id: UUID = Path(..., description="Itinerary ID")
):
    """Get analytics and statistics for an itinerary."""
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        # Calculate analytics
        analytics = {
            "duration_days": (itinerary.end_date - itinerary.start_date).days + 1,
            "total_segments": len(itinerary.segments),
            "segment_breakdown": {},
            "total_travelers": len(itinerary.travelers),
            "traveler_types": {},
            "financial": {
                "total_price": itinerary.total_price,
                "currency": itinerary.currency,
                "price_per_traveler": None,
                "price_per_day": None
            },
            "destinations": len(itinerary.destinations),
            "status": itinerary.status,
            "completion_percentage": 0
        }
        
        # Segment breakdown
        for segment in itinerary.segments:
            seg_type = segment.type.value
            analytics["segment_breakdown"][seg_type] = analytics["segment_breakdown"].get(seg_type, 0) + 1
        
        # Traveler types
        for traveler in itinerary.travelers:
            t_type = traveler.type.value
            analytics["traveler_types"][t_type] = analytics["traveler_types"].get(t_type, 0) + 1
        
        # Financial calculations
        if itinerary.total_price:
            analytics["financial"]["price_per_traveler"] = Money(
                amount=itinerary.total_price.amount / len(itinerary.travelers),
                currency=itinerary.total_price.currency
            )
            analytics["financial"]["price_per_day"] = Money(
                amount=itinerary.total_price.amount / analytics["duration_days"],
                currency=itinerary.total_price.currency
            )
        
        # Completion percentage
        if itinerary.segments:
            completed = sum(1 for s in itinerary.segments if s.status == SegmentStatus.COMPLETED)
            analytics["completion_percentage"] = (completed / len(itinerary.segments)) * 100
        
        return APIResponse(
            success=True,
            data=analytics
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/analytics/summary", response_model=APIResponse, tags=["Analytics"])
async def get_system_analytics():
    """Get system-wide analytics and statistics."""
    try:
        all_ids = manager.list_itineraries()
        
        analytics = {
            "total_itineraries": len(all_ids),
            "status_breakdown": {},
            "trip_type_breakdown": {},
            "total_value": Decimal(0),
            "currencies": set(),
            "date_range": {
                "earliest": None,
                "latest": None
            }
        }
        
        for itin_id in all_ids:
            itin = manager.get_itinerary(itin_id)
            if not itin:
                continue
            
            # Status breakdown
            analytics["status_breakdown"][itin.status.value] = \
                analytics["status_breakdown"].get(itin.status.value, 0) + 1
            
            # Trip type breakdown
            if itin.trip_type:
                analytics["trip_type_breakdown"][itin.trip_type] = \
                    analytics["trip_type_breakdown"].get(itin.trip_type, 0) + 1
            
            # Financial
            if itin.total_price:
                analytics["currencies"].add(itin.total_price.currency)
                # Note: Simple sum, doesn't handle currency conversion
                analytics["total_value"] += itin.total_price.amount
            
            # Date range
            if not analytics["date_range"]["earliest"] or itin.start_date < analytics["date_range"]["earliest"]:
                analytics["date_range"]["earliest"] = itin.start_date
            if not analytics["date_range"]["latest"] or itin.end_date > analytics["date_range"]["latest"]:
                analytics["date_range"]["latest"] = itin.end_date
        
        # Convert set to list for JSON serialization
        analytics["currencies"] = list(analytics["currencies"])
        
        return APIResponse(
            success=True,
            data=analytics
        )
    except Exception as e:
        logger.error(f"Error getting system analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== VALIDATION ENDPOINT ==============

@app.post("/api/v1/validate", response_model=APIResponse, tags=["Validation"])
async def validate_itinerary(
    itinerary: Itinerary = Body(..., description="Itinerary to validate")
):
    """
    Validate an itinerary without saving it.
    
    Returns validation errors and warnings.
    """
    try:
        validator = manager.validator
        validation = validator.validate(itinerary)
        
        return APIResponse(
            success=validation.is_valid,
            message="Validation complete",
            data={
                "is_valid": validation.is_valid,
                "errors": [{"code": e.code, "message": e.message, "field": e.field} for e in validation.errors],
                "warnings": [{"code": w.code, "message": w.message, "field": w.field} for w in validation.warnings]
            }
        )
    except Exception as e:
        logger.error(f"Error validating itinerary: {e}")
        raise HTTPException(status_code=400, detail=str(e))


# ============== EXPORT ENDPOINTS ==============

@app.get("/api/v1/itineraries/{itinerary_id}/export", tags=["Export"])
async def export_itinerary(
    itinerary_id: UUID = Path(..., description="Itinerary ID"),
    format: Literal["json", "summary", "timeline"] = Query("json", description="Export format")
):
    """
    Export an itinerary in various formats.
    
    - **json**: Full JSON representation
    - **summary**: Human-readable summary
    - **timeline**: Chronological timeline view
    """
    try:
        itinerary = manager.get_itinerary(itinerary_id)
        if not itinerary:
            raise HTTPException(status_code=404, detail=f"Itinerary {itinerary_id} not found")
        
        if format == "summary":
            # Create text summary
            lines = [
                f"ITINERARY: {itinerary.title}",
                f"Dates: {itinerary.start_date} to {itinerary.end_date}",
                f"Status: {itinerary.status}",
                f"Travelers: {', '.join(f'{t.first_name} {t.last_name}' for t in itinerary.travelers)}",
                "",
                "SEGMENTS:"
            ]
            
            for segment in sorted(itinerary.segments, key=lambda s: s.start_datetime):
                lines.append(f"  {segment.start_datetime.strftime('%Y-%m-%d %H:%M')} - {segment.type.value}")
                if hasattr(segment, 'flight_number'):
                    lines.append(f"    Flight: {segment.flight_number}")
                elif hasattr(segment, 'property'):
                    lines.append(f"    Hotel: {segment.property.name}")
                elif hasattr(segment, 'title'):
                    lines.append(f"    {segment.title}")
            
            return {"content": "\n".join(lines), "format": "text/plain"}
        
        elif format == "timeline":
            # Create timeline view
            timeline = []
            for segment in sorted(itinerary.segments, key=lambda s: s.start_datetime):
                timeline.append({
                    "datetime": segment.start_datetime.isoformat(),
                    "type": segment.type.value,
                    "title": getattr(segment, 'title', None) or getattr(segment, 'flight_number', None) or segment.type.value,
                    "duration_hours": (segment.end_datetime - segment.start_datetime).total_seconds() / 3600,
                    "status": segment.status.value
                })
            
            return {"timeline": timeline, "format": "timeline"}
        
        else:
            # Default JSON export
            return itinerary.model_dump(mode='json')
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting itinerary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== MAIN ==============

if __name__ == "__main__":
    import uvicorn
    
    # Run the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info",
        reload=False  # Disable auto-reload to avoid import issues
    )