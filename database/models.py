
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Index
)

from sqlalchemy.sql import func

from database.connection import Base


# ==========================================
# TABLE 1: LOCATIONS
# ==========================================

class Location(Base):

    __tablename__ = "locations"

    id = Column(Integer, primary_key=True)

    name = Column(String, nullable=False)

    locality = Column(String)

    country = Column(String)

    timezone = Column(String)

    latitude = Column(Float)

    longitude = Column(Float)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# ==========================================
# TABLE 2: SENSORS
# ==========================================

class Sensor(Base):

    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True)

    location_id = Column(
        Integer,
        ForeignKey("locations.id"),
        nullable=False,
        index=True
    )

    parameter = Column(String, nullable=False)

    display_name = Column(String)

    units = Column(String)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# ==========================================
# TABLE 3: EXTRACTION JOBS
# ==========================================

class ExtractionJob(Base):

    __tablename__ = "extraction_jobs"

    id = Column(Integer, primary_key=True)

    city = Column(String, nullable=False)

    country = Column(String)

    start_date = Column(String)

    end_date = Column(String)

    status = Column(
        String,
        default="running",
        nullable=False
    )

    locations_count = Column(Integer, default=0)

    sensors_count = Column(Integer, default=0)

    records_stored = Column(Integer, default=0)

    error_message = Column(String)

    started_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at = Column(DateTime(timezone=True))


# ==========================================
# TABLE 4: MEASUREMENTS
# ==========================================

class Measurement(Base):

    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True)

    sensor_id = Column(
        Integer,
        ForeignKey("sensors.id"),
        nullable=False
    )

    job_id = Column(
        Integer,
        ForeignKey("extraction_jobs.id"),
        nullable=False
    )

    value = Column(Float, nullable=False)

    unit = Column(String)

    timestamp = Column(String, nullable=False)

    record_type = Column(
        String,
        nullable=False
    )

    latitude = Column(Float)

    longitude = Column(Float)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "sensor_id",
            "timestamp",
            "record_type",
            name="uq_sensor_timestamp_type"
        ),
        Index("idx_measurement_timestamp", "timestamp"),
        Index("idx_measurement_type", "record_type"),
        Index("idx_measurement_sensor", "sensor_id")
    )
