"""MCP server exposing the SEC property graph as an agent-callable tool.
stdio by default; set MCP_TRANSPORT=streamable-http for a network service."""
import os

from llama_index.core import StorageContext, load_index_from_storage
from mcp.server.fastmcp import FastMCP

from config import configure

configure()
_sc = StorageContext.from_defaults(persist_dir="storage")
_index = load_index_from_storage(_sc)
_engine = _index.as_query_engine(similarity_top_k=15, include_text=True)

mcp = FastMCP(
    "sec-graphrag",
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8001")),
)


@mcp.tool()
def query_filings(question: str) -> str:
    """Answer a question about the indexed SEC 10-K filings (Hershey and
    Mondelez) using multi-hop retrieval over a knowledge graph of entities
    and relationships. Best for questions spanning companies, commodity
    risks, and business segments."""
    return str(_engine.query(question))


if __name__ == "__main__":
    mcp.run(transport=os.environ.get("MCP_TRANSPORT", "stdio"))
