# My first GraphRAG answer was useless — and the graph wasn't the problem

I built a GraphRAG pipeline over SEC 10-K filings: fetch the filings, use an LLM to extract an entity/relationship graph, embed the nodes locally, and answer multi-hop questions with LlamaIndex's `PropertyGraphIndex`. The architecture worked on the first try. The answers didn't.

My first real query — "what commodity cost risks do Hershey and Mondelez disclose, and how do they connect to their segments?" — came back with: *"The available information does not cover Mondelez."* One company missing entirely, the other reduced to hedging boilerplate.

The graph was built. The retrieval ran. The synthesis was coherent. And the answer was worthless. Here's why — and why neither fix touched the graph.

## Failure 1: I truncated away the actual content

To keep the build fast and cheap, I capped each filing at the first 40,000 characters. That felt reasonable. It was not.

The first 40k characters of a 10-K are the cover page, table of contents, forward-looking-statement boilerplate, and the opening of Item 1. The part I cared about — Item 1A Risk Factors, where commodity and cocoa exposure is spelled out — lives much deeper. I had fed the extractor the throat-clearing and thrown away the substance.

Raising the cap to 120,000 characters took the graph from 70 nodes to 152, and the extracted entities went from "derivative contract terms" to "cocoa," "EU Deforestation Regulation," "agricultural policy," and actual business segments.

**Lesson:** GraphRAG is only as good as what reaches the extractor. Truncation throws no error — it silently guts the graph, and you find out only when an answer is thin.

## Failure 2: graph retrieval still has a top_k

Even with the richer graph, the re-query leaned toward one company. Graph retrieval isn't magic; it still selects a bounded set of nodes, and the default was too narrow to reach across two separate subgraphs in one answer.

Bumping `similarity_top_k` was the whole fix:

```python
index.as_query_engine(similarity_top_k=15, include_text=True)
```

After that, the same question wove both companies together: Hershey's cocoa exposure tied to its Confectionery / Salty Snacks / International segments and the EU Deforestation Regulation; Mondelez's agricultural-policy and packaging/carbon-tax pressures.

**Lesson:** a multi-hop question needs enough retrieval breadth to span the hops. If the answer covers one entity when you asked about several, widen retrieval before blaming the model.

## The real takeaway

Debugging GraphRAG is mostly an upstream-and-retrieval problem, not a graph-internals problem. Before touching extraction prompts or graph stores:

- **Count your nodes.** A thin graph means thin input — check what you fed it.
- **Inspect what got extracted.** If the entities are boilerplate, your corpus is boilerplate.
- **Widen retrieval.** The graph can hold the connections and still not surface them.

The graph was never the problem. My corpus and my `top_k` were.

Code: github.com/ajstehle2001/sec-graphrag
