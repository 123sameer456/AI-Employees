"""
MCP Server — Google Workspace (Sheets + Docs + Drive)
Run with: python server.py

Requirements:
    pip install fastmcp gspread google-api-python-client google-auth google-auth-oauthlib

Auth:
    Run auth.py first to generate token, then run this server.
"""

import os
from fastmcp import FastMCP
import gspread
import gspread.utils as gu
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

mcp = FastMCP(
    name="google-workspace",
    instructions="Control Google Sheets, Google Docs, and Google Drive."
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive",
]
CREDENTIALS_FILE = r"credentials\gsheet_cred.json"
TOKEN_FILE       = r"tokens\gsheet_token.json"


# ══════════════════════════════════════════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════════════════════════════════════════

def get_creds() -> Credentials:
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return creds

def get_sheets_client() -> gspread.Client:
    return gspread.authorize(get_creds())

def get_docs_service():
    return build("docs", "v1", credentials=get_creds())

def get_drive_service():
    return build("drive", "v3", credentials=get_creds())


# ══════════════════════════════════════════════════════════════════════════════
# GOOGLE SHEETS
# ══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def sheets_create_spreadsheet(title: str) -> dict:
    """Create a new Google Spreadsheet."""
    sh = get_sheets_client().create(title)
    return {"spreadsheet_id": sh.id, "title": sh.title, "url": sh.url}

@mcp.tool()
def sheets_delete_spreadsheet(spreadsheet_id: str) -> dict:
    """Permanently delete a spreadsheet."""
    get_sheets_client().del_spreadsheet(spreadsheet_id)
    return {"deleted": True, "spreadsheet_id": spreadsheet_id}

@mcp.tool()
def sheets_list_spreadsheets() -> list:
    """List all spreadsheets accessible to the user."""
    files = get_sheets_client().list_spreadsheet_files()
    return [{"id": f["id"], "name": f["name"]} for f in files]

@mcp.tool()
def sheets_create_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
    """Add a new sheet (tab) to a spreadsheet."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    ws = sh.add_worksheet(title=sheet_name, rows=100, cols=26)
    return {"sheet_name": ws.title, "sheet_id": ws.id}

@mcp.tool()
def sheets_delete_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
    """Delete a sheet (tab) from a spreadsheet."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.del_worksheet(sh.worksheet(sheet_name))
    return {"deleted": True, "sheet_name": sheet_name}

@mcp.tool()
def sheets_list_sheets(spreadsheet_id: str) -> list:
    """List all sheet (tab) names in a spreadsheet."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    return [{"title": ws.title, "id": ws.id} for ws in sh.worksheets()]

@mcp.tool()
def sheets_rename_sheet(spreadsheet_id: str, old_name: str, new_name: str) -> dict:
    """Rename a sheet (tab)."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(old_name).update_title(new_name)
    return {"renamed": True, "old_name": old_name, "new_name": new_name}

@mcp.tool()
def sheets_read_all(spreadsheet_id: str, sheet_name: str) -> list:
    """Read all values from a sheet as a list of rows."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    return sh.worksheet(sheet_name).get_all_values()

@mcp.tool()
def sheets_read_range(spreadsheet_id: str, sheet_name: str, cell_range: str) -> list:
    """Read values from a specific range e.g. 'A1:C5'."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    return sh.worksheet(sheet_name).get(cell_range)

@mcp.tool()
def sheets_read_row(spreadsheet_id: str, sheet_name: str, row_number: int) -> list:
    """Read all values in a specific row (1-indexed)."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    return sh.worksheet(sheet_name).row_values(row_number)

@mcp.tool()
def sheets_read_column(spreadsheet_id: str, sheet_name: str, col_number: int) -> list:
    """Read all values in a specific column (1-indexed)."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    return sh.worksheet(sheet_name).col_values(col_number)

@mcp.tool()
def sheets_write_cell(spreadsheet_id: str, sheet_name: str, cell: str, value: str) -> dict:
    """Write a value to a single cell e.g. cell='B2'."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).update_acell(cell, value)
    return {"cell": cell, "value": value, "updated": True}

@mcp.tool()
def sheets_write_range(spreadsheet_id: str, sheet_name: str, cell_range: str, values: list) -> dict:
    """Write a 2D list of values to a range e.g. [['a','b'],['c','d']]."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).update(cell_range, values)
    return {"range": cell_range, "rows_written": len(values), "updated": True}

@mcp.tool()
def sheets_append_row(spreadsheet_id: str, sheet_name: str, values: list) -> dict:
    """Append a new row of values at the end of the sheet."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).append_row(values)
    return {"appended": True, "values": values}

@mcp.tool()
def sheets_insert_row(spreadsheet_id: str, sheet_name: str, values: list, row_index: int) -> dict:
    """Insert a row at a specific position (1-indexed). Existing rows shift down."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).insert_row(values, index=row_index)
    return {"inserted": True, "at_row": row_index, "values": values}

@mcp.tool()
def sheets_update_row(spreadsheet_id: str, sheet_name: str, row_number: int, values: list) -> dict:
    """Overwrite an entire row with new values starting from column A."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).update(f"A{row_number}", [values])
    return {"updated": True, "row": row_number, "values": values}

@mcp.tool()
def sheets_update_column(spreadsheet_id: str, sheet_name: str, col_number: int, values: list) -> dict:
    """Overwrite an entire column with new values starting from row 1 (col_number is 1-indexed)."""
    ws = get_sheets_client().open_by_key(spreadsheet_id).worksheet(sheet_name)
    col_letter = gu.rowcol_to_a1(1, col_number)[:-1]
    cell_list = ws.range(f"{col_letter}1:{col_letter}{len(values)}")
    for cell, val in zip(cell_list, values):
        cell.value = val
    ws.update_cells(cell_list)
    return {"updated": True, "column": col_number, "values": values}

@mcp.tool()
def sheets_delete_row(spreadsheet_id: str, sheet_name: str, row_number: int) -> dict:
    """Delete a row by number (1-indexed). Rows below shift up."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).delete_rows(row_number)
    return {"deleted": True, "row": row_number}

