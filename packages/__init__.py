"""Atlas packages: reusable core logic decoupled from the HTTP layer.

Packages must never import from apps/*. This keeps agent_core, llm,
memory, and tools usable from other entrypoints (CLI, workers) later.
"""
