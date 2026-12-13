# heritage-agents
Local-first AI agents for heritage archives: agentic loop, MCP tools, human-in-the-loop, tracing and evaluation, running on your own GPU or rented compute

## Demo database

Run `python examples/data/build_demo_db.py` from the repository root to create
`examples/data/demo.db` with fictional deeds and an FTS5 search index. Each run
replaces the `deeds` and `deeds_fts` tables using `examples/data/deeds.json`.
The index is built after inserting the demo deeds; rebuild it after making
changes to `deeds`.
