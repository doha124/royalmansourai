import chromadb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_db"))

collections = client.list_collections()

print("Collections trouvées :")
for c in collections:
    print("-", c.name)