@mcp.tool()
def sheets_delete_column(spreadsheet_id: str, sheet_name: str, col_number: int) -> dict:
    """Delete a column by number (1-indexed). Columns to the right shift left."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).delete_columns(col_number)
    return {"deleted": True, "column": col_number}

@mcp.tool()
def sheets_clear_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
    """Clear all values from a sheet without deleting the sheet itself."""
    sh = get_sheets_client().open_by_key(spreadsheet_id)
    sh.worksheet(sheet_name).clear()
    return {"cleared": True, "sheet_name": sheet_name}


# ══════════════════════════════════════════════════════════════════════════════
# GOOGLE DOCS
# ══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def docs_create(title: str) -> dict:
    """Create a new Google Doc with the given title."""
    doc = get_docs_service().documents().create(body={"title": title}).execute()
    doc_id = doc["documentId"]
    return {
        "document_id": doc_id,
        "title": doc["title"],
        "url": f"https://docs.google.com/document/d/{doc_id}/edit",
    }

@mcp.tool()
def docs_delete(document_id: str) -> dict:
    """Permanently delete a Google Doc."""
    get_drive_service().files().delete(fileId=document_id).execute()
    return {"deleted": True, "document_id": document_id}

@mcp.tool()
def docs_list(max_results: int = 20) -> list:
    """List Google Docs accessible to the user."""
    results = get_drive_service().files().list(
        q="mimeType='application/vnd.google-apps.document' and trashed=false",
        pageSize=max_results,
        fields="files(id, name, modifiedTime)",
    ).execute()
    return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

@mcp.tool()
def docs_search(query: str, max_results: int = 10) -> list:
    """Search Google Docs by name keyword."""
    safe = query.replace("'", "\\'")
    results = get_drive_service().files().list(
        q=f"mimeType='application/vnd.google-apps.document' and name contains '{safe}' and trashed=false",
        pageSize=max_results,
        fields="files(id, name, modifiedTime)",
    ).execute()
    return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

@mcp.tool()
def docs_read(document_id: str) -> dict:
    """Read the full text content of a Google Doc."""
    doc = get_docs_service().documents().get(documentId=document_id).execute()
    parts = []
    for el in doc.get("body", {}).get("content", []):
        para = el.get("paragraph")
        if para:
            for pe in para.get("elements", []):
                tr = pe.get("textRun")
                if tr:
                    parts.append(tr.get("content", ""))
    return {"document_id": document_id, "title": doc.get("title", ""), "content": "".join(parts)}

@mcp.tool()
def docs_get_info(document_id: str) -> dict:
    """Get metadata: title, revision ID, character count, and URL."""
    doc = get_docs_service().documents().get(documentId=document_id).execute()
    chars = sum(
        len(pe.get("textRun", {}).get("content", ""))
        for el in doc.get("body", {}).get("content", [])
        for pe in el.get("paragraph", {}).get("elements", [])
    )
    return {
        "document_id": document_id,
        "title": doc.get("title", ""),
        "revision_id": doc.get("revisionId", ""),
        "character_count": chars,
        "url": f"https://docs.google.com/document/d/{document_id}/edit",
    }

@mcp.tool()
def docs_rename(document_id: str, new_title: str) -> dict:
    """Rename a Google Doc."""
    get_drive_service().files().update(fileId=document_id, body={"name": new_title}).execute()
    return {"document_id": document_id, "new_title": new_title, "renamed": True}

@mcp.tool()
def docs_append_text(document_id: str, text: str) -> dict:
    """Append text to the end of a Google Doc."""
    docs = get_docs_service()
    doc = docs.documents().get(documentId=document_id).execute()
    content = doc.get("body", {}).get("content", [])
    end_index = content[-1].get("endIndex", 1) - 1 if content else 1
    docs.documents().batchUpdate(
        documentId=document_id,
        body={"requests": [{"insertText": {"location": {"index": end_index}, "text": text}}]},
    ).execute()
    return {"appended": True, "document_id": document_id, "text": text}

@mcp.tool()
def docs_insert_text_at(document_id: str, text: str, index: int) -> dict:
    """Insert text at a specific character index. Use index=1 for the beginning."""
    get_docs_service().documents().batchUpdate(
        documentId=document_id,
        body={"requests": [{"insertText": {"location": {"index": index}, "text": text}}]},
    ).execute()
    return {"inserted": True, "document_id": document_id, "at_index": index, "text": text}

@mcp.tool()
def docs_replace_text(document_id: str, find: str, replace_with: str) -> dict:
    """Find and replace all occurrences of a string in a doc."""
    result = get_docs_service().documents().batchUpdate(
        documentId=document_id,
        body={"requests": [{"replaceAllText": {"containsText": {"text": find, "matchCase": True}, "replaceText": replace_with}}]},
    ).execute()
    occurrences = result.get("replies", [{}])[0].get("replaceAllText", {}).get("occurrencesChanged", 0)
    return {"find": find, "replace_with": replace_with, "occurrences_replaced": occurrences}

@mcp.tool()
def docs_insert_heading(document_id: str, text: str, level: int = 1) -> dict:
    """Append a heading (level 1, 2, or 3) to the document."""
    docs = get_docs_service()
    doc = docs.documents().get(documentId=document_id).execute()
    content = doc.get("body", {}).get("content", [])
    end_index = content[-1].get("endIndex", 1) - 1 if content else 1
    style = {1: "HEADING_1", 2: "HEADING_2", 3: "HEADING_3"}.get(level, "HEADING_1")
    docs.documents().batchUpdate(
        documentId=document_id,
        body={"requests": [
            {"insertText": {"location": {"index": end_index}, "text": f"{text}\n"}},
            {"updateParagraphStyle": {
                "range": {"startIndex": end_index, "endIndex": end_index + len(text) + 1},
                "paragraphStyle": {"namedStyleType": style},
                "fields": "namedStyleType",
            }},
        ]},
    ).execute()
    return {"inserted_heading": text, "level": level, "document_id": document_id}

@mcp.tool()
def docs_clear(document_id: str) -> dict:
    """Delete all content inside a doc, leaving it blank."""
    docs = get_docs_service()
    doc = docs.documents().get(documentId=document_id).execute()
    content = doc.get("body", {}).get("content", [])
    end_index = content[-1].get("endIndex", 2) - 1 if content else 2
    if end_index <= 1:
        return {"cleared": True, "document_id": document_id, "note": "already empty"}
    docs.documents().batchUpdate(
        documentId=document_id,
        body={"requests": [{"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end_index}}}]},
    ).execute()
    return {"cleared": True, "document_id": document_id}

@mcp.tool()
def docs_export(document_id: str, format: str = "txt") -> dict:
    """Export a doc as 'txt' or 'pdf', saved locally. Returns the saved filename."""
    mime_map = {"txt": "text/plain", "pdf": "application/pdf"}
    mime = mime_map.get(format.lower(), "text/plain")
    content = get_drive_service().files().export(fileId=document_id, mimeType=mime).execute()
    filename = f"exported_{document_id[:8]}.{format.lower()}"
    with open(filename, "wb") as f:
        f.write(content)
    return {"exported": True, "file": filename, "format": format}


# ══════════════════════════════════════════════════════════════════════════════
# GOOGLE DRIVE
# ══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def drive_list_files(max_results: int = 20, file_type: str = "all") -> list:
    """
    List files in Google Drive.
    file_type: 'all', 'folder', 'sheet', 'doc', 'pdf', 'image'
    """
    type_map = {
        "folder": "mimeType='application/vnd.google-apps.folder'",
        "sheet":  "mimeType='application/vnd.google-apps.spreadsheet'",
        "doc":    "mimeType='application/vnd.google-apps.document'",
        "pdf":    "mimeType='application/pdf'",
        "image":  "mimeType contains 'image/'",
    }
    query = type_map.get(file_type, "") + (" and " if file_type != "all" else "") + "trashed=false"
    if file_type == "all":
        query = "trashed=false"
    results = get_drive_service().files().list(
        q=query,
        pageSize=max_results,
        fields="files(id, name, mimeType, modifiedTime, size)",
    ).execute()
    return [
        {"id": f["id"], "name": f["name"], "type": f.get("mimeType", ""), "modified": f.get("modifiedTime", ""), "size": f.get("size", "N/A")}
        for f in results.get("files", [])
    ]

@mcp.tool()
def drive_search(query: str, max_results: int = 10) -> list:
    """Search all files in Drive by name keyword."""
    safe = query.replace("'", "\\'")
    results = get_drive_service().files().list(
        q=f"name contains '{safe}' and trashed=false",
        pageSize=max_results,
        fields="files(id, name, mimeType, modifiedTime)",
    ).execute()
    return [{"id": f["id"], "name": f["name"], "type": f.get("mimeType", ""), "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

@mcp.tool()
def drive_create_folder(folder_name: str, parent_folder_id: str = None) -> dict:
    """Create a new folder in Drive. Optionally nest it inside a parent folder."""
    metadata = {
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder",
    }
    if parent_folder_id:
        metadata["parents"] = [parent_folder_id]
    folder = get_drive_service().files().create(body=metadata, fields="id, name").execute()
    return {"folder_id": folder["id"], "name": folder["name"], "created": True}

@mcp.tool()
def drive_rename_file(file_id: str, new_name: str) -> dict:
    """Rename any file or folder in Drive."""
    get_drive_service().files().update(fileId=file_id, body={"name": new_name}).execute()
    return {"file_id": file_id, "new_name": new_name, "renamed": True}

@mcp.tool()
def drive_delete_file(file_id: str) -> dict:
    """Permanently delete any file or folder from Drive."""
    get_drive_service().files().delete(fileId=file_id).execute()
    return {"deleted": True, "file_id": file_id}

@mcp.tool()
def drive_move_file(file_id: str, new_folder_id: str) -> dict:
    """Move a file to a different folder in Drive."""
    drive = get_drive_service()
    file = drive.files().get(fileId=file_id, fields="parents").execute()
    old_parents = ",".join(file.get("parents", []))
    drive.files().update(
        fileId=file_id,
        addParents=new_folder_id,
        removeParents=old_parents,
        fields="id, parents",
    ).execute()
    return {"moved": True, "file_id": file_id, "new_folder_id": new_folder_id}

@mcp.tool()
def drive_copy_file(file_id: str, new_name: str = None) -> dict:
    """Create a copy of a file in Drive."""
    body = {}
    if new_name:
        body["name"] = new_name
    copy = get_drive_service().files().copy(fileId=file_id, body=body, fields="id, name").execute()
    return {"copy_id": copy["id"], "copy_name": copy["name"], "copied": True}

@mcp.tool()
def drive_get_file_info(file_id: str) -> dict:
    """Get detailed info about a file: name, type, size, owner, created/modified dates."""
    f = get_drive_service().files().get(
        fileId=file_id,
        fields="id, name, mimeType, size, createdTime, modifiedTime, owners, webViewLink",
    ).execute()
    owners = [o.get("emailAddress", "") for o in f.get("owners", [])]
    return {
        "id": f["id"],
        "name": f.get("name", ""),
        "type": f.get("mimeType", ""),
        "size": f.get("size", "N/A"),
        "created": f.get("createdTime", ""),
        "modified": f.get("modifiedTime", ""),
        "owners": owners,
        "url": f.get("webViewLink", ""),
    }

@mcp.tool()
def drive_share_file(file_id: str, email: str, role: str = "reader") -> dict:
    """
    Share a file with someone by email.
    role: 'reader', 'commenter', or 'writer'
    """
    permission = {"type": "user", "role": role, "emailAddress": email}
    get_drive_service().permissions().create(
        fileId=file_id, body=permission, sendNotificationEmail=True
    ).execute()
    return {"shared": True, "file_id": file_id, "email": email, "role": role}

@mcp.tool()
def drive_list_folders() -> list:
    """List all folders in Drive."""
    results = get_drive_service().files().list(
        q="mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id, name, modifiedTime)",
    ).execute()
    return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]



# ══════════════════════════════════════════════════════════════════════════════
# YOUTUBE
# ══════════════════════════════════════════════════════════════════════════════
# Extra requirement: pip install google-api-python-client
# Enable "YouTube Data API v3" in Google Cloud Console
# Re-run auth.py after adding the youtube scope below to SCOPES
# ══════════════════════════════════════════════════════════════════════════════

YOUTUBE_SCOPES = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
YOUTUBE_TOKEN_FILE = r"tokens\youtube_token.json"


def get_youtube_creds() -> Credentials:
    """Separate token for YouTube (different scopes from Workspace)."""
    creds = None
    if os.path.exists(YOUTUBE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(YOUTUBE_TOKEN_FILE, YOUTUBE_SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, YOUTUBE_SCOPES)
            creds = flow.run_local_server(port=0)
        os.makedirs(os.path.dirname(YOUTUBE_TOKEN_FILE), exist_ok=True)
        with open(YOUTUBE_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return creds


def get_youtube():
    return build("youtube", "v3", credentials=get_youtube_creds())


# ── SEARCH & READ ─────────────────────────────────────────────────────────────

@mcp.tool()
def youtube_search(query: str, max_results: int = 10, content_type: str = "video") -> list:
    """
    Search YouTube for videos, channels, or playlists.
    content_type: 'video', 'channel', 'playlist'
    """
    response = get_youtube().search().list(
        q=query,
        part="snippet",
        maxResults=max_results,
        type=content_type,
    ).execute()
    results = []
    for item in response.get("items", []):
        snippet = item["snippet"]
        id_obj  = item["id"]
        results.append({
            "type":        content_type,
            "id":          id_obj.get("videoId") or id_obj.get("channelId") or id_obj.get("playlistId"),
            "title":       snippet.get("title", ""),
            "description": snippet.get("description", ""),
            "channel":     snippet.get("channelTitle", ""),
            "published":   snippet.get("publishedAt", ""),
            "thumbnail":   snippet.get("thumbnails", {}).get("default", {}).get("url", ""),
        })
    return results


@mcp.tool()
def youtube_get_video(video_id: str) -> dict:
    """Get full details of a video: title, description, tags, stats, duration."""
    response = get_youtube().videos().list(
        part="snippet,statistics,contentDetails,status",
        id=video_id,
    ).execute()
    items = response.get("items", [])
    if not items:
        return {"error": f"Video {video_id} not found"}
    v = items[0]
    snippet    = v.get("snippet", {})
    stats      = v.get("statistics", {})
    details    = v.get("contentDetails", {})
    status     = v.get("status", {})
    return {
        "video_id":    video_id,
        "title":       snippet.get("title", ""),
        "description": snippet.get("description", ""),
        "tags":        snippet.get("tags", []),
        "channel":     snippet.get("channelTitle", ""),
        "published":   snippet.get("publishedAt", ""),
        "duration":    details.get("duration", ""),
        "views":       stats.get("viewCount", "0"),
        "likes":       stats.get("likeCount", "0"),
        "comments":    stats.get("commentCount", "0"),
        "privacy":     status.get("privacyStatus", ""),
        "url":         f"https://www.youtube.com/watch?v={video_id}",
    }


@mcp.tool()
def youtube_get_channel(channel_id: str) -> dict:
    """Get details of a YouTube channel: name, description, subscriber count, video count."""
    response = get_youtube().channels().list(
        part="snippet,statistics,contentDetails",
        id=channel_id,
    ).execute()
    items = response.get("items", [])
    if not items:
        return {"error": f"Channel {channel_id} not found"}
    c = items[0]
    snippet = c.get("snippet", {})
    stats   = c.get("statistics", {})
    return {
        "channel_id":   channel_id,
        "name":         snippet.get("title", ""),
        "description":  snippet.get("description", ""),
        "country":      snippet.get("country", ""),
        "subscribers":  stats.get("subscriberCount", "hidden"),
        "total_views":  stats.get("viewCount", "0"),
        "video_count":  stats.get("videoCount", "0"),
        "url":          f"https://www.youtube.com/channel/{channel_id}",
    }


@mcp.tool()
def youtube_list_channel_videos(channel_id: str, max_results: int = 20) -> list:
    """List the most recent videos from a channel."""
    # Get uploads playlist ID
    ch = get_youtube().channels().list(
        part="contentDetails", id=channel_id
    ).execute()
    items = ch.get("items", [])
    if not items:
        return []
    uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    response = get_youtube().playlistItems().list(
        part="snippet",
        playlistId=uploads_id,
        maxResults=max_results,
    ).execute()
    return [
        {
            "video_id":  item["snippet"]["resourceId"]["videoId"],
            "title":     item["snippet"].get("title", ""),
            "published": item["snippet"].get("publishedAt", ""),
            "url":       f"https://www.youtube.com/watch?v={item['snippet']['resourceId']['videoId']}",
        }
        for item in response.get("items", [])
    ]


@mcp.tool()
def youtube_my_channel() -> dict:
    """Get details of the authenticated user's own YouTube channel."""
    response = get_youtube().channels().list(
        part="snippet,statistics,contentDetails",
        mine=True,
    ).execute()
    items = response.get("items", [])
    if not items:
        return {"error": "No channel found for authenticated user"}
    c = items[0]
    snippet = c.get("snippet", {})
    stats   = c.get("statistics", {})
    return {
        "channel_id":  c["id"],
        "name":        snippet.get("title", ""),
        "description": snippet.get("description", ""),
        "subscribers": stats.get("subscriberCount", "hidden"),
        "total_views": stats.get("viewCount", "0"),
        "video_count": stats.get("videoCount", "0"),
        "url":         f"https://www.youtube.com/channel/{c['id']}",
    }


