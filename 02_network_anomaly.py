import os, random
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch, helpers
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")
es = Elasticsearch(os.getenv("ELASTICSEARCH_URL"), api_key=os.getenv("ELASTIC_API_KEY"), verify_certs=True)

docs = []
now = datetime.utcnow()
hosts = ["win-desktop-01", "win-desktop-02"]
normal_procs = ["chrome.exe", "msedge.exe"]
public_ips = ["8.8.8.8", "1.1.1.1", "142.250.190.46", "20.190.129.133"]

def make_doc(ts, host, proc, dest_ip, dest_port):
    return {
        "_index": "logs-endpoint.events.network-default", "_op_type": "create",
        "_source": {
            "@timestamp": ts.isoformat() + "Z",
            "event": {"category": ["network"], "type": ["start"]},
            "host": {"name": host, "os": {"family": "windows"}},
            "process": {"name": proc},
            "network": {"protocol": "tcp"},
            "destination": {"ip": dest_ip, "port": dest_port}
        }
    }

print("Building Network Baseline (14 days, Public IPs)...")
for i in range(14 * 24):
    ts_hour = now - timedelta(days=14) + timedelta(hours=i)
    for _ in range(50):
        docs.append(make_doc(ts_hour + timedelta(minutes=random.randint(0,59)), random.choice(hosts), random.choice(normal_procs), random.choice(public_ips), 443))

print("Injecting Network Anomaly (rundll32 to Malicious IP)...")
docs.append(make_doc(now - timedelta(minutes=5), "win-desktop-01", "rundll32.exe", "185.10.15.55", 4444))

helpers.bulk(es, docs, chunk_size=2000)
print(f"Done! {len(docs)} network documents injected.")
