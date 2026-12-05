# sec-graphrag

Multi-hop question answering over SEC 10-K filings using a knowledge graph.
Fetch filings, extract an entity/relationship graph with an LLM, and answer
questions that span multiple companies and relationships — where flat vector
search returns only disconnected snippets.

Built with LlamaIndex `PropertyGraphIndex`, Anthropic (Haiku) for extraction,
and a local ONNX embedding model (no embedding API key, no torch).

## Pipeline

```mermaid
flowchart LR
  E[SEC EDGAR] --> F[fetch_filings.py] --> D[(data/*.txt)]
  D --> B[build_graph.py: LLM extraction] --> S[(storage/ graph)]
  Q[query.py] --> S --> A[multi-hop answer]
```

| File | Role |
|---|---|
| `fetch_filings.py` | Pull a small, capped 10-K corpus from EDGAR into `data/` |
| `embeddings.py` | Local fastembed model wrapped as a LlamaIndex embedding |
| `config.py` | Wire LlamaIndex to Anthropic (LLM) + local embeddings |
| `build_graph.py` | Extract the property graph, persist to `storage/` |
| `query.py` | Load the graph and answer a multi-hop question |

## Design decisions

- **Zero-cost, local embeddings.** fastembed (ONNX) wrapped as a LlamaIndex
  `BaseEmbedding` — no embedding API key, no torch, runs on CPU.
- **Cheap extraction.** Graph extraction uses a fast, low-cost model
  (`claude-haiku-5-5` by default), configurable via `.env`.
- **Config over hardcoding.** Keys, model, and SEC User-Agent come from the
  environment; nothing secret or machine-specific lives in the code.
- **Regenerable, gitignored data.** `data/` and `storage/` are rebuilt by the
  pipeline, so the repo stays lean and leaks nothing.
- **Bounded corpus.** Filings are capped so the build stays fast and cheap —
  raise the cap to trade cost for coverage.

## Quick start

```bash
git clone https://github.com/ajstehle2001/sec-graphrag.git
cd sec-graphrag
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env     # set ANTHROPIC_API_KEY and SEC_USER_AGENT
python fetch_filings.py  # EDGAR -> data/
python build_graph.py    # extract graph -> storage/
python query.py          # multi-hop answer
```

Ask your own: `python query.py "How is cocoa exposure described?"`

## Example

> **Q:** What commodity cost risks do Hershey and Mondelez each disclose, and
> how do they connect to their business segments or products?
>
> **A:** Hershey ties raw-material and energy cost volatility to cost of goods
> sold across its North America Confectionery, Salty Snacks, and International
> segments, with cocoa flagged under the EU Deforestation Regulation. Mondelez
> emphasizes agricultural-policy effects on food-commodity prices plus
> packaging and carbon-tax pressures. *(The answer spans both filings.)*

## License

MIT

## Part of a 3-repo system

Three repos that compose into one research agent:

- **[cftc-cot-mcp](https://github.com/ajstehle2001/cftc-cot-mcp)** — CFTC COT positioning as MCP tools.
- **[sec-graphrag](https://github.com/ajstehle2001/sec-graphrag)** (this repo) — GraphRAG over SEC filings, exposed as an MCP server.
- **[langgraph-research-agent](https://github.com/ajstehle2001/langgraph-research-agent)** — a LangGraph agent orchestrating both over MCP.
