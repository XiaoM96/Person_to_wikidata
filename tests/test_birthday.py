import httpx
import json

# Test the birthday endpoint logic
person = "Mette Frederiksen"
context = "When was Mette Frederiksen born?"

WIKIDATA_API = "https://www.wikidata.org/w/api.php"
HEADERS = {
    "User-Agent": "xiama (mailto:xiama@dtu.dk)",
    "Accept": "application/json"
}

result = {}
params = {
    "action": "wbsearchentities",
    "search": [person, context] if context else [person],  # ISSUE: should be string, not list
    "language": "en",
    "type": "item",
    "format": "json",
    "limit": 5,
}

print("Testing current implementation...")
print(f"Search parameter value: {params['search']}")
print(f"Search parameter type: {type(params['search'])}")

try:
    response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
    print(f"\nResponse status: {response.status_code}")
    print(f"Response URL: {response.url}")
    
    data = response.json()
    print(f"\nSearch results found: {len(data.get('search', []))}")
    
    if data.get("search"):
        first_result = data["search"][0]
        print(f"\nFirst result:")
        print(f"  Label: {first_result.get('label')}")
        print(f"  QID: {first_result.get('id')}")
        print(f"  Description: {first_result.get('description')}")
        
        result["person"] = first_result.get("label")
        result["qid"] = first_result.get("id")
        result["context"] = context
        
        print(f"\nCurrent function would return:")
        print(json.dumps(result, indent=2))
        
        print("\n❌ ISSUE: No 'birthday' field in result!")
        print("Expected output should include: \"birthday\": \"1977-11-19\"")
        
except Exception as e:
    print(f"Error: {e}")
