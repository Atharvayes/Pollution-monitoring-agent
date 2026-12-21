
from pprint import pprint

from tools.query_tool import query_tool


def main():

    print("\n========================================")
    print("           QUERY TOOL TEST")
    print("========================================")

    print("\n[1] DATABASE OVERVIEW")

    pprint(query_tool.get_database_overview())

    print("\n[2] AVERAGE PM2.5")

    pprint(
        query_tool.get_average_pollutant(
            city="Bengaluru",
            pollutant="pm25",
            start_date="2026-12-01",
            end_date="2026-12-03"
        )
    )

    print("\n[3] DAILY PM2.5 AVERAGES")

    pprint(
        query_tool.get_daily_averages(
            city="Bengaluru",
            pollutant="pm25",
            start_date="2026-12-01",
            end_date="2026-12-03"
        )
    )

    print("\n[4] POLLUTANT SUMMARY")

    pprint(
        query_tool.get_pollutant_summary(
            city="Bengaluru",
            start_date="2026-12-01",
            end_date="2026-12-03"
        )
    )

    print("\n[5] LATEST READINGS")

    pprint(
        query_tool.get_latest_readings(
            city="Bengaluru",
            limit=10
        )
    )

    print("\n[6] INDIVIDUAL MEASUREMENTS")

    pprint(
        query_tool.get_measurements(
            city="Bengaluru",
            pollutant="pm25",
            start_date="2026-12-01",
            end_date="2026-12-03",
            limit=5
        )
    )

    print("\n========================================")
    print("          QUERY TEST COMPLETED")
    print("========================================")


if __name__ == "__main__":
    main()
