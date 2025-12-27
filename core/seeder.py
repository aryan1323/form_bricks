import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FORMBRICKS_API_KEY")
ENV_ID = os.getenv("FORMBRICKS_ENVIRONMENT_ID")
ORG_ID = "cmjiq7xig0001pq0162sa8q6u"

BASE_URL = "http://localhost:3000"
API_V1 = f"{BASE_URL}/api/v1"
API_V2 = f"{BASE_URL}/api/v2"

HEADERS = {
    "x-api-key": API_KEY,
    "Content-Type": "application/json",
}

DATA_FILE = "seed_data.json"


def run_seeder():
    if not API_KEY or not ENV_ID:
        return

    if not os.path.exists(DATA_FILE):
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        seed_data = json.load(f)["seedData"]

    surveys = seed_data.get("surveys", [])
    responses = seed_data.get("responses", [])
    users = seed_data.get("dashboardUsers", [])

    survey_map = {}

    for survey in surveys:
        payload = {
            "environmentId": ENV_ID,
            "name": survey["name"],
            "type": "link",
            "status": "inProgress",
            "questions": survey["questions"],
        }

        try:
            res = requests.post(
                f"{API_V1}/management/surveys",
                headers=HEADERS,
                json=payload,
                timeout=10,
            )
            print(res.status_code)

            if res.status_code in (200, 201):
                data = res.json()["data"]
                survey_map[data["name"]] = data["id"]

        except Exception:
            pass

    if not survey_map:
        return

    for response in responses:
        survey_name = response.get("survey_name")

        if survey_name not in survey_map:
            continue

        payload = {
            "surveyId": survey_map[survey_name],
            "finished": True,
            "data": response["data"],
        }

        try:
            res = requests.post(
                f"{API_V1}/client/{ENV_ID}/responses",
                json=payload,
                timeout=10,
            )
            print(res.status_code)
        except Exception:
            pass

    for user in users:
        payload = {
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "isActive": True,
        }

        try:
            res = requests.post(
                f"{API_V2}/organizations/{ORG_ID}/users",
                headers=HEADERS,
                json=payload,
                timeout=10,
            )
            print(res.status_code)
        except Exception:
            pass


if __name__ == "__main__":
    run_seeder()
