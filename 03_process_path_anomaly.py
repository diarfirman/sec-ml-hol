import os, random
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch, helpers
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")
es = Elasticsearch(os.getenv("ELASTICSEARCH_URL"), api_key=os.getenv("ELASTIC_API_KEY"), verify_certs=True)

docs = []
now = datetime.utcnow()
hosts = ["win-server-01", "win-server-02"]
normal_paths = ["C:\\Windows\\System32", "C:\\Program Files\\App"]

def make_doc(ts, host, proc, wd):
    return {
        "_index": "logs-endpoint.events.process-default", "_op_type": "create",
        "_source": {
            "@timestamp": ts.isoformat() + "Z",
            "event": {"category": ["process"], "type": ["start"]},
            "host": {"name": host, "os": {"family": "windows"}},
            "user": {"name": "admin"},
            "process": {"name": proc, "executable": f"{wd}\\{proc}", "working_directory": wd}
        }
    }

print("Building Path Baseline (14 days)...")
for i in range(14 * 24):
    ts_hour = now - timedelta(days=14) + timedelta(hours=i)
    for _ in range(50):
        docs.append(make_doc(ts_hour + timedelta(minutes=random.randint(0,59)), random.choice(hosts), "svchost.exe", random.choice(normal_paths)))

print("Injecting Path Anomaly (Process from C:\\Users\\Public)...")
docs.append(make_doc(now - timedelta(minutes=5), "win-server-01", "malware.exe", "C:\\Users\\Public"))

helpers.bulk(es, docs, chunk_size=2000)
print(f"Done! {len(docs)} process/path documents injected.")
