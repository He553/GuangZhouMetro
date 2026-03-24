import requests
import json

data = {"quarter": 2, "month": 5, "day": 1, "hour": 9}

headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

r = requests.post("http://localhost:5000/chart/aggregate", data=json.dumps(data), headers=headers)

d = r.json()
print(d['message'])
