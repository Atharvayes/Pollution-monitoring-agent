
from pprint import pprint

from tools.analytics_tool import analytics_tool


def main():

    print("\n========================================")
    print("         ANALYTICS TOOL TEST")
    print("========================================")

    result = analytics_tool.generate_dashboard(
        city="Bengaluru",
        start_date="2026-12-01",
        end_date="2026-12-03",
        pollutant="pm25"
    )

    print("\n========== ANALYTICS REPORT ==========")

    pprint(result)

    print("\n========================================")
    print("       ANALYTICS TEST COMPLETED")
    print("========================================")


if __name__ == "__main__":
    main()
