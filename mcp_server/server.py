"""
DAY 3: MCP Server
------------------
MCP = Model Context Protocol (created by Anthropic)
It's a standard way for AI agents to use "tools" like databases, APIs, etc.

This server exposes 3 tools that agents can call:
1. archive_entry()    — Save a decoded document to the database
2. search_archive()   — Search for documents by name/tag
3. get_entry()        — Retrieve a specific entry by ID

The database is local SQLite — no cloud required, fully private.

HOW TO RUN:
    python mcp_server/server.py

The agents connect to this server to read/write the archive.
"""

import sqlite3
import json
import os
from datetime import datetime
from mcp.server.fastmcp import FastMCP

# ──────────────────────────────────────
# DATABASE SETUP
# SQLite stores everything in one file.
# It's created automatically if it doesn't exist.
# ──────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "archive.db")

def init_database():
    """Create the database and tables if they don't exist yet."""
    # Make sure the database folder exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create the main archive table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS archive (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            transcription TEXT,
            annotated_transcription TEXT,
            language TEXT,
            estimated_era TEXT,
            document_type TEXT,
            historical_period TEXT,
            probable_context TEXT,
            overall_confidence REAL,
            archive_tags TEXT,       -- Stored as JSON string
            archival_notes TEXT,
            date_added TEXT,
            raw_result TEXT          -- Full JSON of the analysis
        )
    """)

    conn.commit()
    conn.close()
    print(f"✅ Database initialized at: {DB_PATH}")

# Initialize DB when server starts
init_database()

# ──────────────────────────────────────
# CREATE THE MCP SERVER
# FastMCP makes it easy to define tools
# ──────────────────────────────────────
mcp = FastMCP("LegacyScribe Archive Server")


@mcp.tool()
def archive_entry(
    title: str,
    transcription: str,
    estimated_era: str,
    historical_context: str,
    document_type: str = "Unknown",
    confidence: float = 0.0,
    tags: list = None,
    full_result_json: str = ""
) -> dict:
    """
    Save a decoded historical document to the archive.
    
    Args:
        title: Name for this document (e.g. "Letter from John Adams 1801")
        transcription: The transcribed text
        estimated_era: When the document is from (e.g. "Early 19th Century")
        historical_context: The probable context narrative
        document_type: Type of document (Letter, Record, etc.)
        confidence: How confident we are in the transcription (0.0 to 1.0)
        tags: List of tags for searching (e.g. ["Revolutionary War", "Philadelphia"])
        full_result_json: The complete JSON output from the pipeline
    
    Returns:
        dict with the new entry's ID and success message
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    date_added = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tags_json = json.dumps(tags or [])

    cursor.execute("""
        INSERT INTO archive (
            title, transcription, language, estimated_era,
            document_type, historical_period, probable_context,
            overall_confidence, archive_tags, date_added, raw_result
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        transcription,
        "English",       # Default — could be extracted from vision result
        estimated_era,
        document_type,
        estimated_era,   # Use era as historical period
        historical_context,
        confidence,
        tags_json,
        date_added,
        full_result_json
    ))

    new_id = cursor.lastrowid
    conn.commit()
    conn.close()

    print(f"📁 Archived document: '{title}' (ID: {new_id})")
    return {
        "success": True,
        "entry_id": new_id,
        "message": f"Document '{title}' saved to archive with ID {new_id}",
        "date_added": date_added
    }


@mcp.tool()
def search_historical_database(
    query: str,
    search_in: str = "all"
) -> dict:
    """
    Search the archive for historical documents.
    
    Args:
        query: Search term (name of person, place, era, etc.)
        search_in: Where to search — "title", "transcription", "tags", or "all"
    
    Returns:
        dict with list of matching documents
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    cursor = conn.cursor()

    # Build the search query based on where to look
    if search_in == "title":
        sql = "SELECT id, title, estimated_era, document_type, overall_confidence, date_added FROM archive WHERE title LIKE ?"
        params = (f"%{query}%",)
    elif search_in == "transcription":
        sql = "SELECT id, title, estimated_era, document_type, overall_confidence, date_added FROM archive WHERE transcription LIKE ?"
        params = (f"%{query}%",)
    elif search_in == "tags":
        sql = "SELECT id, title, estimated_era, document_type, overall_confidence, date_added FROM archive WHERE archive_tags LIKE ?"
        params = (f"%{query}%",)
    else:
        # Search everywhere
        sql = """SELECT id, title, estimated_era, document_type, overall_confidence, date_added 
                 FROM archive 
                 WHERE title LIKE ? OR transcription LIKE ? OR archive_tags LIKE ? OR probable_context LIKE ?"""
        params = (f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%")

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()

    results = [dict(row) for row in rows]
    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }


@mcp.tool()
def get_entry(entry_id: int) -> dict:
    """
    Retrieve a specific archived document by its ID.
    
    Args:
        entry_id: The numeric ID of the document
    
    Returns:
        Full document record
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM archive WHERE id = ?", (entry_id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return {"error": f"No document found with ID {entry_id}"}

    result = dict(row)
    # Parse tags back from JSON string
    if result.get("archive_tags"):
        result["archive_tags"] = json.loads(result["archive_tags"])

    return result


@mcp.tool()
def list_all_entries() -> dict:
    """
    List all documents in the archive (for browsing).
    
    Returns:
        List of all archived documents (summary view)
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, estimated_era, document_type, overall_confidence, date_added
        FROM archive
        ORDER BY date_added DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    return {
        "total_documents": len(rows),
        "documents": [dict(row) for row in rows]
    }


# ──────────────────────────────────────
# RUN THE SERVER
# python mcp_server/server.py
# ──────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Starting LegacyScribe MCP Server...")
    print(f"📁 Database: {DB_PATH}")
    print("📡 Server ready. Agents can now use archive tools.")
    mcp.run()