# ── COMMENTS ──────────────────────────────────────────────────────────────────

@mcp.tool()
def youtube_get_comments(video_id: str, max_results: int = 20) -> list:
    """Get top-level comments on a video."""
    response = get_youtube().commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=max_results,
        order="relevance",
    ).execute()
    return [
        {
            "comment_id": item["id"],
            "author":     item["snippet"]["topLevelComment"]["snippet"].get("authorDisplayName", ""),
            "text":       item["snippet"]["topLevelComment"]["snippet"].get("textDisplay", ""),
            "likes":      item["snippet"]["topLevelComment"]["snippet"].get("likeCount", 0),
            "published":  item["snippet"]["topLevelComment"]["snippet"].get("publishedAt", ""),
            "reply_count": item["snippet"].get("totalReplyCount", 0),
        }
        for item in response.get("items", [])
    ]


@mcp.tool()
def youtube_reply_to_comment(parent_comment_id: str, text: str) -> dict:
    """Reply to a comment on a video."""
    response = get_youtube().comments().insert(
        part="snippet",
        body={
            "snippet": {
                "parentId": parent_comment_id,
                "textOriginal": text,
            }
        },
    ).execute()
    return {
        "replied": True,
        "comment_id": response["id"],
        "text": text,
        "parent_id": parent_comment_id,
    }


