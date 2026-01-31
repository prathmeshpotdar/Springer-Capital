import os
import random
import requests
import uuid
from datetime import datetime, timedelta
from faker import Faker
import time

# Load config from .env if available
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Simple env loader
try:
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                if not os.environ.get(k):
                    os.environ[k] = v
except:
    pass

HUBSPOT_ACCESS_TOKEN = os.environ.get("HUBSPOT_ACCESS_TOKEN")
BASE_URL = "https://api.hubapi.com/crm/v3/objects/deals"

def create_deals(count=10):
    if not HUBSPOT_ACCESS_TOKEN or "YOUR_ACCESS_TOKEN" in HUBSPOT_ACCESS_TOKEN:
        print("Error: HUBSPOT_ACCESS_TOKEN not set in .env or environment.")
        print("Please obtain a Private App Access Token from your HubSpot Developer Portal.")
        return

    fake = Faker()
    headers = {
        "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    print(f"Generating {count} test deals...")
    
    stages = ["appointmentscheduled", "qualifiedtobuy", "presentationscheduled", "decisionmakerbought", "contractsent", "closedwon", "closedlost"]
    pipelines = ["default"]

    for i in range(count):
        deal_name = f"{fake.company()} - {fake.catch_phrase()}"
        amount = str(random.randint(1000, 50000))
        create_date = fake.date_time_between(start_date='-60d', end_date='now')
        close_date = fake.date_time_between(start_date='now', end_date='+30d')
        
        properties = {
            "dealname": deal_name,
            "amount": amount,
            "dealstage": random.choice(stages),
            "pipeline": random.choice(pipelines),
            "closedate": close_date.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "hubspot_owner_id": "" # Optional, skipping for now
        }

        try:
            response = requests.post(BASE_URL, headers=headers, json={"properties": properties})
            if response.status_code == 201:
                print(f"[{i+1}/{count}] Created: {deal_name} (${amount})")
            else:
                print(f"[{i+1}/{count}] Failed: {response.text}")
        except Exception as e:
            print(f"[{i+1}/{count}] Error: {str(e)}")
            
        time.sleep(0.5) # Avoid rate limits

    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            count = int(sys.argv[1])
        except:
            count = 10
    else:
        count = 10
        
    create_deals(count)
