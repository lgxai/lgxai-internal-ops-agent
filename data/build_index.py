"""
Build ChromaDB search index from:
1. HubSpot deal notes (fetched via API)
2. Knowledge base markdown files

Run once (or re-run to rebuild): python data/build_index.py
"""
import os
import json
import re
from pathlib import Path

import requests
import chromadb
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent.parent / ".env")

HUBSPOT_TOKEN = os.environ["HUBSPOT_ACCESS_TOKEN"]
BASE = "https://api.hubapi.com"
HEADERS = {"Authorization": f"Bearer {HUBSPOT_TOKEN}"}

DB_PATH = Path(__file__).parent / "chroma_db"
KB_PATH = Path(__file__).parent.parent / "knowledge_base"
DEAL_IDS_PATH = Path(__file__).parent / "deal_ids.json"


def fetch_deal_description(deal_id: str) -> str:
    r = requests.get(
        f"{BASE}/crm/v3/objects/deals/{deal_id}?properties=dealname,description,amount,dealstage,closedate",
        headers=HEADERS,
    )
    if not r.ok:
        return ""
    return r.json()["properties"].get("description", "") or ""


def chunk_markdown(text: str, source: str) -> list[dict]:
    """Split markdown into sections by ## heading."""
    chunks = []
    sections = re.split(r"\n(?=## )", text)
    for section in sections:
        section = section.strip()
        if len(section) < 50:
            continue
        # Further split long sections into ~500 char chunks
        if len(section) > 800:
            words = section.split()
            current, buf = [], []
            for word in words:
                buf.append(word)
                if len(" ".join(buf)) > 600:
                    chunks.append({"text": " ".join(current + buf), "source": source})
                    current = buf[-10:]
                    buf = []
            if buf:
                chunks.append({"text": " ".join(current + buf), "source": source})
        else:
            chunks.append({"text": section, "source": source})
    return chunks


def main():
    client = chromadb.PersistentClient(path=str(DB_PATH))

    # Wipe and recreate collections
    for name in ["job_history", "knowledge_base"]:
        try:
            client.delete_collection(name)
        except Exception:
            pass

    jobs_col = client.create_collection("job_history")
    kb_col = client.create_collection("knowledge_base")

    # --- Index deal notes ---
    deals = json.loads(DEAL_IDS_PATH.read_text())
    print(f"Indexing {len(deals)} deals...")

    docs, ids, metas = [], [], []
    for deal in deals:
        description = fetch_deal_description(deal["id"])
        if description:
            text = f"{deal['name']}\n\n{description}"
            docs.append(text)
            ids.append(f"deal_{deal['id']}_0")
            metas.append({"deal_id": deal["id"], "deal_name": deal["name"], "source": "hubspot"})
            print(f"  {deal['name'][:55]} — indexed")
        else:
            print(f"  {deal['name'][:55]} — no description, skipped")

    if docs:
        jobs_col.add(documents=docs, ids=ids, metadatas=metas)
    print(f"Job history index: {len(docs)} chunks\n")

    # --- Index knowledge base ---
    kb_files = list(KB_PATH.glob("*.md"))
    print(f"Indexing {len(kb_files)} knowledge base files...")

    kb_docs, kb_ids, kb_metas = [], [], []
    for kb_file in kb_files:
        text = kb_file.read_text(encoding="utf-8")
        chunks = chunk_markdown(text, kb_file.name)
        for i, chunk in enumerate(chunks):
            kb_docs.append(chunk["text"])
            kb_ids.append(f"kb_{kb_file.stem}_{i}")
            kb_metas.append({"source": kb_file.name, "file": kb_file.stem})
        print(f"  {kb_file.name} — {len(chunks)} chunks")

    if kb_docs:
        kb_col.add(documents=kb_docs, ids=kb_ids, metadatas=kb_metas)
    print(f"Knowledge base index: {len(kb_docs)} chunks\n")

    # --- Validation queries ---
    print("=== Validation queries ===")
    q1 = "flat roof EPDM replacement commercial"
    r1 = jobs_col.query(query_texts=[q1], n_results=3)
    print(f"\nJob search: '{q1}'")
    for doc, meta in zip(r1["documents"][0], r1["metadatas"][0]):
        print(f"  > {meta['deal_name'][:60]}")

    q2 = "repointing mortar mix Victorian brickwork"
    r2 = kb_col.query(query_texts=[q2], n_results=3)
    print(f"\nKB search: '{q2}'")
    for doc, meta in zip(r2["documents"][0], r2["metadatas"][0]):
        print(f"  > [{meta['source']}] {doc[:80]}...")

    print("\nIndex build complete.")


if __name__ == "__main__":
    main()
