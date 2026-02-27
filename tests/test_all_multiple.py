import httpx
import json

# Test ALL function with multiple people
test_people = ["Albert Einstein", "Marie Curie"]

WIKIDATA_API = "https://www.wikidata.org/w/api.php"
HEADERS = {
    "User-Agent": "xiama (mailto:xiama@dtu.dk)",
    "Accept": "application/json"
}

for person in test_people:
    print("="*60)
    print(f"Testing: {person}")
    print("="*60)
    
    # Simulate birthday(text)
    result = {}
    params = {
        "action": "wbsearchentities",
        "search": person,
        "language": "en",
        "type": "item",
        "format": "json",
        "limit": 5,
    }
    response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)

    params = {
        "action": "wbgetentities",
        "ids": response.json()["search"][0]["id"] if response.json().get("search") else None,
        "props": "claims",
        "language": "en",
        "format": "json",
    }
    response_context = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)

    result["person"] = response.json().get("search", [])[0].get("label") if response.json().get("search") else None
    result["qid"] = response.json()["search"][0]["id"] if response.json().get("search") else None
    result["birthday"] = response_context.json()['entities'][result["qid"]]['claims']['P569'][0]['mainsnak']['datavalue']['value']['time']
    result["birthday"] = result["birthday"].lstrip('+').split('T')[0] if result["birthday"] else None

    # Simulate students(text)
    params = {
        "action": "wbsearchentities",
        "search": person,
        "language": "en",
        "type": "item",
        "format": "json",
        "limit": 5,
    }
    response2 = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
    qid = response2.json()["search"][0]["id"] if response2.json().get("search") else None

    params = {
        "action": "wbgetentities",
        "ids": qid,
        "props": "claims",
        "format": "json",
    }
    entity_response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
    entity_data = entity_response.json()
    claims = entity_data["entities"][qid].get("claims", {})

    students_list = []
    if "P185" in claims:
        doctoral_students = claims["P185"]
        
        for student_claim in doctoral_students:
            student_qid = student_claim["mainsnak"]["datavalue"]["value"]["id"]
            
            params = {
                "action": "wbgetentities",
                "ids": student_qid,
                "props": "labels",
                "languages": "en",
                "format": "json",
            }
            student_response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
            student_data = student_response.json()
            
            if "en" in student_data["entities"][student_qid].get("labels", {}):
                student_label = student_data["entities"][student_qid]["labels"]["en"]["value"]
                students_list.append({"label": student_label, "qid": student_qid})

    students_result = {"students": students_list}
    result["students"] = students_result["students"] if "students" in students_result else []

    print(json.dumps(result, indent=2))
    print()
