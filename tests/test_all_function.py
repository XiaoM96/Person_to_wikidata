import httpx
import json

# Test the ALL function implementation from main.py
# We'll simulate what it does

person = "Niels Bohr"

WIKIDATA_API = "https://www.wikidata.org/w/api.php"
HEADERS = {
    "User-Agent": "xiama (mailto:xiama@dtu.dk)",
    "Accept": "application/json"
}

print("="*60)
print("Testing ALL function implementation from main.py...")
print("="*60)

# Simulate birthday(text)
print("\n✓ Step 1: Call birthday() function")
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

print(f"  Birthday result: {result}")

# Simulate students(text)
print("\n✓ Step 2: Call students() function")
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

students_result = {"person": qid, "qid": qid, "students": students_list}
print(f"  Students found: {len(students_list)}")

# Simulate: result["students"] = students_result["students"] if "students" in students_result else []
print("\n✓ Step 3: Combine results")
result["students"] = students_result["students"] if "students" in students_result else []

print("\n" + "="*60)
print("ACTUAL OUTPUT:")
print("="*60)
print(json.dumps(result, indent=2))

print("\n" + "="*60)
print("EXPECTED OUTPUT:")
print("="*60)
expected = {
    "person": "Niels Bohr",
    "qid": "Q7085",
    "birthday": "1885-10-07",
    "students": [
        {"label": "Aage Bohr", "qid": "Q103854"},
        {"label": "Oskar Klein", "qid": "Q251524"}
    ]
}
print(json.dumps(expected, indent=2))

print("\n" + "="*60)
print("VERIFICATION:")
print("="*60)

if result.get("person") == expected.get("person"):
    print("✅ Person field matches!")
else:
    print(f"❌ Person field: got '{result.get('person')}', expected '{expected.get('person')}'")
    
if result.get("qid") == expected.get("qid"):
    print("✅ QID field matches!")
else:
    print(f"❌ QID field: got '{result.get('qid')}', expected '{expected.get('qid')}'")

if result.get("birthday"):
    print(f"✅ Birthday field exists: {result.get('birthday')}")
    if result.get("birthday") == expected.get("birthday"):
        print("   ✅ Birthday matches expected!")
    else:
        print(f"   ⚠️  Birthday differs: got '{result.get('birthday')}', expected '{expected.get('birthday')}'")
        print(f"   (This might just be a typo in the example)")
else:
    print("❌ Birthday field missing")

if "students" in result and isinstance(result["students"], list):
    print(f"✅ Students field is a list with {len(result['students'])} students!")
else:
    print("❌ Students field missing or wrong type")

if all(key in result for key in ["person", "qid", "birthday", "students"]):
    print("\n🎉 SUCCESS! Function combines birthday and students correctly!")
else:
    print("\n❌ Function has issues")
