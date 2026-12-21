
from datetime import datetime, timezone

from sqlalchemy.dialects.sqlite import insert

from database.connection import SessionLocal
from database.models import (
    Location,
    Sensor,
    Measurement,
    ExtractionJob
)

from tools.extraction_tool import extraction_tool


class StorageTool:

    def __init__(self):

        self.extraction_tool = extraction_tool

    # ==========================================
    # 1. STORE LOCATIONS
    # ==========================================

    def store_locations(self, db, locations):

        for item in locations:

            location = Location(
                id=item["location_id"],
                name=item["location_name"],
                locality=item.get("locality"),
                country=item.get("country"),
                timezone=item.get("timezone"),
                latitude=item.get("latitude"),
                longitude=item.get("longitude")
            )

            db.merge(location)

        db.flush()

    # ==========================================
    # 2. STORE SENSORS
    # ==========================================

    def store_sensors(self, db, sensors):

        for item in sensors:

            sensor = Sensor(
                id=item["sensor_id"],
                location_id=item["location_id"],
                parameter=item["parameter"],
                display_name=item.get("display_name"),
                units=item.get("units")
            )

            db.merge(sensor)

        db.flush()

    # ==========================================
    # 3. STORE MEASUREMENTS
    # ==========================================

    def store_measurements(
        self,
        db,
        records,
        job_id
    ):

        if not records:
            return {
                "attempted": 0,
                "inserted": 0
            }

        rows = []

        for record in records:

            value = record.get("value")

            if value is None:
                continue

            rows.append({
                "sensor_id": record["sensor_id"],
                "job_id": job_id,
                "value": float(value),
                "unit": record.get("unit"),
                "timestamp": record["timestamp"],
                "record_type": record["record_type"],
                "latitude": record.get("latitude"),
                "longitude": record.get("longitude")
            })

        if not rows:
            return {
                "attempted": 0,
                "inserted": 0
            }

        stmt = insert(Measurement).values(rows)

        stmt = stmt.on_conflict_do_nothing(
            index_elements=[
                "sensor_id",
                "timestamp",
                "record_type"
            ]
        )

        result = db.execute(stmt)

        return {
            "attempted": len(rows),
            "inserted": result.rowcount
        }

    # ==========================================
    # 4. MAIN STORAGE FUNCTION
    # ==========================================

    def store(
        self,
        city,
        start_date,
        end_date,
        pollutants=None,
        country="India",
        include_latest=True
    ):

        print("\n[STORAGE TOOL] Starting storage process...")

        # First extract data
        print("[STORAGE TOOL] Calling Extraction Tool...")

        extraction_result = self.extraction_tool.extract(
            city=city,
            start_date=start_date,
            end_date=end_date,
            pollutants=pollutants,
            country=country,
            include_latest=include_latest
        )

        print("[STORAGE TOOL] Extraction completed.")

        db = SessionLocal()

        job = None

        try:

            # Create execution record
            job = ExtractionJob(
                city=city,
                country=country,
                start_date=start_date,
                end_date=end_date,
                status="running"
            )

            db.add(job)
            db.commit()
            db.refresh(job)

            job_id = job.id

            print(
                f"[STORAGE TOOL] Job created: {job_id}"
            )

            # Store locations
            self.store_locations(
                db,
                extraction_result["locations"]
            )

            print("[STORAGE TOOL] Locations stored.")

            # Store sensors
            self.store_sensors(
                db,
                extraction_result["sensors"]
            )

            print("[STORAGE TOOL] Sensors stored.")

            # Combine historical and latest records
            records = (
                extraction_result["historical_records"]
                + extraction_result["latest_records"]
            )

            # Store measurements
            storage_result = self.store_measurements(
                db,
                records,
                job_id
            )

            # Update job
            job.status = "completed"

            job.locations_count = len(
                extraction_result["locations"]
            )

            job.sensors_count = len(
                extraction_result["sensors"]
            )

            job.records_stored = storage_result["inserted"]

            job.completed_at = datetime.now(timezone.utc)

            db.commit()

            print("\n[STORAGE TOOL] Storage completed.")

            return {
                "status": "success",
                "job_id": job_id,
                "city": city,
                "storage_summary": {
                    "locations": len(
                        extraction_result["locations"]
                    ),
                    "sensors": len(
                        extraction_result["sensors"]
                    ),
                    "records_attempted": storage_result["attempted"],
                    "records_inserted": storage_result["inserted"],
                    "records_skipped": (
                        storage_result["attempted"]
                        - storage_result["inserted"]
                    )
                }
            }

        
        except Exception as error:
            db.rollback()

            # Only update a job if it was successfully created.
            if job is not None and job.id is not None:
                try:
                    failed_job = db.get(ExtractionJob, job.id)

                    if failed_job:
                        failed_job.status = "failed"
                        failed_job.error_message = str(error)
                        failed_job.completed_at = datetime.now(timezone.utc)
                        db.commit()

                except Exception:
                    db.rollback()

            raise

        finally:
            db.close()



# Reusable Storage Tool
storage_tool = StorageTool()
