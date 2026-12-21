
from pathlib import Path
import re

import pandas as pd
import plotly.express as px

from sqlalchemy import func, desc

from database.connection import SessionLocal
from database.models import Location, Sensor, Measurement, ExtractionJob

from tools.query_tool import query_tool


class AnalyticsTool:

    def __init__(self):
        self.query_tool = query_tool

        self.output_dir = (
            Path(__file__).resolve().parent.parent
            / "outputs"
            / "charts"
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------
    # HELPER: SAFE FILE NAME
    # --------------------------------------------------

    def _safe_filename(self, value):

        value = value.lower().strip()
        value = re.sub(r"[^a-z0-9]+", "_", value)

        return value.strip("_")

    # --------------------------------------------------
    # HELPER: SAVE PLOTLY CHART
    # --------------------------------------------------

    def _save_chart(self, figure, filename):

        output_path = self.output_dir / filename

        figure.write_html(
            str(output_path),
            include_plotlyjs="cdn",
            full_html=True
        )

        return str(output_path)

    # --------------------------------------------------
    # 1. POLLUTANT TREND CHART
    # --------------------------------------------------

    def generate_pollutant_trend(
        self,
        city,
        pollutant,
        start_date,
        end_date
    ):

        print("\n[ANALYTICS TOOL] Generating pollutant trend...")

        result = self.query_tool.get_daily_averages(
            city=city,
            pollutant=pollutant,
            start_date=start_date,
            end_date=end_date,
            record_type="historical"
        )

        data = result["data"]

        if not data:
            return {
                "status": "no_data",
                "message": "No historical measurements found."
            }

        df = pd.DataFrame(data)

        figure = px.line(
            df,
            x="date",
            y="average",
            markers=True,
            title=f"{pollutant.upper()} Daily Average - {city}",
            labels={
                "date": "Date",
                "average": "Average Concentration"
            },
            hover_data=[
                "minimum",
                "maximum",
                "measurement_count"
            ]
        )

        figure.update_layout(
            template="plotly_white",
            xaxis_title="Date",
            yaxis_title="Average Concentration",
            hovermode="x unified"
        )

        filename = (
            f"{self._safe_filename(city)}_"
            f"{self._safe_filename(pollutant)}_trend.html"
        )

        path = self._save_chart(figure, filename)

        return {
            "status": "success",
            "chart_type": "pollutant_trend",
            "city": city,
            "pollutant": pollutant,
            "chart_path": path,
            "data_points": len(df)
        }

    # --------------------------------------------------
    # 2. POLLUTANT OVERVIEW CHART
    # --------------------------------------------------

    def generate_pollutant_overview(
        self,
        city,
        start_date,
        end_date
    ):

        print("\n[ANALYTICS TOOL] Generating pollutant overview...")

        result = self.query_tool.get_pollutant_summary(
            city=city,
            start_date=start_date,
            end_date=end_date,
            record_type="historical"
        )

        data = result["data"]

        if not data:
            return {
                "status": "no_data",
                "message": "No pollutant data found."
            }

        df = pd.DataFrame(data)

        figure = px.bar(
            df,
            x="pollutant",
            y="average",
            color="pollutant",
            facet_col="unit",
            title=f"Average Pollutant Concentrations - {city}",
            labels={
                "pollutant": "Pollutant",
                "average": "Average Concentration",
                "unit": "Measurement Unit"
            },
            hover_data=[
                "minimum",
                "maximum",
                "measurement_count"
            ]
        )

        figure.update_layout(
            template="plotly_white",
            showlegend=False
        )

        filename = (
            f"{self._safe_filename(city)}_pollutant_overview.html"
        )

        path = self._save_chart(figure, filename)

        return {
            "status": "success",
            "chart_type": "pollutant_overview",
            "city": city,
            "chart_path": path,
            "pollutants_count": len(df)
        }

    # --------------------------------------------------
    # 3. STATION COMPARISON CHART
    # --------------------------------------------------

    def generate_station_comparison(
        self,
        city,
        pollutant,
        start_date,
        end_date
    ):

        print("\n[ANALYTICS TOOL] Generating station comparison...")

        db = SessionLocal()

        try:

            start = pd.Timestamp(start_date).isoformat()

            next_day = (
                pd.Timestamp(end_date) + pd.Timedelta(days=1)
            ).isoformat()

            query = (
                db.query(
                    Location.name.label("station"),
                    func.avg(Measurement.value).label("average"),
                    func.count(Measurement.id).label("count")
                )
                .join(
                    Sensor,
                    Sensor.location_id == Location.id
                )
                .join(
                    Measurement,
                    Measurement.sensor_id == Sensor.id
                )
                .join(
                    ExtractionJob,
                    Measurement.job_id == ExtractionJob.id
                )
                .filter(
                    func.lower(ExtractionJob.city) == city.lower(),
                    func.lower(Sensor.parameter) == pollutant.lower(),
                    Measurement.record_type == "historical",
                    Measurement.timestamp >= start,
                    Measurement.timestamp < next_day
                )
                .group_by(Location.id, Location.name)
                .order_by(desc(func.avg(Measurement.value)))
            )

            results = query.all()

            if not results:
                return {
                    "status": "no_data",
                    "message": "No station-level measurements found."
                }

            df = pd.DataFrame([
                {
                    "station": row.station,
                    "average": round(row.average, 3),
                    "measurement_count": row.count
                }
                for row in results
            ])

            figure = px.bar(
                df,
                x="station",
                y="average",
                color="average",
                title=f"{pollutant.upper()} Average by Monitoring Station - {city}",
                labels={
                    "station": "Monitoring Station",
                    "average": "Average Concentration"
                },
                hover_data=["measurement_count"]
            )

            figure.update_layout(
                template="plotly_white",
                xaxis_tickangle=-35
            )

            filename = (
                f"{self._safe_filename(city)}_"
                f"{self._safe_filename(pollutant)}_stations.html"
            )

            path = self._save_chart(figure, filename)

            return {
                "status": "success",
                "chart_type": "station_comparison",
                "city": city,
                "pollutant": pollutant,
                "chart_path": path,
                "stations_count": len(df)
            }

        finally:
            db.close()

    # --------------------------------------------------
    # 4. GENERATE COMPLETE ANALYTICS DASHBOARD
    # --------------------------------------------------

    def generate_dashboard(
        self,
        city,
        start_date,
        end_date,
        pollutant="pm25"
    ):

        print("\n========================================")
        print("       ANALYTICS TOOL STARTED")
        print("========================================")

        charts = {}

        charts["pollutant_trend"] = (
            self.generate_pollutant_trend(
                city,
                pollutant,
                start_date,
                end_date
            )
        )

        charts["pollutant_overview"] = (
            self.generate_pollutant_overview(
                city,
                start_date,
                end_date
            )
        )

        charts["station_comparison"] = (
            self.generate_station_comparison(
                city,
                pollutant,
                start_date,
                end_date
            )
        )

        # Build a single HTML page containing all
        # successfully generated charts.

        html_sections = []

        for chart_name, chart_result in charts.items():

            if chart_result["status"] != "success":
                continue

            chart_path = Path(chart_result["chart_path"])

            # Recreate the Plotly figure from its saved HTML
            # is unnecessary. Instead, each chart is linked
            # from the dashboard page.

            html_sections.append(
                f"""
                <section>
                    <h2>{chart_name.replace('_', ' ').title()}</h2>
                    <iframe
                        src="{chart_path.name}"
                        width="100%"
                        height="650"
                        frameborder="0">
                    </iframe>
                </section>
                """
            )

        dashboard_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>AirQuality Analytics - {city}</title>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 30px;
                    background: #f5f7fa;
                }}
                h1 {{
                    color: #1f2937;
                }}
                section {{
                    background: white;
                    padding: 20px;
                    margin-bottom: 25px;
                    border-radius: 10px;
                }}
                iframe {{
                    border: none;
                }}
            </style>
        </head>
        <body>
            <h1>AirQuality Analytics Dashboard</h1>
            <p>City: {city}</p>
            <p>Period: {start_date} to {end_date}</p>
            <p>Primary pollutant: {pollutant.upper()}</p>

            {''.join(html_sections)}
        </body>
        </html>
        """

        dashboard_filename = (
            f"{self._safe_filename(city)}_dashboard.html"
        )

        dashboard_path = self.output_dir / dashboard_filename

        dashboard_path.write_text(
            dashboard_html,
            encoding="utf-8"
        )

        successful_charts = sum(
            1 for result in charts.values()
            if result["status"] == "success"
        )

        print("\n[ANALYTICS TOOL] Dashboard generated.")
        print("[ANALYTICS TOOL] Charts:", successful_charts)

        return {
            "status": "success" if successful_charts else "no_data",
            "city": city,
            "dashboard_path": str(dashboard_path),
            "charts_generated": successful_charts,
            "charts": charts
        }


analytics_tool = AnalyticsTool()