@mcp.tool()
def youtube_post_comment(video_id: str, text: str) -> dict:
    """Post a new top-level comment on a video."""
    response = get_youtube().commentThreads().insert(
        part="snippet",
        body={
            "snippet": {
                "videoId": video_id,
                "topLevelComment": {
                    "snippet": {"textOriginal": text}
                },
            }
        },
    ).execute()
    return {
        "posted": True,
        "comment_id": response["id"],
        "video_id": video_id,
        "text": text,
    }


@mcp.tool()
def youtube_delete_comment(comment_id: str) -> dict:
    """Delete a comment by its ID (must be your own comment)."""
    get_youtube().comments().delete(id=comment_id).execute()
    return {"deleted": True, "comment_id": comment_id}


# ── PLAYLIST MANAGEMENT ───────────────────────────────────────────────────────

@mcp.tool()
def youtube_list_my_playlists(max_results: int = 20) -> list:
    """List all playlists belonging to the authenticated user."""
    response = get_youtube().playlists().list(
        part="snippet,contentDetails",
        mine=True,
        maxResults=max_results,
    ).execute()
    return [
        {
            "playlist_id": item["id"],
            "title":       item["snippet"].get("title", ""),
            "description": item["snippet"].get("description", ""),
            "video_count": item["contentDetails"].get("itemCount", 0),
            "url":         f"https://www.youtube.com/playlist?list={item['id']}",
        }
        for item in response.get("items", [])
    ]


