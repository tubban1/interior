"""FastMCP public tools; error replies are structured JSON objects, never uncaught tool exceptions."""
from functools import wraps
from .core import Interior, failure


def build_server(FastMCP):
    service = Interior()
    server = FastMCP("Interior", instructions=(
        "Build real-sized, deterministic interior scenes from semantic relations. "
        "All lengths are centimetres. Never provide XYZ positions or Euler rotations. "
        "Call get_catalog then create_space and create_scene; use preview/export only when needed."
    ))

    def safe(fn):
        @wraps(fn)
        def call(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except Exception as exc:
                return failure(exc)
        return call

    @server.tool()
    @safe
    def get_catalog() -> dict:
        """List every supported family/form with param types, ranges, defaults, mount, support surfaces and measured bbox (cm)."""
        return service.get_catalog()

    @server.tool()
    @safe
    def get_item_schema(family: str, form: str) -> dict:
        """Get exact parameter descriptors for one catalog form before constructing an item; dimensions are in centimetres."""
        return service.get_item_schema(family, form)

    @server.tool()
    @safe
    def preview_item(family: str, form: str, params: dict | None = None) -> dict:
        """Build one standalone item via Blender CLI; returns preview.png, independent GLB, measured bbox in cm and time."""
        return service.preview_item(family, form, params)

    @server.tool()
    @safe
    def create_space(params: dict) -> dict:
        """Create persistent room geometry from Space schema: shell, ceiling, openings, features, surfaces, context, room_function. Returns stable walls, zones, area, validation; no XYZ inputs."""
        return service.create_space(params)

    @server.tool()
    @safe
    def edit_space(space_id: str, changes: dict) -> dict:
        """Update a saved Space by partial semantic parameter changes; validates walls/openings and returns new derived room."""
        return service.edit_space(space_id, changes)

    @server.tool()
    @safe
    def create_scene(scene_id: str, space: str | dict, items: list[dict], intent: dict | None = None) -> dict:
        """Create scene from a space_id (or full Space params), item list with id/family/form/params/place and intent. Use wall/zone/relative_to/on/attach_to anchors, not coordinates; no automatic render. Returns solved coordinates, validation and version."""
        return service.create_scene(space, items, intent, scene_id)

    @server.tool()
    @safe
    def add_item(scene_id: str, item: dict) -> dict:
        """Add exactly one item with a unique id and relationship anchor; reject collisions and other-item drift; return version, changed item, positions, moved_item_ids and validation."""
        return service.add_item(scene_id, item)

    @server.tool()
    @safe
    def edit_item(scene_id: str, item_id: str, changes: dict) -> dict:
        """Change only one item's form, params, rotation semantics or relational place; never change other items implicitly. Return version and coordinate/validation changes."""
        return service.edit_item(scene_id, item_id, changes)

    @server.tool()
    @safe
    def remove_item(scene_id: str, item_id: str) -> dict:
        """Remove one item, rejecting removal when other items depend on it; preserve remaining placements and report version."""
        return service.remove_item(scene_id, item_id)

    @server.tool()
    @safe
    def validate(scene_id: str) -> dict:
        """Validate saved room and scene without Blender: structured errors/warnings with code, message, suggestion, item_ids, reference and level."""
        return service.validate(scene_id)

    @server.tool()
    @safe
    def preview(scene_id: str, views: list[str] | None = None, quality: str = "preview") -> dict:
        """Render scene plan/interior from scene_cli.py as a separate Blender -b -t 1 process; preview only, no implicit side effects outside output/mcp. Block if CLI cannot isolate its cache."""
        return service.preview(scene_id, views, quality)

    @server.tool()
    @safe
    def export(scene_id: str) -> dict:
        """Export independently named GLB objects, dimensions.json and scene manifest via scene_cli.py. Block if CLI writes to another task's output."""
        return service.export(scene_id)

    @server.tool()
    @safe
    def get_scene(scene_id: str) -> dict:
        """Inspect saved scene source, latest stable item positions and validation, including version after server restart."""
        return service.get_scene(scene_id)

    @server.tool()
    @safe
    def list_scenes() -> dict:
        """List persistent scene IDs in output/mcp/scenes; does not render or mutate scene state."""
        return service.list_scenes()

    @server.tool()
    @safe
    def undo(scene_id: str) -> dict:
        """Restore preceding saved version as a new version, retaining disk history and validating result."""
        return service.undo(scene_id)

    return server
