
from pprint import pprint

from tools.storage_tool import storage_tool


def main():

    print("\n========================================")
    print("          STORAGE TOOL TEST")
    print("========================================")

    result = storage_tool.store(
        city="Bengaluru",
        country="India",
        start_date="2026-12-01",
        end_date="2026-12-03",
        pollutants=["pm25", "pm10", "no2"],
        include_latest=True
    )

    print("\n========== STORAGE REPORT ==========")

    pprint(result)

    print("\n========================================")
    print("          STORAGE TEST COMPLETED")
    print("========================================")


if __name__ == "__main__":
    main()
