from fastapi import FastAPI
from pydantic import BaseModel
import httpx

app = FastAPI()


class BirthdayInput(BaseModel):
    person: str
    context: str = None
    students: str = None

'''
*Input*
``` 
{
  "person": "Mette Frederiksen",
  "context": "When was Mette Frederiksen born?"
}
```
* `person`: (string, required) - The person's name to look up in Wikidata.
*  context: (string, optional) - A question, to provide natural
context (not strictly used, but useful for RAG demos or
prompt-engineering extensions).

*Output examples*
* `POST /v1/birthday`
```
{
  "person": "Mette Frederiksen",
  "qid": "Q5015",
  "birthday": "1977-11-19",
}
'''
@app.post("/v1/birthday")
def birthday(text: BirthdayInput):
    person = text.person

    WIKIDATA_API = "https://www.wikidata.org/w/api.php"
    HEADERS = {
    "User-Agent": "xiama (mailto:xiama@dtu.dk)",
    "Accept": "application/json"
    }

    result = {}
    params = {
    "action": "wbsearchentities",
    "search": person, # the query string
    "language": "en", # specifies search language as English
    "type": "item",
    "format": "json", # output format
    "limit": 5, # limit the number of search results returned
    }
    response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)

    params = {
    "action": "wbgetentities",
    "ids": response.json()["search"][0]["id"] if response.json().get("search") else None,
    "props": "claims",
    "language": "en", # specifies search language as English
    "format": "json", # output format
    }
    response_context = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)

    result["person"] = response.json().get("search", [])[0].get("label") if response.json().get("search") else None
    result["qid"] = response.json()["search"][0]["id"] if response.json().get("search") else None
    result["birthday"] = response_context.json()['entities'][result["qid"]]['claims']['P569'][0]['mainsnak']['datavalue']['value']['time']
    result["birthday"] = result["birthday"].lstrip('+').split('T')[0] if result["birthday"] else None

    return result



'''
# output example
{
  "person": "Niels Bohr",
  "qid": "Q7085",
  "students": [
    {"label": "Aage Bohr", "qid": "Q103854"},
    {"label": "Oskar Klein", "qid": "Q251524"},
    ...
  ]
}
'''
@app.post("/v1/students")
def students(text: BirthdayInput):
    person = text.person
    students = text.students

    WIKIDATA_API = "https://www.wikidata.org/w/api.php"
    HEADERS = {
    "User-Agent": "xiama (mailto:xiama@dtu.dk)",
    "Accept": "application/json"
    }

    result = {}
    params = {
    "action": "wbsearchentities",
    "search": person, # the query string
    "language": "en", # specifies search language as English
    "type": "item",
    "format": "json", # output format
    "limit": 5, # limit the number of search results returned
    }
    response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
    result["person"] = response.json().get("search", [])[0].get("label") if response.json().get("search") else None
    result["qid"] = response.json()["search"][0]["id"] if response.json().get("search") else None

    # Step 2: Get entity claims (including students)
    params = {
        "action": "wbgetentities",
        "ids": result["qid"],
        "props": "claims",
        "format": "json",
    }
    entity_response = httpx.get(WIKIDATA_API, params=params, headers=HEADERS)
    entity_data = entity_response.json()
    claims = entity_data["entities"][result["qid"]].get("claims", {})

    students_list = []
    if "P185" in claims:
        doctoral_students = claims["P185"]
        print(f"  Found {len(doctoral_students)} doctoral students")
        
        # Step 4: Get labels for each student
        print("\n✓ Step 4: Fetch student labels")
        for student_claim in doctoral_students:
            student_qid = student_claim["mainsnak"]["datavalue"]["value"]["id"]
            
            # Get student's label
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
                print(f"    - {student_label} ({student_qid})")
                
    result["students"] = students_list
    if len(result["students"]) == 0:
        return {"message": f"No students found for {person}."}
    else: 
        return result


'''
# output example
{
  "person": "Niels Bohr",
  "qid": "Q7085",
  "birthday": "1885-10-07",
  "students": [
    {"label": "Aage Bohr", "qid": "Q103854"},
    {"label": "Oskar Klein", "qid": "Q251524"},
    ...
  ]
}
'''
@app.post("/v1/all")
def all(text: BirthdayInput):
    person = text.person
    result = birthday(text)
    students_result = students(text)
    result["students"] = students_result["students"] if "students" in students_result else []

    if len(result["students"]) == 0:
        return {"message": f"No students found for {person}.", "results": result}
    else: 
        return result




'''

    # SPARQL endpoint URL for Scholarly Wikidata Query Service
    endpoint_url = "https://query-scholarly.wikidata.org/sparql"

    # SPARQL queries with respect to the person and context
    query = """
        # SPARQL query to retrieve the person
        SELECT ?person WHERE {
            wd:Q20980928 rdfs:label ?person .
            FILTER (LANG(?person) = "en")
        }
        # SPARQL query to retrieve the QID
            SELECT ?qid WHERE {
            wd:Q20980928 wdt:P31 ?qid .
            }
        # SPARQL query to retrieve the birthday
         SELECT ?birthday WHERE {
           wd:Q20980928 wdt:P569 ?birthday .
           }

        """

    # HTTP headers with User - Agent
    headers = {
        "Accept": "application/json",
        "User-Agent": "User: xiama, xiama@dtu.dk"
        }
    # Perform the query
    response = requests.get(endpoint_url, params={'query': query}, headers=headers)
    # Check for successful response
    if response.status_code == 200:
        results = response.json()
        # Iterate over and print each result
        for result in results["results"]["bindings"]:
            print(result)
    else:
        print(f"Query failed with status code {response.status_code}: {response.text}")

    return result

'''









