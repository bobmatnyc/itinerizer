#!/usr/bin/env python3
"""
Travel Itinerary Management System
A complete implementation for managing travel itineraries with JSON storage.
"""

from __future__ import annotations
import json
import threading
import shutil
from pathlib import Path
from datetime import datetime, date, timedelta
from decimal import Decimal
from enum import Enum
from typing import Optional, List, Dict, Any, Union, Literal, ContextManager
from uuid import UUID, uuid4
from contextlib import contextmanager
from dataclasses import dataclass

try:
    import orjson
    HAS_ORJSON = True
except ImportError:
    HAS_ORJSON = False
    print("Warning: orjson not installed, using standard json")

from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator


# ============== ENUMS ==============

class ItineraryStatus(str, Enum):
    DRAFT = "DRAFT"
    PLANNED = "PLANNED"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class SegmentType(str, Enum):
    FLIGHT = "FLIGHT"
    HOTEL = "HOTEL"
    CAR_RENTAL = "CAR_RENTAL"
    TRAIN = "TRAIN"
    MEETING = "MEETING"
    ACTIVITY = "ACTIVITY"
    TRANSFER = "TRANSFER"
    CUSTOM = "CUSTOM"


class SegmentStatus(str, Enum):
    TENTATIVE = "TENTATIVE"
    CONFIRMED = "CONFIRMED"
    WAITLISTED = "WAITLISTED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


class TravelerType(str, Enum):
    ADULT = "ADULT"
    CHILD = "CHILD"
    INFANT = "INFANT"
    SENIOR = "SENIOR"


# ============== BASE MODELS ==============

class StrictModel(BaseModel):
    """Base model with strict validation"""
    model_config = ConfigDict(
        validate_assignment=True,
        use_enum_values=True,
        str_strip_whitespace=True,
        extra='forbid',
        json_encoders={
            UUID: str,
            Decimal: str,
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }
    )


class Money(StrictModel):
    amount: Decimal = Field(..., ge=0)
    currency: str = Field(..., pattern="^[A-Z]{3}$")
    
    @field_validator('amount', mode='before')
    @classmethod
    def coerce_decimal(cls, v):
        if isinstance(v, (int, float, str)):
            return Decimal(str(v)).quantize(Decimal('0.01'))
        return v


