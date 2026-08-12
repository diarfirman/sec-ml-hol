import os, random
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch, helpers
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")
es = Elasticsearch(os.getenv("ELASTICSEARCH_URL"), api_key=os.getenv("ELASTIC_API_KEY"), verify_certs=True)

docs = []
now = datetime.utcnow()
hosts = ["win-server-01", "win-server-02"]
admin_users = ["admin", "it-support"]

def make_doc(ts, host, user, logon_type):
    return {
        "_index": "logs-windows.security-default", "_op_type": "create",
        "_source": {
            "@timestamp": ts.isoformat() + "Z",
            "event": {"category": ["authentication"], "type": ["authentication_success"], "action": ["logged-in"], "code": "4624"},
            "host": {"name": host, "os": {"family": "windows"}},
            "user": {"name": user},
            "source": {"ip": "10.0.0.15"},
            "winlog": {"event_data": {"LogonType": str(logon_type), "TargetUserName": user}}
        }
    }

print("Building Auth Baseline (14 days, Admins RDP-ing)...")
for i in range(14 * 24):
    ts_hour = now - timedelta(days=14) + timedelta(hours=i)
    for _ in range(30):
        docs.append(make_doc(ts_hour + timedelta(minutes=random.randint(0,59)), random.choice(hosts), random.choice(admin_users), 10))

print("Injecting Auth Anomaly (HR user doing RDP)...")
docs.append(make_doc(now - timedelta(minutes=5), "win-server-01", "hr-jessica", 10))

helpers.bulk(es, docs, chunk_size=2000)
print(f"Done! {len(docs)} auth documents injected.")
