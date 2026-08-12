import os, random, string
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch, helpers
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")
es = Elasticsearch(os.getenv("ELASTICSEARCH_URL"), api_key=os.getenv("ELASTIC_API_KEY"), verify_certs=True)

docs = []
now = datetime.utcnow()
hosts = ["win-desktop-01", "win-server-01"]
users = ["admin", "jdoe"]
normal_scripts = ["Get-Service", "Write-Host 'OK'", "$PSVersionTable", "Get-Process | Sort-Object CPU"]

def make_doc(ts, host, user, script_text):
    return {
        "_index": "logs-windows.powershell-default", "_op_type": "create",
        "_source": {
            "@timestamp": ts.isoformat() + "Z",
            "event": {"category": ["process"], "provider": "Microsoft-Windows-PowerShell"},
            "host": {"name": host, "os": {"family": "windows"}},
            "user": {"name": user},
            "powershell": {"file": {"script_block_text": script_text}}
        }
    }

print("Building Script Baseline (14 days)...")
for i in range(14 * 24):
    ts_hour = now - timedelta(days=14) + timedelta(hours=i)
    for _ in range(30):
        docs.append(make_doc(ts_hour + timedelta(minutes=random.randint(0,59)), random.choice(hosts), random.choice(users), random.choice(normal_scripts)))

print("Injecting High Info Content (Obfuscated) Anomaly...")
anomaly_ts = now - timedelta(minutes=5)
malicious_b64 = "JABzAD0ATgBlAHcALQBPAGIAagBlAGMAdAAgAEkATwAuAE0AZQBtAG8AcgB5AFMAdAByAGUAYQBtACgAWwBDAG8AbgB2AGUAcgB0AF0AOgA6AEYAcgBvAG0AQgBhAHMAZQA2ADQAUwB0AHIAaQBuAGcAKAAiAEgA" * 15
docs.append(make_doc(anomaly_ts, "win-desktop-01", "jdoe", f"powershell -enc {malicious_b64}"))

helpers.bulk(es, docs, chunk_size=2000)
print(f"Done! {len(docs)} powershell documents injected.")