@mcp.tool()
def youtube_create_playlist(title: str, description: str = "", privacy: str = "public") -> dict:
    """
    Create a new YouTube playlist.
    privacy: 'public', 'private', 'unlisted'
    """
    response = get_youtube().playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title, "description": description},
            "status":  {"privacyStatus": privacy},
        },
    ).execute()
    return {
        "playlist_id": response["id"],
        "title":       title,
        "privacy":     privacy,
        "url":         f"https://www.youtube.com/playlist?list={response['id']}",
    }


@mcp.tool()
def youtube_update_playlist(playlist_id: str, title: str = None, description: str = None, privacy: str = None) -> dict:
    """Update a playlist's title, description, or privacy."""
    yt = get_youtube()
    current = yt.playlists().list(part="snippet,status", id=playlist_id).execute()
    if not current.get("items"):
        return {"error": f"Playlist {playlist_id} not found"}
    item    = current["items"][0]
    snippet = item["snippet"]
    status  = item["status"]

    body = {
        "id": playlist_id,
        "snippet": {
            "title":       title       or snippet.get("title", ""),
            "description": description or snippet.get("description", ""),
        },
        "status": {
            "privacyStatus": privacy or status.get("privacyStatus", "public"),
        },
    }
    yt.playlists().update(part="snippet,status", body=body).execute()
    return {"updated": True, "playlist_id": playlist_id, "title": body["snippet"]["title"]}


@mcp.tool()
def youtube_delete_playlist(playlist_id: str) -> dict:
    """Permanently delete a playlist."""
    get_youtube().playlists().delete(id=playlist_id).execute()
    return {"deleted": True, "playlist_id": playlist_id}


@mcp.tool()
def youtube_list_playlist_videos(playlist_id: str, max_results: int = 20) -> list:
    """List all videos inside a playlist."""
    response = get_youtube().playlistItems().list(
        part="snippet",
        playlistId=playlist_id,
        maxResults=max_results,
    ).execute()
    return [
        {
            "item_id":    item["id"],
            "video_id":   item["snippet"]["resourceId"]["videoId"],
            "title":      item["snippet"].get("title", ""),
            "position":   item["snippet"].get("position", 0),
            "url":        f"https://www.youtube.com/watch?v={item['snippet']['resourceId']['videoId']}",
        }
        for item in response.get("items", [])
    ]


@mcp.tool()
def youtube_add_video_to_playlist(playlist_id: str, video_id: str) -> dict:
    """Add a video to a playlist."""
    response = get_youtube().playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {"kind": "youtube#video", "videoId": video_id},
            }
        },
    ).execute()
    return {
        "added": True,
        "item_id":     response["id"],
        "playlist_id": playlist_id,
        "video_id":    video_id,
    }


@mcp.tool()
def youtube_remove_video_from_playlist(playlist_item_id: str) -> dict:
    """
    Remove a video from a playlist using its playlist item ID.
    Get the item_id from youtube_list_playlist_videos.
    """
    get_youtube().playlistItems().delete(id=playlist_item_id).execute()
    return {"removed": True, "playlist_item_id": playlist_item_id}


# ── VIDEO MANAGEMENT ──────────────────────────────────────────────────────────

