"""Build a PropertyGraphIndex from the SEC filings in data/ and persist it.
Anthropic (Haiku) for extraction, local fastembed for vectors."""
import os
import time

from llama_index.core import PropertyGraphIndex, SimpleDirectoryReader

from config import configure

DATA = "data"
STORAGE = "storage"


def main():
    configure()
    docs = SimpleDirectoryReader(DATA).load_data()
    print(f"loaded {len(docs)} document(s) from {DATA}/")

    t0 = time.time()
    index = PropertyGraphIndex.from_documents(docs, show_progress=True)
    index.storage_context.persist(persist_dir=STORAGE)

    print(f"built + persisted in {time.time() - t0:.0f}s")
    print("storage files:", os.listdir(STORAGE))


if __name__ == "__main__":
    main()
