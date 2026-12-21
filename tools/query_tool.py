
from datetime import datetime, timedelta

from sqlalchemy import func, desc

from database.connection import SessionLocal
from database.models import (
    Location,
    Sensor,
    Measurement,
    ExtractionJob
)


class QueryTool:

    def __init__(self):
        pass

    def _base_query(self, db, city=None, pollutant=None,
                    start_date=None, end_date=None,
                    record_type=None):

        query = (
            db.query(
                Measurement,
                Sensor,
                Location,
                ExtractionJob
            )
            .join(Sensor, Measurement.sensor_id == Sensor.id)
            .join(Location, Sensor.location_id == Location.id)
            .join(ExtractionJob, Measurement.job_id == ExtractionJob.id)
        )

        if city:
            query = query.filter(
                func.lower(ExtractionJob.city) == city.lower()
            )

        if pollutant:
            query = query.filter(
                func.lower(Sensor.parameter) == pollutant.lower()
            )

        if start_date:
            start = datetime.strptime(
                start_date, "%Y-%m-%d"
            ).isoformat()

            query = query.filter(
                Measurement.timestamp >= start
            )

        if end_date:
            # End date is inclusive.
            next_day = (
                datetime.strptime(end_date, "%Y-%m-%d")
                + timedelta(days=1)
            ).isoformat()

            query = query.filter(
                Measurement.timestamp < next_day
            )

        if record_type:
            query = query.filter(
                Measurement.record_type == record_type
            )

        return query

    # --------------------------------------------------
    # 1. GET INDIVIDUAL MEASUREMENTS
    # --------------------------------------------------

    def get_measurements(
        self,
        city=None,
        start_date=None,
        end_date=None,
        pollutant=None,
        record_type=None,
        limit=100
    ):

        db = SessionLocal()

        try:
            query = self._base_query(
                db,
                city=city,
                pollutant=pollutant,
                start_date=start_date,
                end_date=end_date,
                record_type=record_type
            )

            results = (
                query
                .order_by(desc(Measurement.timestamp))
                .limit(limit)
                .all()
            )

            records = []

            for measurement, sensor, location, job in results:
                records.append({
                    "measurement_id": measurement.id,
                    "city": job.city,
                    "location": location.name,
                    "location_id": location.id,
                    "sensor_id": sensor.id,
                    "pollutant": sensor.parameter,
                    "value": measurement.value,
                    "unit": measurement.unit,
                    "timestamp": measurement.timestamp,
                    "record_type": measurement.record_type,
                    "latitude": measurement.latitude,
                    "longitude": measurement.longitude
                })

            return {
                "status": "success",
                "count": len(records),
                "data": records
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 2. GET AVERAGE POLLUTANT CONCENTRATION
    # --------------------------------------------------

    def get_average_pollutant(
        self,
        city,
        pollutant,
        start_date=None,
        end_date=None,
        record_type="historical"
    ):

        db = SessionLocal()

        try:
            query = self._base_query(
                db,
                city=city,
                pollutant=pollutant,
                start_date=start_date,
                end_date=end_date,
                record_type=record_type
            )

            result = query.with_entities(
                func.avg(Measurement.value),
                func.min(Measurement.value),
                func.max(Measurement.value),
                func.count(Measurement.id)
            ).first()

            average, minimum, maximum, count = result

            return {
                "status": "success",
                "city": city,
                "pollutant": pollutant,
                "average": round(average, 3) if average is not None else None,
                "minimum": minimum,
                "maximum": maximum,
                "measurement_count": count
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 3. GET DAILY AVERAGES
    # --------------------------------------------------

    def get_daily_averages(
        self,
        city,
        pollutant,
        start_date,
        end_date,
        record_type="historical"
    ):

        db = SessionLocal()

        try:
            query = self._base_query(
                db,
                city=city,
                pollutant=pollutant,
                start_date=start_date,
                end_date=end_date,
                record_type=record_type
            )

            results = (
                query.with_entities(
                    func.substr(
                        Measurement.timestamp, 1, 10
                    ).label("date"),
                    func.avg(Measurement.value).label("average"),
                    func.min(Measurement.value).label("minimum"),
                    func.max(Measurement.value).label("maximum"),
                    func.count(Measurement.id).label("count")
                )
                .group_by(
                    func.substr(Measurement.timestamp, 1, 10)
                )
                .order_by(
                    func.substr(Measurement.timestamp, 1, 10)
                )
                .all()
            )

            data = []

            for row in results:
                data.append({
                    "date": row.date,
                    "average": round(row.average, 3),
                    "minimum": row.minimum,
                    "maximum": row.maximum,
                    "measurement_count": row.count
                })

            return {
                "status": "success",
                "city": city,
                "pollutant": pollutant,
                "data": data
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 4. GET SUMMARY FOR ALL POLLUTANTS
    # --------------------------------------------------

    def get_pollutant_summary(
        self,
        city=None,
        start_date=None,
        end_date=None,
        record_type="historical"
    ):

        db = SessionLocal()

        try:
            query = self._base_query(
                db,
                city=city,
                start_date=start_date,
                end_date=end_date,
                record_type=record_type
            )

            results = (
                query.with_entities(
                    Sensor.parameter,
                    Sensor.units,
                    func.avg(Measurement.value).label("average"),
                    func.min(Measurement.value).label("minimum"),
                    func.max(Measurement.value).label("maximum"),
                    func.count(Measurement.id).label("count")
                )
                .group_by(Sensor.parameter, Sensor.units)
                .all()
            )

            data = []

            for row in results:
                data.append({
                    "pollutant": row.parameter,
                    "unit": row.units,
                    "average": round(row.average, 3),
                    "minimum": row.minimum,
                    "maximum": row.maximum,
                    "measurement_count": row.count
                })

            return {
                "status": "success",
                "city": city,
                "data": data
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 5. GET LATEST READINGS
    # --------------------------------------------------

    def get_latest_readings(self, city=None, limit=50):

        db = SessionLocal()

        try:
            query = self._base_query(
                db,
                city=city,
                record_type="latest"
            )

            results = (
                query
                .order_by(desc(Measurement.timestamp))
                .limit(limit)
                .all()
            )

            data = []

            for measurement, sensor, location, job in results:
                data.append({
                    "city": job.city,
                    "location": location.name,
                    "pollutant": sensor.parameter,
                    "value": measurement.value,
                    "unit": measurement.unit,
                    "timestamp": measurement.timestamp,
                    "latitude": measurement.latitude,
                    "longitude": measurement.longitude
                })

            return {
                "status": "success",
                "count": len(data),
                "data": data
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 6. DATABASE OVERVIEW
    # --------------------------------------------------

    def get_database_overview(self):

        db = SessionLocal()

        try:
            return {
                "status": "success",
                "locations": db.query(Location).count(),
                "sensors": db.query(Sensor).count(),
                "measurements": db.query(Measurement).count(),
                "extraction_jobs": db.query(ExtractionJob).count(),
                "historical_measurements": (
                    db.query(Measurement)
                    .filter(
                        Measurement.record_type == "historical"
                    ).count()
                ),
                "latest_measurements": (
                    db.query(Measurement)
                    .filter(
                        Measurement.record_type == "latest"
                    ).count()
                )
            }

        finally:
            db.close()


query_tool = QueryTool()