class Coordinates(StrictModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class Address(StrictModel):
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: str = Field(..., pattern="^[A-Z]{2}$")


class Location(StrictModel):
    name: str
    code: Optional[str] = None
    address: Optional[Address] = None
    coordinates: Optional[Coordinates] = None
    timezone: Optional[str] = None


class Company(StrictModel):
    name: str
    code: Optional[str] = None
    website: Optional[str] = None


class LoyaltyProgram(StrictModel):
    carrier: str
    number: str
    tier: Optional[str] = None


class Traveler(StrictModel):
    id: UUID = Field(default_factory=uuid4)
    type: TravelerType
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    passport_number: Optional[str] = None
    passport_expiry: Optional[date] = None
    passport_country: Optional[str] = Field(None, pattern="^[A-Z]{2}$")
    loyalty_programs: List[LoyaltyProgram] = Field(default_factory=list)
    special_requests: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# ============== SEGMENTS ==============

class BaseSegment(StrictModel):
    """Base class for all segment types"""
    id: UUID = Field(default_factory=uuid4)
    type: SegmentType
    status: SegmentStatus = SegmentStatus.TENTATIVE
    start_datetime: datetime
    end_datetime: datetime
    traveler_ids: List[UUID] = Field(..., min_length=1)
    
    confirmation_number: Optional[str] = None
    booking_reference: Optional[str] = None
    provider: Optional[Company] = None
    
    price: Optional[Money] = None
    taxes: Optional[Money] = None
    fees: Optional[Money] = None
    total_price: Optional[Money] = None
    
    notes: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @model_validator(mode='after')
    def validate_datetime_order(self):
        if self.end_datetime <= self.start_datetime:
            raise ValueError("end_datetime must be after start_datetime")
        return self


class FlightSegment(BaseSegment):
    type: Literal[SegmentType.FLIGHT] = SegmentType.FLIGHT
    flight_number: str
    airline: Company
    origin: Location
    destination: Location
    departure_datetime: datetime
    arrival_datetime: datetime
    
    aircraft: Optional[str] = None
    cabin: Optional[Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"]] = None
    booking_class: Optional[str] = None
    seat_assignments: Dict[str, str] = Field(default_factory=dict)  # traveler_id -> seat
    duration_minutes: Optional[int] = None
    
    @model_validator(mode='after')
    def sync_times(self):
        self.start_datetime = self.departure_datetime
        self.end_datetime = self.arrival_datetime
        if self.arrival_datetime <= self.departure_datetime:
            raise ValueError("arrival must be after departure")
        return self


class HotelSegment(BaseSegment):
    type: Literal[SegmentType.HOTEL] = SegmentType.HOTEL
    property: Company
    location: Location
    check_in_date: date
    check_out_date: date
    check_in_time: str = "15:00"
    check_out_time: str = "11:00"
    
    room_type: Optional[str] = None
    room_count: int = 1
    board_basis: Optional[Literal[
        "ROOM_ONLY", "BED_BREAKFAST", "HALF_BOARD", 
        "FULL_BOARD", "ALL_INCLUSIVE"
    ]] = "ROOM_ONLY"
    cancellation_policy: Optional[str] = None
    amenities: List[str] = Field(default_factory=list)
    
    @model_validator(mode='after')
    def sync_dates(self):
        # Convert check-in/out dates to datetime for start/end
        check_in_hour = int(self.check_in_time.split(':')[0])
        check_out_hour = int(self.check_out_time.split(':')[0])
        
        self.start_datetime = datetime.combine(
            self.check_in_date, 
            datetime.min.time().replace(hour=check_in_hour)
        )
        self.end_datetime = datetime.combine(
            self.check_out_date,
            datetime.min.time().replace(hour=check_out_hour)
        )
        
        if self.check_out_date <= self.check_in_date:
            raise ValueError("check_out_date must be after check_in_date")
        return self


class MeetingSegment(BaseSegment):
    type: Literal[SegmentType.MEETING] = SegmentType.MEETING
    title: str
    location: Location
    organizer: Optional[str] = None
    attendees: List[str] = Field(default_factory=list)
    agenda: Optional[str] = None
    meeting_url: Optional[str] = None
    dial_in: Optional[str] = None


class ActivitySegment(BaseSegment):
    type: Literal[SegmentType.ACTIVITY] = SegmentType.ACTIVITY
    name: str
    description: Optional[str] = None
    location: Location
    category: Optional[str] = None
    voucher_number: Optional[str] = None


class TransferSegment(BaseSegment):
    type: Literal[SegmentType.TRANSFER] = SegmentType.TRANSFER
    transfer_type: Literal["TAXI", "SHUTTLE", "PRIVATE", "PUBLIC", "RIDE_SHARE"]
    pickup_location: Location
    dropoff_location: Location
    vehicle_details: Optional[str] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None


class CustomSegment(BaseSegment):
    type: Literal[SegmentType.CUSTOM] = SegmentType.CUSTOM
    title: str
    description: Optional[str] = None
    location: Optional[Location] = None
    custom_data: Dict[str, Any] = Field(default_factory=dict)


# Union type for segments
Segment = Union[
    FlightSegment, HotelSegment, MeetingSegment,
    ActivitySegment, TransferSegment, CustomSegment
]


# ============== ITINERARY MODEL ==============

class TravelPreferences(StrictModel):
    seat_preference: Optional[Literal["AISLE", "WINDOW", "MIDDLE"]] = None
    meal_preference: Optional[str] = None
    hotel_chain_preference: List[str] = Field(default_factory=list)
    accessibility: List[str] = Field(default_factory=list)


class Itinerary(StrictModel):
    # Identification
    id: UUID = Field(default_factory=uuid4)
    version: int = Field(default=1, ge=1)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # Basic Info
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: ItineraryStatus = ItineraryStatus.DRAFT
    
    # Trip Details
    start_date: date
    end_date: date
    origin: Optional[Location] = None
    destinations: List[Location] = Field(default_factory=list)
    
    # People
    travelers: List[Traveler] = Field(..., min_length=1)
    primary_traveler_id: Optional[UUID] = None
    created_by: Optional[str] = None
    
    # Components - Using discriminated union
    segments: List[Segment] = Field(default_factory=list)
    
    # Financial
    total_price: Optional[Money] = None
    currency: Optional[str] = Field(None, pattern="^[A-Z]{3}$")
    
    # Organization
    trip_type: Optional[Literal["LEISURE", "BUSINESS", "MIXED"]] = None
    cost_center: Optional[str] = None
    project_code: Optional[str] = None
    
    # Preferences
    preferences: Optional[TravelPreferences] = None
    
    # Extensibility
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @model_validator(mode='after')
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be after or equal to start_date")
        return self
    
    @model_validator(mode='after')
    def validate_primary_traveler(self):
        if self.primary_traveler_id:
            traveler_ids = {t.id for t in self.travelers}
            if self.primary_traveler_id not in traveler_ids:
                raise ValueError("primary_traveler_id must reference an existing traveler")
        return self
    
    def calculate_total_price(self) -> Optional[Money]:
        """Calculate total price from segments"""
        if not self.segments:
            return None
        
        total = Decimal(0)
        currency = None
        
        for segment in self.segments:
            if segment.total_price:
                if currency and currency != segment.total_price.currency:
                    raise ValueError("Mixed currencies in segments")
                currency = segment.total_price.currency
                total += segment.total_price.amount
        
        return Money(amount=total, currency=currency) if currency else None


# ============== SINGLETON MANAGER ==============

class ItinerarySingleton:
    """Thread-safe singleton for managing itinerary file access"""
    
    _instance: Optional[ItinerarySingleton] = None
    _lock: threading.Lock = threading.Lock()
    
    def __new__(cls) -> ItinerarySingleton:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._file_locks: Dict[UUID, threading.RLock] = {}
        self._file_cache: Dict[UUID, tuple[Any, datetime]] = {}
        self._cache_ttl = 300  # 5 minutes
        self._storage_path = Path("data/itineraries")
        self._storage_path.mkdir(parents=True, exist_ok=True)
        self._backup_path = Path("data/backups")
        self._backup_path.mkdir(parents=True, exist_ok=True)
    
    def _get_file_lock(self, itinerary_id: UUID) -> threading.RLock:
        """Get or create a lock for a specific itinerary"""
        if itinerary_id not in self._file_locks:
            with self._lock:
                if itinerary_id not in self._file_locks:
                    self._file_locks[itinerary_id] = threading.RLock()
        return self._file_locks[itinerary_id]
    
    @contextmanager
    def edit_lock(self, itinerary_id: UUID) -> ContextManager[None]:
        """Context manager for exclusive write access"""
        lock = self._get_file_lock(itinerary_id)
        lock.acquire()
        try:
            # Create backup before editing
            file_path = self.get_file_path(itinerary_id)
            if file_path.exists():
                backup_name = f"{itinerary_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                backup_path = self._backup_path / backup_name
                shutil.copy2(file_path, backup_path)
            
            yield
            
            # Invalidate cache after edit
            if itinerary_id in self._file_cache:
                del self._file_cache[itinerary_id]
        finally:
            lock.release()
    
    @contextmanager
    def read_lock(self, itinerary_id: UUID) -> ContextManager[None]:
        """Context manager for shared read access"""
        lock = self._get_file_lock(itinerary_id)
        lock.acquire()
        try:
            yield
        finally:
            lock.release()
    
    def get_file_path(self, itinerary_id: UUID) -> Path:
        """Get the file path for an itinerary"""
        return self._storage_path / f"{itinerary_id}.json"
    
    def get_cache(self, itinerary_id: UUID) -> Optional[Any]:
        """Get cached itinerary if available and not expired"""
        if itinerary_id in self._file_cache:
            data, timestamp = self._file_cache[itinerary_id]
            if (datetime.now() - timestamp).seconds < self._cache_ttl:
                return data
            else:
                del self._file_cache[itinerary_id]
        return None
    
    def set_cache(self, itinerary_id: UUID, data: Any):
        """Set cache for an itinerary"""
        self._file_cache[itinerary_id] = (data, datetime.now())


# ============== JSON STORAGE ==============

class JSONItineraryStore:
    """JSON-based storage for itineraries"""
    
    def __init__(self):
        self.singleton = ItinerarySingleton()
    
    def _serialize_segment(self, segment: Segment) -> dict:
        """Serialize a segment with type discrimination"""
        data = segment.model_dump(mode='json')
        # Ensure UUIDs are strings
        if 'traveler_ids' in data:
            data['traveler_ids'] = [str(tid) for tid in data['traveler_ids']]
        if 'id' in data:
            data['id'] = str(data['id'])
        return data
    
    def _deserialize_segment(self, data: dict) -> Segment:
        """Deserialize a segment based on its type"""
        segment_type = data.get('type')
        
        # Convert string UUIDs back to UUID objects
        if 'traveler_ids' in data:
            data['traveler_ids'] = [UUID(tid) for tid in data['traveler_ids']]
        if 'id' in data:
            data['id'] = UUID(data['id'])
        
        # Map type to class
        type_map = {
            SegmentType.FLIGHT: FlightSegment,
            SegmentType.HOTEL: HotelSegment,
            SegmentType.MEETING: MeetingSegment,
            SegmentType.ACTIVITY: ActivitySegment,
            SegmentType.TRANSFER: TransferSegment,
            SegmentType.CUSTOM: CustomSegment,
        }
        
        segment_class = type_map.get(segment_type)
        if not segment_class:
            raise ValueError(f"Unknown segment type: {segment_type}")
        
        return segment_class.model_validate(data)
    
    def save(self, itinerary: Itinerary) -> UUID:
        """Save an itinerary to JSON storage"""
        with self.singleton.edit_lock(itinerary.id):
            # Check for existing version
            existing = self._load_raw(itinerary.id)
            if existing:
                # This is an update - check version and increment
                if existing.get('version', 0) > itinerary.version:
                    raise ValueError(
                        f"Version conflict: current version {existing['version']} "
                        f">= new version {itinerary.version}"
                    )
                # Increment version for updates
                itinerary.version += 1
            # For new itineraries, keep version as is (should be 1)
            
            itinerary.updated_at = datetime.now()
            
            # Serialize
            data = itinerary.model_dump(mode='json')
            
            # Handle segments specially
            data['segments'] = [self._serialize_segment(s) for s in itinerary.segments]
            
            # Convert UUIDs and dates to strings
            data['id'] = str(itinerary.id)
            if data.get('primary_traveler_id'):
                data['primary_traveler_id'] = str(data['primary_traveler_id'])
            
            for traveler in data['travelers']:
                traveler['id'] = str(traveler['id'])
            
            # Write to file
            file_path = self.singleton.get_file_path(itinerary.id)
            
            if HAS_ORJSON:
                json_bytes = orjson.dumps(
                    data,
                    option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS
                )
                temp_path = file_path.with_suffix('.tmp')
                temp_path.write_bytes(json_bytes)
            else:
                temp_path = file_path.with_suffix('.tmp')
                with open(temp_path, 'w') as f:
                    json.dump(data, f, indent=2, sort_keys=True, default=str)
            
            # Atomic replace
            temp_path.replace(file_path)
            
            # Update cache
            self.singleton.set_cache(itinerary.id, itinerary)
            
            return itinerary.id
    
    def load(self, itinerary_id: UUID) -> Optional[Itinerary]:
        """Load an itinerary from JSON storage"""
        # Check cache first
        cached = self.singleton.get_cache(itinerary_id)
        if cached:
            return cached
        
        with self.singleton.read_lock(itinerary_id):
            data = self._load_raw(itinerary_id)
            if data:
                # Convert string UUIDs back
                data['id'] = UUID(data['id'])
                if data.get('primary_traveler_id'):
                    data['primary_traveler_id'] = UUID(data['primary_traveler_id'])
                
                for traveler in data.get('travelers', []):
                    traveler['id'] = UUID(traveler['id'])
                
                # Deserialize segments
                segments = []
                for seg_data in data.get('segments', []):
                    segments.append(self._deserialize_segment(seg_data))
                data['segments'] = segments
                
                itinerary = Itinerary.model_validate(data)
                self.singleton.set_cache(itinerary_id, itinerary)
                return itinerary
        
        return None
    
    def _load_raw(self, itinerary_id: UUID) -> Optional[Dict[str, Any]]:
        """Load raw JSON data"""
        file_path = self.singleton.get_file_path(itinerary_id)
        if not file_path.exists():
            return None
        
        if HAS_ORJSON:
            json_bytes = file_path.read_bytes()
            return orjson.loads(json_bytes)
        else:
            with open(file_path, 'r') as f:
                return json.load(f)
    
    def delete(self, itinerary_id: UUID) -> bool:
        """Delete an itinerary"""
        with self.singleton.edit_lock(itinerary_id):
            file_path = self.singleton.get_file_path(itinerary_id)
            if file_path.exists():
                file_path.unlink()
                return True
        return False
    
    def list_all(self) -> List[UUID]:
        """List all itinerary IDs"""
        itineraries = []
        for file_path in self.singleton._storage_path.glob("*.json"):
            try:
                itinerary_id = UUID(file_path.stem)
                itineraries.append(itinerary_id)
            except ValueError:
                continue
        return itineraries


# ============== VALIDATION ==============

@dataclass
class ValidationError:
    code: str
    message: str
    field: Optional[str] = None


@dataclass
class ValidationResult:
    errors: List[ValidationError] = None
    warnings: List[ValidationError] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []
    
    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


class ItineraryValidator:
    """Business rule validation"""
    
    def validate(self, itinerary: Itinerary) -> ValidationResult:
        result = ValidationResult()
        
        # Check segment chronology
        self._validate_segment_order(itinerary, result)
        
        # Business rules
        if itinerary.trip_type == "BUSINESS" and not itinerary.cost_center:
            result.warnings.append(
                ValidationError("MISSING_COST_CENTER", "Business trip should have cost center")
            )
        
        return result
    
    def _validate_segment_order(self, itinerary: Itinerary, result: ValidationResult):
        """Validate segment chronology"""
        if not itinerary.segments:
            return
        
        sorted_segments = sorted(itinerary.segments, key=lambda s: s.start_datetime)
        
        for i in range(len(sorted_segments) - 1):
            current = sorted_segments[i]
            next_seg = sorted_segments[i + 1]
            
            gap = (next_seg.start_datetime - current.end_datetime).total_seconds()
            
            if gap < 0:
                result.errors.append(
                    ValidationError(
                        "SEGMENT_OVERLAP",
                        f"Segments overlap: {current.id} and {next_seg.id}"
                    )
                )
            elif gap > 86400:  # More than 24 hours
                result.warnings.append(
                    ValidationError(
                        "LARGE_GAP",
                        f"Large gap between segments: {current.id} and {next_seg.id}"
                    )
                )


# ============== HIGH-LEVEL API ==============

class ItineraryManager:
    """High-level API for itinerary management"""
    
    def __init__(self):
        self.storage = JSONItineraryStore()
        self.validator = ItineraryValidator()
    
    def create_itinerary(
        self,
        title: str,
        start_date: date,
        end_date: date,
        travelers: List[Traveler],
        **kwargs
    ) -> Itinerary:
        """Create a new itinerary"""
        itinerary = Itinerary(
            title=title,
            start_date=start_date,
            end_date=end_date,
            travelers=travelers,
            **kwargs
        )
        
        # Validate
        validation = self.validator.validate(itinerary)
        if not validation.is_valid:
            raise ValueError(f"Validation failed: {validation.errors}")
        
        # Save
        self.storage.save(itinerary)
        return itinerary
    
    def get_itinerary(self, itinerary_id: UUID) -> Optional[Itinerary]:
        """Get an itinerary by ID"""
        return self.storage.load(itinerary_id)
    
    def update_itinerary(self, itinerary: Itinerary) -> Itinerary:
        """Update an existing itinerary"""
        # Validate
        validation = self.validator.validate(itinerary)
        if not validation.is_valid:
            raise ValueError(f"Validation failed: {validation.errors}")
        
        # Save (handles version increment)
        self.storage.save(itinerary)
        return itinerary
    
    def add_segment(self, itinerary_id: UUID, segment: Segment) -> Itinerary:
        """Add a segment to an itinerary"""
        itinerary = self.storage.load(itinerary_id)
        if not itinerary:
            raise ValueError(f"Itinerary {itinerary_id} not found")
        
        # Add and sort segments
        itinerary.segments.append(segment)
        itinerary.segments.sort(key=lambda s: s.start_datetime)
        
        # Update and save
        return self.update_itinerary(itinerary)
    
    def delete_itinerary(self, itinerary_id: UUID) -> bool:
        """Delete an itinerary"""
        return self.storage.delete(itinerary_id)
    
    def list_itineraries(self) -> List[UUID]:
        """List all itinerary IDs"""
        return self.storage.list_all()


# ============== USAGE EXAMPLE ==============

def main():
    """Example usage of the itinerary system"""
    
    # Create manager
    manager = ItineraryManager()
    
    # Create traveler
    traveler = Traveler(
        type=TravelerType.ADULT,
        first_name="Alice",
        last_name="Smith",
        email="alice.smith@example.com",
        loyalty_programs=[
            LoyaltyProgram(carrier="UA", number="123456789", tier="Gold")
        ]
    )
    
    # Create itinerary
    print("Creating itinerary...")
    itinerary = manager.create_itinerary(
        title="Tokyo Business Trip 2025",
        start_date=date(2025, 3, 15),
        end_date=date(2025, 3, 22),
        travelers=[traveler],
        trip_type="BUSINESS",
        cost_center="PROJ-2025-Q1",
        origin=Location(name="San Francisco", code="SFO"),
        destinations=[Location(name="Tokyo", code="TYO")]
    )
    print(f"Created itinerary: {itinerary.id}")
    
    # Add flight segment
    print("\nAdding flight segment...")
    flight = FlightSegment(
        flight_number="UA837",
        airline=Company(name="United Airlines", code="UA"),
        origin=Location(
            name="San Francisco International",
            code="SFO",
            timezone="America/Los_Angeles"
        ),
        destination=Location(
            name="Tokyo Narita",
            code="NRT",
            timezone="Asia/Tokyo"
        ),
        departure_datetime=datetime(2025, 3, 15, 11, 30),
        arrival_datetime=datetime(2025, 3, 16, 15, 20),
        traveler_ids=[traveler.id],
        cabin="BUSINESS",
        confirmation_number="ABC123",
        total_price=Money(amount=Decimal("4500.00"), currency="USD")
    )
    itinerary = manager.add_segment(itinerary.id, flight)
    print(f"Added flight: {flight.flight_number}")
    
    # Add hotel segment
    print("\nAdding hotel segment...")
    hotel = HotelSegment(
        property=Company(name="Conrad Tokyo", code="TYOCT"),
        location=Location(
            name="Conrad Tokyo",
            address=Address(
                street="1-9-1 Higashi-Shinbashi",
                city="Minato-ku",
                state="Tokyo",
                postal_code="105-7337",
                country="JP"
            )
        ),
        check_in_date=date(2025, 3, 16),
        check_out_date=date(2025, 3, 21),
        traveler_ids=[traveler.id],
        room_type="King Executive Room",
        confirmation_number="HTL789",
        total_price=Money(amount=Decimal("2500.00"), currency="USD")
    )
    itinerary = manager.add_segment(itinerary.id, hotel)
    print(f"Added hotel: {hotel.property.name}")
    
    # Add meeting segment
    print("\nAdding meeting segment...")
    meeting = MeetingSegment(
        title="Q1 Planning Review",
        location=Location(
            name="Tokyo Office Conference Room A",
            address=Address(
                street="1-1-1 Marunouchi",
                city="Chiyoda-ku",
                state="Tokyo",
                country="JP"
            )
        ),
        start_datetime=datetime(2025, 3, 17, 10, 0),
        end_datetime=datetime(2025, 3, 17, 12, 0),
        traveler_ids=[traveler.id],
        organizer="Tanaka-san",
        attendees=["Tanaka", "Suzuki", "Yamamoto"],
        agenda="Q1 objectives, resource allocation, timeline review"
    )
    itinerary = manager.add_segment(itinerary.id, meeting)
    print(f"Added meeting: {meeting.title}")
    
    # Load and display
    print("\n" + "="*50)
    print("ITINERARY SUMMARY")
    print("="*50)
    
    loaded = manager.get_itinerary(itinerary.id)
    if loaded:
        print(f"Title: {loaded.title}")
        print(f"Status: {loaded.status}")
        print(f"Dates: {loaded.start_date} to {loaded.end_date}")
        print(f"Version: {loaded.version}")
        print(f"Travelers: {len(loaded.travelers)}")
        print(f"Segments: {len(loaded.segments)}")
        
        print("\nSegment Timeline:")
        for seg in loaded.segments:
            print(f"  - {seg.start_datetime.strftime('%Y-%m-%d %H:%M')}: "
                  f"{seg.type.value} - ", end="")
            if hasattr(seg, 'flight_number'):
                print(f"Flight {seg.flight_number}")
            elif hasattr(seg, 'property'):
                print(f"{seg.property.name}")
            elif hasattr(seg, 'title'):
                print(f"{seg.title}")
            else:
                print(f"{seg.type.value}")
        
        # Calculate total
        total = loaded.calculate_total_price()
        if total:
            print(f"\nTotal Price: {total.currency} {total.amount}")
    
    print("\n" + "="*50)
    print(f"Itinerary saved to: data/itineraries/{itinerary.id}.json")
    
    # List all itineraries
    all_itineraries = manager.list_itineraries()
    print(f"\nTotal itineraries in system: {len(all_itineraries)}")


if __name__ == "__main__":
    main()