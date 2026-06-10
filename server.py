from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json

from mcp.server.fastmcp import FastMCP


# MCP server name. This name will be visible in Claude Desktop.
mcp = FastMCP("notes-mcp-server")

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NOTES_FILE = DATA_DIR / "notes.json"


def ensure_storage() -> None:
    """
    Create the data folder and notes file if they do not exist.
    This keeps the server self-contained and easy to run.
    """
    DATA_DIR.mkdir(exist_ok=True)

    if not NOTES_FILE.exists():
        NOTES_FILE.write_text("[]", encoding="utf-8")


def read_notes() -> list[dict[str, Any]]:
    """
    Read notes from local JSON storage.
    If the file is empty or broken, return an empty list.
    """
    ensure_storage()

    try:
        content = NOTES_FILE.read_text(encoding="utf-8").strip()
        if not content:
            return []

        notes = json.loads(content)

        if not isinstance(notes, list):
            return []

        return notes

    except json.JSONDecodeError:
        return []


def write_notes(notes: list[dict[str, Any]]) -> None:
    """
    Save notes to local JSON storage.
    """
    ensure_storage()
    NOTES_FILE.write_text(
        json.dumps(notes, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_next_note_id(notes: list[dict[str, Any]]) -> int:
    """
    Generate a simple numeric ID for the next note.
    """
    if not notes:
        return 1

    existing_ids = [
        note.get("id", 0)
        for note in notes
        if isinstance(note.get("id", 0), int)
    ]

    return max(existing_ids, default=0) + 1


@mcp.tool()
def add_note(text: str, tag: str = "general") -> dict[str, Any]:
    """
    Add a new note to local storage.

    Args:
        text: Required note text.
        tag: Optional note tag. Default is "general".
    """
    clean_text = text.strip()
    clean_tag = tag.strip().lower() if tag.strip() else "general"

    if not clean_text:
        return {
            "status": "error",
            "message": "Note text cannot be empty.",
        }

    notes = read_notes()

    note = {
        "id": get_next_note_id(notes),
        "text": clean_text,
        "tag": clean_tag,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    notes.append(note)
    write_notes(notes)

    return {
        "status": "success",
        "message": "Note added successfully.",
        "note": note,
    }


@mcp.tool()
def search_notes(query: str, tag: str | None = None, limit: int = 5) -> dict[str, Any]:
    """
    Search notes by text and optionally by tag.

    Args:
        query: Required search text.
        tag: Optional tag filter.
        limit: Optional maximum number of results. Default is 5.
    """
    clean_query = query.strip().lower()
    clean_tag = tag.strip().lower() if tag else None
    safe_limit = max(1, min(limit, 50))

    if not clean_query:
        return {
            "status": "error",
            "message": "Search query cannot be empty.",
            "results": [],
        }

    notes = read_notes()
    results = []

    for note in notes:
        note_text = str(note.get("text", "")).lower()
        note_tag = str(note.get("tag", "")).lower()

        text_matches = clean_query in note_text
        tag_matches = clean_tag is None or clean_tag == note_tag

        if text_matches and tag_matches:
            results.append(note)

    return {
        "status": "success",
        "query": query,
        "tag": tag,
        "count": len(results[:safe_limit]),
        "results": results[:safe_limit],
    }


@mcp.tool()
def list_notes(limit: int = 10, tag: str | None = None) -> dict[str, Any]:
    """
    List latest notes.

    Args:
        limit: Optional maximum number of notes. Default is 10.
        tag: Optional tag filter.
    """
    clean_tag = tag.strip().lower() if tag else None
    safe_limit = max(1, min(limit, 50))

    notes = read_notes()

    if clean_tag:
        notes = [
            note
            for note in notes
            if str(note.get("tag", "")).lower() == clean_tag
        ]

    latest_notes = sorted(
        notes,
        key=lambda note: str(note.get("created_at", "")),
        reverse=True,
    )

    return {
        "status": "success",
        "count": len(latest_notes[:safe_limit]),
        "notes": latest_notes[:safe_limit],
    }


@mcp.resource("notes://summary")
def notes_summary() -> str:
    """
    Provide a summary of all stored notes as a resource.
    This resource is read-only and does not change the notes file.
    """
    notes = read_notes()

    tags: dict[str, int] = {}

    for note in notes:
        tag = str(note.get("tag", "general"))
        tags[tag] = tags.get(tag, 0) + 1

    latest_notes = sorted(
        notes,
        key=lambda note: str(note.get("created_at", "")),
        reverse=True,
    )[:5]

    summary = {
        "total_notes": len(notes),
        "tags": tags,
        "latest_notes": latest_notes,
    }

    return json.dumps(summary, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Homework requires stdio transport for Claude Desktop integration.
    mcp.run(transport="stdio")
