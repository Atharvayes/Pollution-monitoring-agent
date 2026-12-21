
from pprint import pprint

from agents.orchestrator import orchestrator_agent


def main():

    print("\n========================================")
    print("       AIRQUALITY MAS ORCHESTRATOR")
    print("========================================")

    user_request = (
    "What is the average PM2.5 concentration in Bengaluru "
    "between December 1 and December 3, 2026?"
    )

    print("\n[USER REQUEST]")
    print(user_request)

    result = orchestrator_agent.run(user_request)

    print("\n========== FINAL RESPONSE ==========")
    pprint(result)

    print("\n========================================")
    print("       ORCHESTRATOR TEST COMPLETED")
    print("========================================")


if __name__ == "__main__":
    main()
