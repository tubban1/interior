"""Interior V2 whole-home M0.5 spike (internal, not wired into any MCP tool).

Nothing in V1 (anonymous_mcp, agent_service, store, engine, viewer) imports
this package. It only *calls* V1 ``engine.make_space``/``compile_scene`` and
``layout_planner.plan`` read-only.
"""
