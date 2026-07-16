import json
import uuid

import requests

URL = 'http://localhost:8000/api/v1/payments'

payments = json.load(open('scripts/dataset.json'))


for payment in payments:
    requests.post(URL, json=payment, headers={'X-Idempotency-Key': str(uuid.uuid4())})