@mcp.tool()
def youtube_update_video(video_id: str, title: str = None, description: str = None,
                         tags: list = None, privacy: str = None) -> dict:
    """Update a video's title, description, tags, or privacy status."""
    yt = get_youtube()
    current = yt.videos().list(part="snippet,status", id=video_id).execute()
    if not current.get("items"):
        return {"error": f"Video {video_id} not found"}
    item    = current["items"][0]
    snippet = item["snippet"]
    status  = item["status"]

    body = {
        "id": video_id,
        "snippet": {
            "title":       title       or snippet.get("title", ""),
            "description": description or snippet.get("description", ""),
            "tags":        tags        or snippet.get("tags", []),
            "categoryId":  snippet.get("categoryId", "22"),
        },
        "status": {
            "privacyStatus": privacy or status.get("privacyStatus", "public"),
        },
    }
    yt.videos().update(part="snippet,status", body=body).execute()
    return {"updated": True, "video_id": video_id, "title": body["snippet"]["title"]}


@mcp.tool()
def youtube_delete_video(video_id: str) -> dict:
    """Permanently delete a video from your channel."""
    get_youtube().videos().delete(id=video_id).execute()
    return {"deleted": True, "video_id": video_id}


@mcp.tool()
def youtube_upload_video(
    file_path: str,
    title: str,
    description: str = "",
    tags: list = None,
    privacy: str = "public",
    category_id: str = "22",
) -> dict:
    """
    Upload a video file to YouTube.
    file_path: absolute or relative path to the video file (mp4, mov, avi, etc.)
    privacy: 'public', 'private', 'unlisted'
    category_id: '22' = People & Blogs (default). See YouTube category list for others.
    """
    from googleapiclient.http import MediaFileUpload

    body = {
        "snippet": {
            "title":       title,
            "description": description,
            "tags":        tags or [],
            "categoryId":  category_id,
        },
        "status": {"privacyStatus": privacy},
    }

    media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
    request = get_youtube().videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    print(f"  Uploading {file_path}...")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    return {
        "uploaded": True,
        "video_id": video_id,
        "title":    title,
        "privacy":  privacy,
        "url":      f"https://www.youtube.com/watch?v={video_id}",
    }


@mcp.tool()
def youtube_like_video(video_id: str) -> dict:
    """Like a video."""
    get_youtube().videos().rate(id=video_id, rating="like").execute()
    return {"liked": True, "video_id": video_id}


@mcp.tool()
def youtube_unlike_video(video_id: str) -> dict:
    """Remove like/dislike rating from a video."""
    get_youtube().videos().rate(id=video_id, rating="none").execute()
    return {"unliked": True, "video_id": video_id}



# ══════════════════════════════════════════════════════════════════════════════
# GMAIL
# ══════════════════════════════════════════════════════════════════════════════
# Extra setup:
#   1. Enable "Gmail API" in Google Cloud Console
#   2. Delete tokens\gmail_token.json if it exists and run gmail_auth.py once
# ══════════════════════════════════════════════════════════════════════════════

import base64
import email as email_lib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
]
GMAIL_TOKEN_FILE = r"tokens\gmail_token.json"


def get_gmail_creds() -> Credentials:
    """Separate token for Gmail."""
    creds = None
    if os.path.exists(GMAIL_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_FILE, GMAIL_SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, GMAIL_SCOPES)
            creds = flow.run_local_server(port=0)
        os.makedirs(os.path.dirname(GMAIL_TOKEN_FILE), exist_ok=True)
        with open(GMAIL_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return creds


def get_gmail():
    return build("gmail", "v1", credentials=get_gmail_creds())


def _decode_body(payload: dict) -> str:
    """Recursively extract plain text body from email payload."""
    mime_type = payload.get("mimeType", "")
    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data", "")
        return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore") if data else ""
    if mime_type.startswith("multipart/"):
        for part in payload.get("parts", []):
            text = _decode_body(part)
            if text:
                return text
    return ""


def _parse_headers(headers: list) -> dict:
    """Extract common headers into a dict."""
    result = {}
    for h in headers:
        name = h["name"].lower()
        if name in ("from", "to", "cc", "subject", "date"):
            result[name] = h["value"]
    return result


# ── READ / SEARCH ─────────────────────────────────────────────────────────────

@mcp.tool()
def gmail_list_emails(max_results: int = 10, label: str = "INBOX") -> list:
    """
    List recent emails from a Gmail label.
    label: 'INBOX', 'SENT', 'DRAFTS', 'SPAM', 'TRASH', or any custom label name.
    """
    service = get_gmail()
    response = service.users().messages().list(
        userId="me",
        labelIds=[label],
        maxResults=max_results,
    ).execute()
    messages = response.get("messages", [])
    result = []
    for msg in messages:
        m = service.users().messages().get(
            userId="me", id=msg["id"], format="metadata",
            metadataHeaders=["From", "To", "Subject", "Date"],
        ).execute()
        headers = _parse_headers(m.get("payload", {}).get("headers", []))
        result.append({
            "message_id": m["id"],
            "thread_id":  m.get("threadId", ""),
            "subject":    headers.get("subject", "(no subject)"),
            "from":       headers.get("from", ""),
            "to":         headers.get("to", ""),
            "date":       headers.get("date", ""),
            "snippet":    m.get("snippet", ""),
            "labels":     m.get("labelIds", []),
        })
    return result


@mcp.tool()
def gmail_search(query: str, max_results: int = 10) -> list:
    """
    Search emails using Gmail search syntax.
    Examples:
      'from:boss@company.com'
      'subject:invoice is:unread'
      'has:attachment after:2024/01/01'
      'to:me label:important'
    """
    service = get_gmail()
    response = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results,
    ).execute()
    messages = response.get("messages", [])
    result = []
    for msg in messages:
        m = service.users().messages().get(
            userId="me", id=msg["id"], format="metadata",
            metadataHeaders=["From", "To", "Subject", "Date"],
        ).execute()
        headers = _parse_headers(m.get("payload", {}).get("headers", []))
        result.append({
            "message_id": m["id"],
            "thread_id":  m.get("threadId", ""),
            "subject":    headers.get("subject", "(no subject)"),
            "from":       headers.get("from", ""),
            "to":         headers.get("to", ""),
            "date":       headers.get("date", ""),
            "snippet":    m.get("snippet", ""),
        })
    return result


