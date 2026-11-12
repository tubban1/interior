"""Typed output contracts for the Interior Agent-first MCP public surface.

Keys are optional because tools may return needs_input or error results.
Owner identity is verified in the OAuth transport, never in tool arguments;
no authentication credentials appear in tool results.
"""
from __future__ import annotations

from typing import Any, TypedDict


class CapabilityResult(TypedDict, total=False):
    ok: bool | None
    version: str | None
    mcp_endpoint: str | None
    tools: list[str] | None
    input_modes: list[str] | None
    supported_room_types: list[str] | None
    natural_language_edits: list[str] | None
    style_note: str | None
    photo_upload_available: bool | None
    catalog: dict[str, Any] | None
    notes: str | None
    error: dict[str, Any] | None


class DesignResult(TypedDict, total=False):
    ok: bool | None
    status: str | None
    completion: str | None
    saved: bool | None
    brief: dict[str, Any] | None
    unmet_requirements: list[str] | None
    design_id: str | None
    revision: int | None
    viewer_url: str | None
    summary: str | None
    item_count: int | None
    expires_at: str | None
    question: str | None
    reason: str | None
    required: list[str] | None
    approved_assets_count: int | None
    designs: list[dict[str, Any]] | None
    assumptions: list[str] | None
    affected_item_ids: list[str] | None
    error: dict[str, Any] | None


class SceneResult(TypedDict, total=False):
    ok: bool | None
    status: str | None
    completion: str | None
    saved: bool | None
    brief: dict[str, Any] | None
    unmet_requirements: list[str] | None
    design_id: str | None
    revision: int | None
    viewer_url: str | None
    room: dict[str, Any] | None
    objects: list[dict[str, Any]] | None
    assumptions: list[str] | None
    affected_item_ids: list[str] | None
    error: dict[str, Any] | None


class DeleteResult(TypedDict, total=False):
    ok: bool | None
    deleted: bool | None
    error: dict[str, Any] | None
