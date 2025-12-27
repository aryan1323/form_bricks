import requests
import json
import time
import random

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"
OUTPUT_FILE = "seed_data.json"


def parse_llm_json(text):
    try:
        start = text.find("{")
        if start == -1:
            return None
        decoder = json.JSONDecoder()
        obj, _ = decoder.raw_decode(text[start:])
        return obj
    except Exception:
        return None


def llm_request(prompt, retries=3):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.4, "top_p": 0.9},
    }

    for _ in range(retries):
        try:
            res = requests.post(OLLAMA_API_URL, json=payload, timeout=120)
            res.raise_for_status()
            parsed = parse_llm_json(res.json()["response"])
            if parsed:
                return parsed
        except Exception:
            time.sleep(1)

    return None


def generate_surveys():
    prompt = """
Generate EXACTLY 5 SaaS surveys.

Rules:
- Output JSON only
- Each survey must include:
  name, status, type, displayOption, languages, questions
- status: draft | inProgress | paused | completed
- type: link | app
- displayOption: displayOnce | displayMultiple | respondMultiple | displaySome
- languages must be an empty array
- Each survey has 1–5 questions
- Each question has a unique id
- No survey id field

Allowed question types:
address, cta, consent, date, fileUpload, matrix,
multipleChoiceMulti, multipleChoiceSingle, nps,
openText, pictureSelection, rating, cal, ranking, contactInfo

Rules for questions:
- headline.default is required
- inputType only for text questions
- rating must include rating.range (3|4|5|6|7|10) and rating.scale (number|smiley|star)
- No extra fields

Format:
{
  "surveys": [
    {
      "name": "Survey name",
      "status": "inProgress",
      "type": "link",
      "displayOption": "displayOnce",
      "languages": [],
      "questions": [
        {
          "id": "q1",
          "type": "openText",
          "headline": { "default": "Question text?" },
          "inputType": "text",
          "required": true
        }
      ]
    }
  ]
}
"""
    data = llm_request(prompt)
    if not data or "surveys" not in data:
        return []
    return data["surveys"]


def generate_responses(surveys):
    responses = []

    for survey in surveys:
        prompt = f"""
Generate at least ONE realistic user response.

Survey:
{json.dumps(survey, indent=2)}

Rules:
- Answer every question using its id
- Respect question type (rating as number, nps as number, date as ISO string)
- Output JSON only

Format:
{{
  "responses": [
    {{
      "data": {{
        "q1": "answer",
        "q2": 5
      }}
    }}
  ]
}}
"""
        data = llm_request(prompt)
        if not data or "responses" not in data:
            continue

        for r in data["responses"]:
            responses.append({"survey_name": survey["name"], "data": r["data"]})

    return responses


def get_dashboard_users():
    names = [
        ("Alice", "Admin"),
        ("Bob", "Manager"),
        ("Charlie", "Owner"),
        ("David", "Lead"),
        ("Eve", "Product"),
        ("Frank", "Growth"),
        ("Grace", "Ops"),
        ("Hank", "Strategy"),
        ("Ivy", "UX"),
        ("Jack", "Tech"),
    ]

    roles = ["owner", "manager"]
    users = []

    for first, last in names:
        users.append(
            {
                "email": f"{first.lower()}.{last.lower()}@example.com",
                "name": f"{first} {last}",
                "role": random.choice(roles),
            }
        )

    return users


def main():
    surveys = generate_surveys()
    if len(surveys) != 5:
        return

    responses = generate_responses(surveys)
    users = get_dashboard_users()

    final_data = {
        "seedData": {
            "dashboardUsers": users,
            "surveys": surveys,
            "responses": responses,
        }
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2)


if __name__ == "__main__":
    main()
