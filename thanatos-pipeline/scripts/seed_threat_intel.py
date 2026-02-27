import chromadb
import os
from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")

client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(name="threat_intel")

threat_samples = [
    "MITRE ATT&CK T1059 - Command and Scripting Interpreter",
    "MITRE ATT&CK T1078 - Valid Accounts abuse for persistence",
    "Phishing login page mimicking Microsoft or Google",
    "Crypto wallet drain smart contract with unlimited token approval",
    "Unusual outbound traffic spike indicating possible data exfiltration",
    "Passkey session hijacking via browser token theft"
]

collection.add(
    documents=threat_samples,
    ids=[f"threat_{i}" for i in range(len(threat_samples))]
)

print("Threat intelligence seeded successfully.")