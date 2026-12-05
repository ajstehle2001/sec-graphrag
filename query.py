"""Query the persisted SEC property graph with a multi-hop question.
Usage: python query.py [your question...]"""
import sys

from llama_index.core import StorageContext, load_index_from_storage

from config import configure

DEFAULT_Q = (
    "What commodity or raw-material cost risks do Hershey and Mondelez "
    "each disclose, and how do those risks connect to their business "
    "segments or products?")


def main():
    configure()
    sc = StorageContext.from_defaults(persist_dir="storage")
    index = load_index_from_storage(sc)
    question = " ".join(sys.argv[1:]).strip() or DEFAULT_Q
    engine = index.as_query_engine(similarity_top_k=15, include_text=True)
    print("Q:", question)
    print()
    print("A:", engine.query(question))


if __name__ == "__main__":
    main()
