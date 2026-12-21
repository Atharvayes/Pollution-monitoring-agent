
from services.groq_client import groq_client
from services.openaq_client import openaq_client
from database.connection import test_database


def main():

    print("\n" + "=" * 45)
    print("       AIRQUALITY MAS CONNECTION TEST")
    print("=" * 45)

    # Test Groq
    print("\n[1] Testing Groq...")

    try:
        response = groq_client.test_connection()
        print("SUCCESS:", response)

    except Exception as e:
        print("FAILED:", str(e))

    # Test OpenAQ
    print("\n[2] Testing OpenAQ...")

    try:
        response = openaq_client.test_connection()

        print("SUCCESS: OpenAQ connected")
        print("Records received:", len(response.get("results", [])))

    except Exception as e:
        print("FAILED:", str(e))

    # Test SQLite
    print("\n[3] Testing SQLite...")

    try:
        test_database()
        print("SUCCESS: SQLite connected")

    except Exception as e:
        print("FAILED:", str(e))

    print("\n" + "=" * 45)
    print("           TEST COMPLETED")
    print("=" * 45)


if __name__ == "__main__":
    main()