@mcp.tool()
def gmail_read_email(message_id: str) -> dict:
    """
    Read the full content of an email by its message ID.
    Returns headers, full body text, and attachment filenames if any.
    """
    service = get_gmail()
    m = service.users().messages().get(
        userId="me", id=message_id, format="full"
    ).execute()
    payload = m.get("payload", {})
    headers = _parse_headers(payload.get("headers", []))
    body    = _decode_body(payload)

    # Collect attachment names
    attachments = []
    for part in payload.get("parts", []):
        filename = part.get("filename", "")
        if filename:
            attachments.append({
                "filename":      filename,
                "attachment_id": part.get("body", {}).get("attachmentId", ""),
                "mime_type":     part.get("mimeType", ""),
            })

    return {
        "message_id":  message_id,
        "thread_id":   m.get("threadId", ""),
        "subject":     headers.get("subject", "(no subject)"),
        "from":        headers.get("from", ""),
        "to":          headers.get("to", ""),
        "cc":          headers.get("cc", ""),
        "date":        headers.get("date", ""),
        "body":        body,
        "attachments": attachments,
        "labels":      m.get("labelIds", []),
    }


@mcp.tool()
def gmail_get_thread(thread_id: str) -> dict:
    """
    Get all messages in an email thread (full conversation).
    """
    service = get_gmail()
    thread = service.users().threads().get(
        userId="me", id=thread_id, format="full"
    ).execute()
    messages = []
    for m in thread.get("messages", []):
        payload = m.get("payload", {})
        headers = _parse_headers(payload.get("headers", []))
        body    = _decode_body(payload)
        messages.append({
            "message_id": m["id"],
            "from":       headers.get("from", ""),
            "to":         headers.get("to", ""),
            "date":       headers.get("date", ""),
            "body":       body[:2000],   # cap at 2000 chars per message
        })
    return {
        "thread_id":     thread_id,
        "message_count": len(messages),
        "messages":      messages,
    }


@mcp.tool()
def gmail_download_attachment(message_id: str, attachment_id: str, save_path: str) -> dict:
    """
    Download an email attachment and save it locally.
    Get attachment_id from gmail_read_email.
    save_path: local path to save the file e.g. 'downloads/invoice.pdf'
    """
    service = get_gmail()
    attachment = service.users().messages().attachments().get(
        userId="me", messageId=message_id, id=attachment_id
    ).execute()
    data = base64.urlsafe_b64decode(attachment["data"] + "==")
    os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else ".", exist_ok=True)
    with open(save_path, "wb") as f:
        f.write(data)
    return {"downloaded": True, "saved_to": save_path, "size_bytes": len(data)}


# ── SEND / COMPOSE ────────────────────────────────────────────────────────────

