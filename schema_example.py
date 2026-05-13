import requests
import json

# Our openrouter.ai token
TOKEN="YOUR Router Token Goes Here"

# Which LLM we want to use
MODEL = "google/gemini-3.1-flash-lite"


PROMPT = f"""
How old is Mars?
"""

print("""
# -------------------------------------------------------------------------------------
#
# Here's an example without using a JSON schema...
#
# -------------------------------------------------------------------------------------
""")

response = requests.post(
  "https://openrouter.ai/api/v1/chat/completions",
  headers={ "Authorization": TOKEN,"Content-Type": "application/json",},
  json={
    "model": MODEL,
    "messages": [{"role": "user", "content": PROMPT},],
  },
)


data = response.json()
print("="*40)
# Let's see the structure of the response
print(json.dumps(data, indent=4))







print("""
# -------------------------------------------------------------------------------------
#
# Here's an example with a small JSON Schema
#
# -------------------------------------------------------------------------------------
""")

PROMPT = f"""
How old is Mars?
"""


response = requests.post(
  "https://openrouter.ai/api/v1/chat/completions",
  headers={ "Authorization": f"{TOKEN}","Content-Type": "application/json",
  },
  json={
    "model": MODEL,
    "messages": [{"role": "user", "content": PROMPT},],

    "response_format": {
      "type": "json_schema",
      "json_schema": {
        "name": "question", # Need to give it a name 
        "strict": True,     # Should the LLM output adhere strictly to the schema
        "schema": {
          # The result should be a dict of some sort
          "type": "object", 
          ############################################################################################
          "properties": 
            {
              "age_planet": {"type": "integer", "description": "Age of planet in billions of years"},
              "about_planet": {"type": "boolean"},
              "commentary":   {"type": "string"},

            },
          ###############################################################################################
          # Which fields in our schema are required to be included in the output.
          "required": ["about_planet","commentary","age_planet",],
        },
      },
    },
  },
)

data = response.json()
# # print("="*40)
# print(json.dumps(data, indent=4))
# print("-"*40)
# print(data["choices"][0]["message"]["content"])
# print("."*40)

# We get the body of the response which in this case is a string containing JSON
raw_content = data["choices"][0]["message"]["content"]
# We deserialize the JSON
data_structure = json.loads(raw_content)
# Now we can output it
print(json.dumps(data_structure,indent=4))

print("""
# -------------------------------------------------------------------------------------
#
# Here's an example with a JSON Schema which has a list type
#
# -------------------------------------------------------------------------------------
""")

response = requests.post(
  "https://openrouter.ai/api/v1/chat/completions",
  headers={ "Authorization": f"{TOKEN}","Content-Type": "application/json",
  },
  json={
    "model": MODEL,
    "messages": [{"role": "user", "content": PROMPT},],
    "response_format": {
      "type": "json_schema",
      "json_schema": {
        "name": "question", # Need to give it a name 
        "strict": True,     # Should the LLM output adhere strictly to the schema
        "schema": {
          # The result should be a dict of some sort
          "type": "object", 
          ############################################################################################
          "properties": 
            {
              "about_moon":   {"type": "boolean"},
              "about_planet": {"type": "boolean"},
              # We can add a description to the schema. The LLM will see the description, along
              # with the names of the fields and the types. It will use this to try to complete
              # the response.
              "age_planet":   {"type": "integer", "description": "Age of planet in millions of Years"},

              "commentary":   {"type": "string"},

              # This a list type
              "moons":        {"type": "array",
                                "items": {
                                          # This could be any other type of object.
                                          "type": "string"
                                          }
                              }
            },
          ###############################################################################################
          # Which fields in our schema are required to be included in the output.
          "required": ["about_moon","about_planet","commentary"],
        },
      },
    },
  },
)

data = response.json()
raw_content = data["choices"][0]["message"]["content"]
data_structure = json.loads(raw_content)
print(json.dumps(data_structure,indent=4))

print("""
# -------------------------------------------------------------------------------------
#
# Now lets try iterating over a list of inputs, and getting facts from the LLM
#
# -------------------------------------------------------------------------------------
""")

planets = """

Mercury
Venus
Earth
Mars
Jupiter
Uranus
Neptune
Pluto

""".strip().split("\n")

# This function wraps the web request to the API
def make_llm_request(PROMPT,SCHEMA,REQUIRED_FIELDS):

  response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={ "Authorization": f"{TOKEN}", "Content-Type": "application/json",},
    json={
      "model": MODEL,
      "messages": [

        {"role": "user", "content": PROMPT},
      ],
      "response_format": {
        "type": "json_schema",
        "json_schema": {
          "name": "question", # Need to give it a name 
          "strict": True,     # Should the LLM output adhere strictly to the schema
          "schema": {

            # The result should be a dict of some sort
            "type": "object", 
            "properties": 

             SCHEMA,
            # Which fields in our schema are required to be included in the output.
            "required": REQUIRED_FIELDS,
          },
        },
      },
    },
  )
  data = response.json()
  raw_content = data["choices"][0]["message"]["content"]
  data_structure = json.loads(raw_content)
  return data_structure

# This is our helper function, it contains the prompt, the schema, and the required fields.
def get_planet_facts(planet):

  PROMPT = f" How old is {planet}?"

  SCHEMA = {

              "about_moon":{"type":"boolean"},
              "about_planet":{"type":"boolean"},
              # We can add a description to the schema. The LLM will see the description, along
              # with the names of the fields and the types. It will use this to try to complete
              # the response.
              "age_planet":{"type":"integer","description":"Age of planet in millions of Years"},

              "commentary":{"type":"string"},

              # This a list type
              "moons": {
                        "type": "array",
                        "items": {
                          # This could be any other type of object.
                          "type": "string"
                        }
                      }
              }
  REQUIRED_FIELDS = ["about_moon","about_planet","commentary"]
  output = make_llm_request(PROMPT,SCHEMA,REQUIRED_FIELDS)
  return output

print("""
# -------------------------------------------------------------------------------------
#
# Lets use it!
#
# -------------------------------------------------------------------------------------
""")
for planet in planets:
  print("="*80)
  print(planet)
  print("-"*80)
  facts = get_planet_facts(planet)
  print(json.dumps(facts,indent=4))