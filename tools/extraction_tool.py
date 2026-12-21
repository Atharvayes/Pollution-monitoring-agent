
from datetime import date, datetime, time, timezone
from geopy.geocoders import Nominatim

from services.openaq_client import openaq_client


class ExtractionTool:

    SUPPORTED_POLLUTANTS = {
        "pm25", "pm10", "no2", "so2", "o3", "co"
    }

    def __init__(self):

        self.geocoder = Nominatim(
            user_agent="airquality_mas_project"
        )

    # --------------------------------------------------
    # 1. VALIDATE INPUT
    # --------------------------------------------------

    def validate_input(
        self,
        city,
        start_date,
        end_date,
        pollutants=None
    ):

        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        if not city or not city.strip():
            raise ValueError("City cannot be empty")

        if end < start:
            raise ValueError("End date cannot precede start date")

        if end > date.today():
            raise ValueError("Historical end date cannot be in the future")

        selected = pollutants or self.SUPPORTED_POLLUTANTS

        selected = {
            p.lower().replace(".", "")
            for p in selected
        }

        invalid = selected - self.SUPPORTED_POLLUTANTS

        if invalid:
            raise ValueError(
                f"Unsupported pollutants: {invalid}"
            )

        return start, end, selected

    # --------------------------------------------------
    # 2. CONVERT CITY INTO COORDINATES
    # --------------------------------------------------

    def geocode_city(self, city, country=None):

        query = f"{city}, {country}" if country else city

        location = self.geocoder.geocode(
            query,
            exactly_one=True,
            timeout=15
        )

        if location is None:
            raise ValueError(
                f"Could not find coordinates for {query}"
            )

        return {
            "latitude": location.latitude,
            "longitude": location.longitude
        }

    # --------------------------------------------------
    # 3. DISCOVER MONITORING LOCATIONS
    # --------------------------------------------------

    def discover_locations(self, coordinates):

        response = openaq_client.get_all(
            "locations",
            params={
                "coordinates": (
                    f"{coordinates['latitude']},"
                    f"{coordinates['longitude']}"
                ),
                "radius": 25000,
                "iso": "IN"
            }
        )

        locations = []

        for location in response:

            if not location.get("isMonitor"):
                continue

            locations.append({
                "location_id": location["id"],
                "location_name": location.get("name"),
                "locality": location.get("locality"),
                "timezone": location.get("timezone"),
                "country": location.get("country", {}).get("name"),
                "latitude": (
                    location.get("coordinates") or {}
                ).get("latitude"),
                "longitude": (
                    location.get("coordinates") or {}
                ).get("longitude")
            })

        return locations

    # --------------------------------------------------
    # 4. DISCOVER SENSORS
    # --------------------------------------------------

    def discover_sensors(
        self,
        location_id,
        selected_pollutants
    ):

        response = openaq_client.get_all(
            f"locations/{location_id}/sensors"
        )

        sensors = []

        for sensor in response:

            parameter = sensor.get("parameter", {})

            pollutant = parameter.get("name", "").lower()

            if pollutant not in selected_pollutants:
                continue

            sensors.append({
                "sensor_id": sensor["id"],
                "location_id": location_id,
                "parameter": pollutant,
                "display_name": parameter.get("displayName"),
                "units": parameter.get("units")
            })

        return sensors

    # --------------------------------------------------
    # 5. EXTRACT HISTORICAL MEASUREMENTS
    # --------------------------------------------------

    def extract_historical(
        self,
        sensor,
        start_date,
        end_date
    ):

        start_datetime = datetime.combine(
            start_date,
            time.min,
            tzinfo=timezone.utc
        )

        # Use an exclusive next-day boundary
        end_datetime = datetime.combine(
            end_date,
            time.min,
            tzinfo=timezone.utc
        )

        from_iso = start_datetime.isoformat().replace(
            "+00:00", "Z"
        )

        to_iso = (
            end_datetime.replace(
                day=end_datetime.day
            )
        )

        # Include the entire requested end date
        from datetime import timedelta

        to_iso = (
            end_datetime + timedelta(days=1)
        ).isoformat().replace("+00:00", "Z")

        response = openaq_client.get_all(
            f"sensors/{sensor['sensor_id']}/measurements",
            params={
                "datetime_from": from_iso,
                "datetime_to": to_iso
            }
        )

        records = []

        for item in response:

            period = item.get("period", {})
            datetime_info = period.get("datetimeFrom", {})

            timestamp = (
                datetime_info.get("utc")
                or datetime_info.get("local")
            )

            if not timestamp:
                continue

            records.append({
                "record_type": "historical",
                "location_id": sensor["location_id"],
                "sensor_id": sensor["sensor_id"],
                "pollutant": sensor["parameter"],
                "value": item.get("value"),
                "unit": sensor["units"],
                "timestamp": timestamp,
                "latitude": (
                    item.get("coordinates") or {}
                ).get("latitude"),
                "longitude": (
                    item.get("coordinates") or {}
                ).get("longitude")
            })

        return records

    # --------------------------------------------------
    # 6. EXTRACT LATEST MEASUREMENTS
    # --------------------------------------------------

    def extract_latest(
        self,
        location_id,
        sensor_lookup
    ):

        response = openaq_client.get_all(
            f"locations/{location_id}/latest"
        )

        records = []

        for item in response:

            sensor_id = item.get("sensorsId")

            sensor = sensor_lookup.get(sensor_id)

            if not sensor:
                continue

            datetime_info = item.get("datetime", {})

            timestamp = (
                datetime_info.get("utc")
                or datetime_info.get("local")
            )

            if not timestamp:
                continue

            coordinates = item.get("coordinates") or {}

            records.append({
                "record_type": "latest",
                "location_id": location_id,
                "sensor_id": sensor_id,
                "pollutant": sensor["parameter"],
                "value": item.get("value"),
                "unit": sensor["units"],
                "timestamp": timestamp,
                "latitude": coordinates.get("latitude"),
                "longitude": coordinates.get("longitude")
            })

        return records

    # --------------------------------------------------
    # 7. MAIN EXTRACTION FUNCTION
    # --------------------------------------------------

    def extract(
        self,
        city,
        start_date,
        end_date,
        pollutants=None,
        country="India",
        include_latest=True
    ):

        print("\n[EXTRACTION TOOL] Starting extraction...")

        start, end, selected = self.validate_input(
            city,
            start_date,
            end_date,
            pollutants
        )

        print("[EXTRACTION TOOL] Resolving city coordinates...")

        coordinates = self.geocode_city(city, country)

        print("[EXTRACTION TOOL] Coordinates:", coordinates)

        print("[EXTRACTION TOOL] Discovering locations...")

        locations = self.discover_locations(coordinates)

        print(
            f"[EXTRACTION TOOL] Locations discovered: {len(locations)}"
        )

        all_sensors = []
        historical_records = []
        latest_records = []

        for index, location in enumerate(locations, start=1):

            location_id = location["location_id"]

            print(
                f"\n[EXTRACTION TOOL] Location "
                f"{index}/{len(locations)}: {location_id}"
            )

            sensors = self.discover_sensors(
                location_id,
                selected
            )

            print(
                f"[EXTRACTION TOOL] Sensors discovered: {len(sensors)}"
            )

            all_sensors.extend(sensors)

            sensor_lookup = {
                sensor["sensor_id"]: sensor
                for sensor in sensors
            }

            for sensor in sensors:

                print(
                    f"[EXTRACTION TOOL] Fetching "
                    f"{sensor['parameter']} | "
                    f"Sensor: {sensor['sensor_id']}"
                )

                try:

                    records = self.extract_historical(
                        sensor,
                        start,
                        end
                    )

                    historical_records.extend(records)

                except Exception as error:

                    print(
                        f"[EXTRACTION TOOL] Historical error: {error}"
                    )

            if include_latest and sensors:

                try:

                    latest = self.extract_latest(
                        location_id,
                        sensor_lookup
                    )

                    latest_records.extend(latest)

                except Exception as error:

                    print(
                        f"[EXTRACTION TOOL] Latest error: {error}"
                    )

        print("\n[EXTRACTION TOOL] Extraction completed.")

        return {
            "city": city,
            "country": country,
            "coordinates": coordinates,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "locations": locations,
            "sensors": all_sensors,
            "historical_records": historical_records,
            "latest_records": latest_records,
            "summary": {
                "locations_count": len(locations),
                "sensors_count": len(all_sensors),
                "historical_records_count": len(historical_records),
                "latest_records_count": len(latest_records)
            }
        }


# Reusable extraction tool
extraction_tool = ExtractionTool()