@mcp.tool()
def gmail_send_email(to: str, subject: str, body: str, cc: str = "", bcc: str = "") -> dict:
    """
    Send a plain text email.
    to: recipient email address (comma-separated for multiple)
    cc/bcc: optional, comma-separated addresses
    """
    msg = MIMEMultipart()
    msg["To"]      = to
    msg["Subject"] = subject
    if cc:  msg["Cc"]  = cc
    if bcc: msg["Bcc"] = bcc
    msg.attach(MIMEText(body, "plain"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = get_gmail().users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()
    return {"sent": True, "message_id": sent["id"], "to": to, "subject": subject}


@mcp.tool()
def gmail_send_html_email(to: str, subject: str, html_body: str, cc: str = "") -> dict:
    """
    Send an HTML-formatted email.
    html_body: full HTML string e.g. '<h1>Hello</h1><p>This is a message.</p>'
    """
    msg = MIMEMultipart("alternative")
    msg["To"]      = to
    msg["Subject"] = subject
    if cc: msg["Cc"] = cc
    msg.attach(MIMEText(html_body, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = get_gmail().users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()
    return {"sent": True, "message_id": sent["id"], "to": to, "subject": subject}


@mcp.tool()
def gmail_reply_to_email(message_id: str, body: str) -> dict:
    """
    Reply to an existing email, keeping the thread intact.
    """
    service = get_gmail()
    original = service.users().messages().get(
        userId="me", id=message_id, format="metadata",
        metadataHeaders=["From", "To", "Subject", "Message-ID"],
    ).execute()
    headers  = {h["name"].lower(): h["value"] for h in original.get("payload", {}).get("headers", [])}
    reply_to = headers.get("from", "")
    subject  = headers.get("subject", "")
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"
    thread_id   = original.get("threadId", "")
    message_id_header = headers.get("message-id", "")

    msg = MIMEMultipart()
    msg["To"]         = reply_to
    msg["Subject"]    = subject
    msg["In-Reply-To"] = message_id_header
    msg["References"]  = message_id_header
    msg.attach(MIMEText(body, "plain"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = service.users().messages().send(
        userId="me", body={"raw": raw, "threadId": thread_id}
    ).execute()
    return {"replied": True, "message_id": sent["id"], "thread_id": thread_id, "to": reply_to}


@mcp.tool()
def gmail_forward_email(message_id: str, to: str, note: str = "") -> dict:
    """
    Forward an email to another address, with an optional note prepended.
    """
    service = get_gmail()
    original = service.users().messages().get(
        userId="me", id=message_id, format="full"
    ).execute()
    payload = original.get("payload", {})
    headers = _parse_headers(payload.get("headers", []))
    body    = _decode_body(payload)

    fwd_subject = headers.get("subject", "")
    if not fwd_subject.lower().startswith("fwd:"):
        fwd_subject = f"Fwd: {fwd_subject}"

    fwd_body = ""
    if note:
        fwd_body += f"{note}\n\n"
    fwd_body += f"---------- Forwarded message ----------\n"
    fwd_body += f"From: {headers.get('from', '')}\n"
    fwd_body += f"Date: {headers.get('date', '')}\n"
    fwd_body += f"Subject: {headers.get('subject', '')}\n\n"
    fwd_body += body

    msg = MIMEMultipart()
    msg["To"]      = to
    msg["Subject"] = fwd_subject
    msg.attach(MIMEText(fwd_body, "plain"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = service.users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()
    return {"forwarded": True, "message_id": sent["id"], "to": to, "subject": fwd_subject}


# ── DRAFTS ────────────────────────────────────────────────────────────────────

@mcp.tool()
def gmail_create_draft(to: str, subject: str, body: str, cc: str = "") -> dict:
    """Save an email as a draft without sending it."""
    msg = MIMEMultipart()
    msg["To"]      = to
    msg["Subject"] = subject
    if cc: msg["Cc"] = cc
    msg.attach(MIMEText(body, "plain"))

    raw   = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = get_gmail().users().drafts().create(
        userId="me", body={"message": {"raw": raw}}
    ).execute()
    return {"draft_id": draft["id"], "to": to, "subject": subject, "saved": True}


@mcp.tool()
def gmail_list_drafts(max_results: int = 10) -> list:
    """List saved email drafts."""
    service  = get_gmail()
    response = service.users().drafts().list(userId="me", maxResults=max_results).execute()
    drafts   = []
    for d in response.get("drafts", []):
        draft = service.users().drafts().get(userId="me", id=d["id"], format="metadata").execute()
        headers = _parse_headers(draft.get("message", {}).get("payload", {}).get("headers", []))
        drafts.append({
            "draft_id": d["id"],
            "subject":  headers.get("subject", "(no subject)"),
            "to":       headers.get("to", ""),
            "date":     headers.get("date", ""),
        })
    return drafts


@mcp.tool()
def gmail_send_draft(draft_id: str) -> dict:
    """Send a saved draft by its draft ID."""
    sent = get_gmail().users().drafts().send(
        userId="me", body={"id": draft_id}
    ).execute()
    return {"sent": True, "message_id": sent["id"], "draft_id": draft_id}


@mcp.tool()
def gmail_delete_draft(draft_id: str) -> dict:
    """Delete a draft permanently."""
    get_gmail().users().drafts().delete(userId="me", id=draft_id).execute()
    return {"deleted": True, "draft_id": draft_id}


# ── MANAGE / ORGANISE ─────────────────────────────────────────────────────────

@mcp.tool()
def gmail_delete_email(message_id: str) -> dict:
    """Move an email to Trash."""
    get_gmail().users().messages().trash(userId="me", id=message_id).execute()
    return {"trashed": True, "message_id": message_id}


@mcp.tool()
def gmail_permanently_delete_email(message_id: str) -> dict:
    """Permanently delete an email (cannot be undone)."""
    get_gmail().users().messages().delete(userId="me", id=message_id).execute()
    return {"deleted": True, "message_id": message_id}


@mcp.tool()
def gmail_mark_as_read(message_id: str) -> dict:
    """Mark an email as read."""
    get_gmail().users().messages().modify(
        userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]}
    ).execute()
    return {"marked_read": True, "message_id": message_id}


@mcp.tool()
def gmail_mark_as_unread(message_id: str) -> dict:
    """Mark an email as unread."""
    get_gmail().users().messages().modify(
        userId="me", id=message_id, body={"addLabelIds": ["UNREAD"]}
    ).execute()
    return {"marked_unread": True, "message_id": message_id}


@mcp.tool()
def gmail_star_email(message_id: str) -> dict:
    """Star an email."""
    get_gmail().users().messages().modify(
        userId="me", id=message_id, body={"addLabelIds": ["STARRED"]}
    ).execute()
    return {"starred": True, "message_id": message_id}


@mcp.tool()
def gmail_unstar_email(message_id: str) -> dict:
    """Remove star from an email."""
    get_gmail().users().messages().modify(
        userId="me", id=message_id, body={"removeLabelIds": ["STARRED"]}
    ).execute()
    return {"unstarred": True, "message_id": message_id}


@mcp.tool()
def gmail_move_to_label(message_id: str, label_name: str) -> dict:
    """
    Move an email to a label/folder.
    label_name: e.g. 'INBOX', 'SPAM', 'TRASH', or any custom label name.
    """
    service = get_gmail()
    # Find label ID by name
    labels_response = service.users().labels().list(userId="me").execute()
    label_id = None
    for lbl in labels_response.get("labels", []):
        if lbl["name"].upper() == label_name.upper():
            label_id = lbl["id"]
            break
    if not label_id:
        return {"error": f"Label '{label_name}' not found"}
    service.users().messages().modify(
        userId="me", id=message_id,
        body={"addLabelIds": [label_id], "removeLabelIds": ["INBOX"]}
    ).execute()
    return {"moved": True, "message_id": message_id, "label": label_name}


@mcp.tool()
def gmail_list_labels() -> list:
    """List all Gmail labels (system + custom)."""
    response = get_gmail().users().labels().list(userId="me").execute()
    return [
        {"label_id": lbl["id"], "name": lbl["name"], "type": lbl.get("type", "")}
        for lbl in response.get("labels", [])
    ]


@mcp.tool()
def gmail_create_label(label_name: str) -> dict:
    """Create a new Gmail label."""
    label = get_gmail().users().labels().create(
        userId="me", body={"name": label_name}
    ).execute()
    return {"label_id": label["id"], "name": label["name"], "created": True}


@mcp.tool()
def gmail_delete_label(label_id: str) -> dict:
    """Delete a Gmail label by its ID. Get IDs from gmail_list_labels."""
    get_gmail().users().labels().delete(userId="me", id=label_id).execute()
    return {"deleted": True, "label_id": label_id}


@mcp.tool()
def gmail_get_profile() -> dict:
    """Get the authenticated Gmail account profile: email, total messages, threads."""
    profile = get_gmail().users().getProfile(userId="me").execute()
    return {
        "email":          profile.get("emailAddress", ""),
        "total_messages": profile.get("messagesTotal", 0),
        "total_threads":  profile.get("threadsTotal", 0),
        "history_id":     profile.get("historyId", ""),
    }

# ══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run(transport="stdio")