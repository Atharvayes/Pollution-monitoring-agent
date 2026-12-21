
from pprint import pprint

from tools.extraction_tool import extraction_tool


def main():

    print("\n========================================")
    print("       EXTRACTION TOOL TEST")
    print("========================================")

    result = extraction_tool.extract(
        city="Bengaluru",
        country="India",
        start_date="2026-11-01",
        end_date="2026-11-03",
        pollutants=["pm25", "pm10", "no2"],
        include_latest=True
    )

    print("\n========== EXTRACTION SUMMARY ==========")

    pprint(result["summary"])

    print("\n========== LOCATIONS ==========")

    for location in result["locations"][:5]:
        pprint(location)

    print("\n========== SAMPLE HISTORICAL DATA ==========")

    for record in result["historical_records"][:5]:
        pprint(record)

    print("\n========== SAMPLE LATEST DATA ==========")

    for record in result["latest_records"][:5]:
        pprint(record)

    print("\n========================================")
    print("       EXTRACTION TEST COMPLETED")
    print("========================================")


if __name__ == "__main__":
    main()
