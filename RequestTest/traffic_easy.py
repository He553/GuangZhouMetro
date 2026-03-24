import requests
import json

data = {"year": 2025, "month": 5, "day": 1, "hour": 9}

headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

r = requests.post("http://localhost:5000/traffic/hour/all", data=json.dumps(data), headers=headers)
for i in r.json()['data']:
    print(i)
