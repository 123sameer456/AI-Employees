"""
MCP Server — Google Workspace (Sheets + Docs + Drive + YouTube + Gmail + Calendar + Forms)
Run with: python server.py

Requirements:
    pip install fastmcp gspread google-api-python-client google-auth google-auth-oauthlib

Auth:
    Run each *_auth.py script once before starting the server.
"""

import os
import sys
from dotenv import load_dotenv, find_dotenv

# Load environment variables — searches current dir and all parent dirs
load_dotenv(find_dotenv(usecwd=False, raise_error_if_not_found=False))

import time
from datetime import datetime, timedelta


def _to_unix_timestamp(dt: datetime | str | int) -> int:
    """
    Convert various date formats to Unix timestamp (seconds since epoch).
    Accepts: datetime object, ISO string, or existing timestamp.
    """
    if isinstance(dt, (int, float)):
        return int(dt)
    if isinstance(dt, str):
        # Try parsing ISO format or common formats
        try:
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except ValueError:
            dt = datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
    if isinstance(dt, datetime):
        # Convert to UTC timestamp
        return int(dt.timestamp())
    raise ValueError(f"Cannot convert {dt} to timestamp")


def _validate_schedule_time(scheduled_time: int) -> bool:
    """Ensure scheduled time is in the future and within Meta's limits (up to 75 days)."""
    now = int(time.time())
    max_future = now + (75 * 24 * 60 * 60)  # 75 days in seconds
    return now < scheduled_time <= max_future



# ── Lazy import cache — heavy libs loaded only on first tool call ─────────────
_gspread       = None
_build         = None
_Credentials   = None
_InstalledAppFlow = None
_Request       = None

def _lazy_imports():
    global _gspread, _build, _Credentials, _InstalledAppFlow, _Request
    if _build is None:
        import gspread as _gs
        import gspread.utils as _gu
        from googleapiclient.discovery import build as _b
        from google.oauth2.credentials import Credentials as _C
        from google_auth_oauthlib.flow import InstalledAppFlow as _F
        from google.auth.transport.requests import Request as _R
        _gspread          = _gs
        _build            = _b
        _Credentials      = _C
        _InstalledAppFlow = _F
        _Request          = _R
    return _gspread, _build, _Credentials, _InstalledAppFlow, _Request

from fastmcp import FastMCP

mcp = FastMCP(
    name="google-workspace",
    instructions="Control Google apps, Meta apps, Linkedin and Slack."
)

# SCOPES = [
#     "https://www.googleapis.com/auth/spreadsheets",
#     "https://www.googleapis.com/auth/documents",
#     "https://www.googleapis.com/auth/drive",
# ]
# CREDENTIALS_FILE = r"credentials\gsheet_cred.json"
# TOKEN_FILE       = r"tokens\gsheet_token.json"


# # ══════════════════════════════════════════════════════════════════════════════
# # AUTH
# # ══════════════════════════════════════════════════════════════════════════════

# def get_creds():
#     creds = None
#     if os.path.exists(TOKEN_FILE):
#         _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
#             creds = flow.run_local_server(port=0)
#         os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
#         with open(TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())
#     return creds

# def get_sheets_client():
#     gspread, _, _, _, _ = _lazy_imports()
#     return gspread.authorize(get_creds())

# def get_docs_service():
#     _, build, _, _, _ = _lazy_imports()
#     return build("docs", "v1", credentials=get_creds())

# def get_drive_service():
#     _, build, _, _, _ = _lazy_imports()
#     return build("drive", "v3", credentials=get_creds())


# # ══════════════════════════════════════════════════════════════════════════════
# # GOOGLE SHEETS
# # ══════════════════════════════════════════════════════════════════════════════

# @mcp.tool()
# def sheets_create_spreadsheet(title: str) -> dict:
#     """Create a new Google Spreadsheet."""
#     sh = get_sheets_client().create(title)
#     return {"spreadsheet_id": sh.id, "title": sh.title, "url": sh.url}

# @mcp.tool()
# def sheets_delete_spreadsheet(spreadsheet_id: str) -> dict:
#     """Permanently delete a spreadsheet."""
#     get_sheets_client().del_spreadsheet(spreadsheet_id)
#     return {"deleted": True, "spreadsheet_id": spreadsheet_id}

# @mcp.tool()
# def sheets_list_spreadsheets() -> list:
#     """List all spreadsheets accessible to the user."""
#     files = get_sheets_client().list_spreadsheet_files()
#     return [{"id": f["id"], "name": f["name"]} for f in files]

# @mcp.tool()
# def sheets_create_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
#     """Add a new sheet (tab) to a spreadsheet."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     ws = sh.add_worksheet(title=sheet_name, rows=100, cols=26)
#     return {"sheet_name": ws.title, "sheet_id": ws.id}

# @mcp.tool()
# def sheets_delete_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
#     """Delete a sheet (tab) from a spreadsheet."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.del_worksheet(sh.worksheet(sheet_name))
#     return {"deleted": True, "sheet_name": sheet_name}

# @mcp.tool()
# def sheets_list_sheets(spreadsheet_id: str) -> list:
#     """List all sheet (tab) names in a spreadsheet."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     return [{"title": ws.title, "id": ws.id} for ws in sh.worksheets()]

# @mcp.tool()
# def sheets_rename_sheet(spreadsheet_id: str, old_name: str, new_name: str) -> dict:
#     """Rename a sheet (tab)."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(old_name).update_title(new_name)
#     return {"renamed": True, "old_name": old_name, "new_name": new_name}

# @mcp.tool()
# def sheets_read_all(spreadsheet_id: str, sheet_name: str) -> list:
#     """Read all values from a sheet as a list of rows."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     return sh.worksheet(sheet_name).get_all_values()

# @mcp.tool()
# def sheets_read_range(spreadsheet_id: str, sheet_name: str, cell_range: str) -> list:
#     """Read values from a specific range e.g. 'A1:C5'."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     return sh.worksheet(sheet_name).get(cell_range)

# @mcp.tool()
# def sheets_read_row(spreadsheet_id: str, sheet_name: str, row_number: int) -> list:
#     """Read all values in a specific row (1-indexed)."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     return sh.worksheet(sheet_name).row_values(row_number)

# @mcp.tool()
# def sheets_read_column(spreadsheet_id: str, sheet_name: str, col_number: int) -> list:
#     """Read all values in a specific column (1-indexed)."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     return sh.worksheet(sheet_name).col_values(col_number)

# @mcp.tool()
# def sheets_write_cell(spreadsheet_id: str, sheet_name: str, cell: str, value: str) -> dict:
#     """Write a value to a single cell e.g. cell='B2'."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).update_acell(cell, value)
#     return {"cell": cell, "value": value, "updated": True}

# @mcp.tool()
# def sheets_write_range(spreadsheet_id: str, sheet_name: str, cell_range: str, values: list) -> dict:
#     """Write a 2D list of values to a range e.g. [['a','b'],['c','d']]."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).update(cell_range, values)
#     return {"range": cell_range, "rows_written": len(values), "updated": True}

# @mcp.tool()
# def sheets_append_row(spreadsheet_id: str, sheet_name: str, values: list) -> dict:
#     """Append a new row of values at the end of the sheet."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).append_row(values)
#     return {"appended": True, "values": values}

# @mcp.tool()
# def sheets_insert_row(spreadsheet_id: str, sheet_name: str, values: list, row_index: int) -> dict:
#     """Insert a row at a specific position (1-indexed). Existing rows shift down."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).insert_row(values, index=row_index)
#     return {"inserted": True, "at_row": row_index, "values": values}

# @mcp.tool()
# def sheets_update_row(spreadsheet_id: str, sheet_name: str, row_number: int, values: list) -> dict:
#     """Overwrite an entire row with new values starting from column A."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).update(f"A{row_number}", [values])
#     return {"updated": True, "row": row_number, "values": values}

# @mcp.tool()
# def sheets_update_column(spreadsheet_id: str, sheet_name: str, col_number: int, values: list) -> dict:
#     """Overwrite an entire column with new values starting from row 1 (col_number is 1-indexed)."""
#     ws = get_sheets_client().open_by_key(spreadsheet_id).worksheet(sheet_name)
#     import gspread.utils as gu
#     col_letter = gu.rowcol_to_a1(1, col_number)[:-1]
#     cell_list = ws.range(f"{col_letter}1:{col_letter}{len(values)}")
#     for cell, val in zip(cell_list, values):
#         cell.value = val
#     ws.update_cells(cell_list)
#     return {"updated": True, "column": col_number, "values": values}

# @mcp.tool()
# def sheets_delete_row(spreadsheet_id: str, sheet_name: str, row_number: int) -> dict:
#     """Delete a row by number (1-indexed). Rows below shift up."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).delete_rows(row_number)
#     return {"deleted": True, "row": row_number}

# @mcp.tool()
# def sheets_delete_column(spreadsheet_id: str, sheet_name: str, col_number: int) -> dict:
#     """Delete a column by number (1-indexed). Columns to the right shift left."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).delete_columns(col_number)
#     return {"deleted": True, "column": col_number}

# @mcp.tool()
# def sheets_clear_sheet(spreadsheet_id: str, sheet_name: str) -> dict:
#     """Clear all values from a sheet without deleting the sheet itself."""
#     sh = get_sheets_client().open_by_key(spreadsheet_id)
#     sh.worksheet(sheet_name).clear()
#     return {"cleared": True, "sheet_name": sheet_name}


# # ══════════════════════════════════════════════════════════════════════════════
# # GOOGLE DOCS
# # ══════════════════════════════════════════════════════════════════════════════

# @mcp.tool()
# def docs_create(title: str) -> dict:
#     """Create a new Google Doc with the given title."""
#     doc = get_docs_service().documents().create(body={"title": title}).execute()
#     doc_id = doc["documentId"]
#     return {
#         "document_id": doc_id,
#         "title": doc["title"],
#         "url": f"https://docs.google.com/document/d/{doc_id}/edit",
#     }

# @mcp.tool()
# def docs_delete(document_id: str) -> dict:
#     """Permanently delete a Google Doc."""
#     get_drive_service().files().delete(fileId=document_id).execute()
#     return {"deleted": True, "document_id": document_id}

# @mcp.tool()
# def docs_list(max_results: int = 20) -> list:
#     """List Google Docs accessible to the user."""
#     results = get_drive_service().files().list(
#         q="mimeType='application/vnd.google-apps.document' and trashed=false",
#         pageSize=max_results,
#         fields="files(id, name, modifiedTime)",
#     ).execute()
#     return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

# @mcp.tool()
# def docs_search(query: str, max_results: int = 10) -> list:
#     """Search Google Docs by name keyword."""
#     safe = query.replace("'", "\\'")
#     results = get_drive_service().files().list(
#         q=f"mimeType='application/vnd.google-apps.document' and name contains '{safe}' and trashed=false",
#         pageSize=max_results,
#         fields="files(id, name, modifiedTime)",
#     ).execute()
#     return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

# @mcp.tool()
# def docs_read(document_id: str) -> dict:
#     """Read the full text content of a Google Doc."""
#     doc = get_docs_service().documents().get(documentId=document_id).execute()
#     parts = []
#     for el in doc.get("body", {}).get("content", []):
#         para = el.get("paragraph")
#         if para:
#             for pe in para.get("elements", []):
#                 tr = pe.get("textRun")
#                 if tr:
#                     parts.append(tr.get("content", ""))
#     return {"document_id": document_id, "title": doc.get("title", ""), "content": "".join(parts)}

# @mcp.tool()
# def docs_get_info(document_id: str) -> dict:
#     """Get metadata: title, revision ID, character count, and URL."""
#     doc = get_docs_service().documents().get(documentId=document_id).execute()
#     chars = sum(
#         len(pe.get("textRun", {}).get("content", ""))
#         for el in doc.get("body", {}).get("content", [])
#         for pe in el.get("paragraph", {}).get("elements", [])
#     )
#     return {
#         "document_id": document_id,
#         "title": doc.get("title", ""),
#         "revision_id": doc.get("revisionId", ""),
#         "character_count": chars,
#         "url": f"https://docs.google.com/document/d/{document_id}/edit",
#     }

# @mcp.tool()
# def docs_rename(document_id: str, new_title: str) -> dict:
#     """Rename a Google Doc."""
#     get_drive_service().files().update(fileId=document_id, body={"name": new_title}).execute()
#     return {"document_id": document_id, "new_title": new_title, "renamed": True}

# @mcp.tool()
# def docs_append_text(document_id: str, text: str) -> dict:
#     """Append text to the end of a Google Doc."""
#     docs = get_docs_service()
#     doc = docs.documents().get(documentId=document_id).execute()
#     content = doc.get("body", {}).get("content", [])
#     end_index = content[-1].get("endIndex", 1) - 1 if content else 1
#     docs.documents().batchUpdate(
#         documentId=document_id,
#         body={"requests": [{"insertText": {"location": {"index": end_index}, "text": text}}]},
#     ).execute()
#     return {"appended": True, "document_id": document_id, "text": text}

# @mcp.tool()
# def docs_insert_text_at(document_id: str, text: str, index: int) -> dict:
#     """Insert text at a specific character index. Use index=1 for the beginning."""
#     get_docs_service().documents().batchUpdate(
#         documentId=document_id,
#         body={"requests": [{"insertText": {"location": {"index": index}, "text": text}}]},
#     ).execute()
#     return {"inserted": True, "document_id": document_id, "at_index": index, "text": text}

# @mcp.tool()
# def docs_replace_text(document_id: str, find: str, replace_with: str) -> dict:
#     """Find and replace all occurrences of a string in a doc."""
#     result = get_docs_service().documents().batchUpdate(
#         documentId=document_id,
#         body={"requests": [{"replaceAllText": {"containsText": {"text": find, "matchCase": True}, "replaceText": replace_with}}]},
#     ).execute()
#     occurrences = result.get("replies", [{}])[0].get("replaceAllText", {}).get("occurrencesChanged", 0)
#     return {"find": find, "replace_with": replace_with, "occurrences_replaced": occurrences}

# @mcp.tool()
# def docs_insert_heading(document_id: str, text: str, level: int = 1) -> dict:
#     """Append a heading (level 1, 2, or 3) to the document."""
#     docs = get_docs_service()
#     doc = docs.documents().get(documentId=document_id).execute()
#     content = doc.get("body", {}).get("content", [])
#     end_index = content[-1].get("endIndex", 1) - 1 if content else 1
#     style = {1: "HEADING_1", 2: "HEADING_2", 3: "HEADING_3"}.get(level, "HEADING_1")
#     docs.documents().batchUpdate(
#         documentId=document_id,
#         body={"requests": [
#             {"insertText": {"location": {"index": end_index}, "text": f"{text}\n"}},
#             {"updateParagraphStyle": {
#                 "range": {"startIndex": end_index, "endIndex": end_index + len(text) + 1},
#                 "paragraphStyle": {"namedStyleType": style},
#                 "fields": "namedStyleType",
#             }},
#         ]},
#     ).execute()
#     return {"inserted_heading": text, "level": level, "document_id": document_id}

# @mcp.tool()
# def docs_clear(document_id: str) -> dict:
#     """Delete all content inside a doc, leaving it blank."""
#     docs = get_docs_service()
#     doc = docs.documents().get(documentId=document_id).execute()
#     content = doc.get("body", {}).get("content", [])
#     end_index = content[-1].get("endIndex", 2) - 1 if content else 2
#     if end_index <= 1:
#         return {"cleared": True, "document_id": document_id, "note": "already empty"}
#     docs.documents().batchUpdate(
#         documentId=document_id,
#         body={"requests": [{"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end_index}}}]},
#     ).execute()
#     return {"cleared": True, "document_id": document_id}

# @mcp.tool()
# def docs_export(document_id: str, format: str = "txt") -> dict:
#     """Export a doc as 'txt' or 'pdf', saved locally. Returns the saved filename."""
#     mime_map = {"txt": "text/plain", "pdf": "application/pdf"}
#     mime = mime_map.get(format.lower(), "text/plain")
#     content = get_drive_service().files().export(fileId=document_id, mimeType=mime).execute()
#     filename = f"exported_{document_id[:8]}.{format.lower()}"
#     with open(filename, "wb") as f:
#         f.write(content)
#     return {"exported": True, "file": filename, "format": format}


# # ══════════════════════════════════════════════════════════════════════════════
# # GOOGLE DRIVE
# # ══════════════════════════════════════════════════════════════════════════════

# @mcp.tool()
# def drive_list_files(max_results: int = 20, file_type: str = "all") -> list:
#     """
#     List files in Google Drive.
#     file_type: 'all', 'folder', 'sheet', 'doc', 'pdf', 'image'
#     """
#     type_map = {
#         "folder": "mimeType='application/vnd.google-apps.folder'",
#         "sheet":  "mimeType='application/vnd.google-apps.spreadsheet'",
#         "doc":    "mimeType='application/vnd.google-apps.document'",
#         "pdf":    "mimeType='application/pdf'",
#         "image":  "mimeType contains 'image/'",
#     }
#     query = type_map.get(file_type, "") + (" and " if file_type != "all" else "") + "trashed=false"
#     if file_type == "all":
#         query = "trashed=false"
#     results = get_drive_service().files().list(
#         q=query,
#         pageSize=max_results,
#         fields="files(id, name, mimeType, modifiedTime, size)",
#     ).execute()
#     return [
#         {"id": f["id"], "name": f["name"], "type": f.get("mimeType", ""), "modified": f.get("modifiedTime", ""), "size": f.get("size", "N/A")}
#         for f in results.get("files", [])
#     ]

# @mcp.tool()
# def drive_search(query: str, max_results: int = 10) -> list:
#     """Search all files in Drive by name keyword."""
#     safe = query.replace("'", "\\'")
#     results = get_drive_service().files().list(
#         q=f"name contains '{safe}' and trashed=false",
#         pageSize=max_results,
#         fields="files(id, name, mimeType, modifiedTime)",
#     ).execute()
#     return [{"id": f["id"], "name": f["name"], "type": f.get("mimeType", ""), "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]

# @mcp.tool()
# def drive_create_folder(folder_name: str, parent_folder_id: str = None) -> dict:
#     """Create a new folder in Drive. Optionally nest it inside a parent folder."""
#     metadata = {
#         "name": folder_name,
#         "mimeType": "application/vnd.google-apps.folder",
#     }
#     if parent_folder_id:
#         metadata["parents"] = [parent_folder_id]
#     folder = get_drive_service().files().create(body=metadata, fields="id, name").execute()
#     return {"folder_id": folder["id"], "name": folder["name"], "created": True}

# @mcp.tool()
# def drive_rename_file(file_id: str, new_name: str) -> dict:
#     """Rename any file or folder in Drive."""
#     get_drive_service().files().update(fileId=file_id, body={"name": new_name}).execute()
#     return {"file_id": file_id, "new_name": new_name, "renamed": True}

# @mcp.tool()
# def drive_delete_file(file_id: str) -> dict:
#     """Permanently delete any file or folder from Drive."""
#     get_drive_service().files().delete(fileId=file_id).execute()
#     return {"deleted": True, "file_id": file_id}

# @mcp.tool()
# def drive_move_file(file_id: str, new_folder_id: str) -> dict:
#     """Move a file to a different folder in Drive."""
#     drive = get_drive_service()
#     file = drive.files().get(fileId=file_id, fields="parents").execute()
#     old_parents = ",".join(file.get("parents", []))
#     drive.files().update(
#         fileId=file_id,
#         addParents=new_folder_id,
#         removeParents=old_parents,
#         fields="id, parents",
#     ).execute()
#     return {"moved": True, "file_id": file_id, "new_folder_id": new_folder_id}

# @mcp.tool()
# def drive_copy_file(file_id: str, new_name: str = None) -> dict:
#     """Create a copy of a file in Drive."""
#     body = {}
#     if new_name:
#         body["name"] = new_name
#     copy = get_drive_service().files().copy(fileId=file_id, body=body, fields="id, name").execute()
#     return {"copy_id": copy["id"], "copy_name": copy["name"], "copied": True}

# @mcp.tool()
# def drive_get_file_info(file_id: str) -> dict:
#     """Get detailed info about a file: name, type, size, owner, created/modified dates."""
#     f = get_drive_service().files().get(
#         fileId=file_id,
#         fields="id, name, mimeType, size, createdTime, modifiedTime, owners, webViewLink",
#     ).execute()
#     owners = [o.get("emailAddress", "") for o in f.get("owners", [])]
#     return {
#         "id": f["id"],
#         "name": f.get("name", ""),
#         "type": f.get("mimeType", ""),
#         "size": f.get("size", "N/A"),
#         "created": f.get("createdTime", ""),
#         "modified": f.get("modifiedTime", ""),
#         "owners": owners,
#         "url": f.get("webViewLink", ""),
#     }

# @mcp.tool()
# def drive_share_file(file_id: str, email: str, role: str = "reader") -> dict:
#     """
#     Share a file with someone by email.
#     role: 'reader', 'commenter', or 'writer'
#     """
#     permission = {"type": "user", "role": role, "emailAddress": email}
#     get_drive_service().permissions().create(
#         fileId=file_id, body=permission, sendNotificationEmail=True
#     ).execute()
#     return {"shared": True, "file_id": file_id, "email": email, "role": role}

# @mcp.tool()
# def drive_list_folders() -> list:
#     """List all folders in Drive."""
#     results = get_drive_service().files().list(
#         q="mimeType='application/vnd.google-apps.folder' and trashed=false",
#         fields="files(id, name, modifiedTime)",
#     ).execute()
#     return [{"id": f["id"], "name": f["name"], "modified": f.get("modifiedTime", "")} for f in results.get("files", [])]




# # ══════════════════════════════════════════════════════════════════════════════
# # YOUTUBE
# # ══════════════════════════════════════════════════════════════════════════════
# # Extra requirement: pip install google-api-python-client
# # Enable "YouTube Data API v3" in Google Cloud Console
# # Re-run auth.py after adding the youtube scope below to SCOPES
# # ══════════════════════════════════════════════════════════════════════════════

# YOUTUBE_SCOPES = [
#     "https://www.googleapis.com/auth/youtube",
#     "https://www.googleapis.com/auth/youtube.upload",
#     "https://www.googleapis.com/auth/youtube.force-ssl",
# ]
# YOUTUBE_TOKEN_FILE = r"tokens\youtube_token.json"


# def get_youtube_creds() -> Credentials:
#     """Separate token for YouTube (different scopes from Workspace)."""
#     creds = None
#     _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     if os.path.exists(YOUTUBE_TOKEN_FILE):
#         creds = Credentials.from_authorized_user_file(YOUTUBE_TOKEN_FILE, YOUTUBE_SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, YOUTUBE_SCOPES)
#             creds = flow.run_local_server(port=0)
#         os.makedirs(os.path.dirname(YOUTUBE_TOKEN_FILE), exist_ok=True)
#         with open(YOUTUBE_TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())
#     return creds


# def get_youtube():
#     _, build, _, _, _ = _lazy_imports()
#     return build("youtube", "v3", credentials=get_youtube_creds())


# # ── SEARCH & READ ─────────────────────────────────────────────────────────────

# @mcp.tool()
# def youtube_search(query: str, max_results: int = 10, content_type: str = "video") -> list:
#     """
#     Search YouTube for videos, channels, or playlists.
#     content_type: 'video', 'channel', 'playlist'
#     """
#     response = get_youtube().search().list(
#         q=query,
#         part="snippet",
#         maxResults=max_results,
#         type=content_type,
#     ).execute()
#     results = []
#     for item in response.get("items", []):
#         snippet = item["snippet"]
#         id_obj  = item["id"]
#         results.append({
#             "type":        content_type,
#             "id":          id_obj.get("videoId") or id_obj.get("channelId") or id_obj.get("playlistId"),
#             "title":       snippet.get("title", ""),
#             "description": snippet.get("description", ""),
#             "channel":     snippet.get("channelTitle", ""),
#             "published":   snippet.get("publishedAt", ""),
#             "thumbnail":   snippet.get("thumbnails", {}).get("default", {}).get("url", ""),
#         })
#     return results


# @mcp.tool()
# def youtube_get_video(video_id: str) -> dict:
#     """Get full details of a video: title, description, tags, stats, duration."""
#     response = get_youtube().videos().list(
#         part="snippet,statistics,contentDetails,status",
#         id=video_id,
#     ).execute()
#     items = response.get("items", [])
#     if not items:
#         return {"error": f"Video {video_id} not found"}
#     v = items[0]
#     snippet    = v.get("snippet", {})
#     stats      = v.get("statistics", {})
#     details    = v.get("contentDetails", {})
#     status     = v.get("status", {})
#     return {
#         "video_id":    video_id,
#         "title":       snippet.get("title", ""),
#         "description": snippet.get("description", ""),
#         "tags":        snippet.get("tags", []),
#         "channel":     snippet.get("channelTitle", ""),
#         "published":   snippet.get("publishedAt", ""),
#         "duration":    details.get("duration", ""),
#         "views":       stats.get("viewCount", "0"),
#         "likes":       stats.get("likeCount", "0"),
#         "comments":    stats.get("commentCount", "0"),
#         "privacy":     status.get("privacyStatus", ""),
#         "url":         f"https://www.youtube.com/watch?v={video_id}",
#     }


# @mcp.tool()
# def youtube_get_channel(channel_id: str) -> dict:
#     """Get details of a YouTube channel: name, description, subscriber count, video count."""
#     response = get_youtube().channels().list(
#         part="snippet,statistics,contentDetails",
#         id=channel_id,
#     ).execute()
#     items = response.get("items", [])
#     if not items:
#         return {"error": f"Channel {channel_id} not found"}
#     c = items[0]
#     snippet = c.get("snippet", {})
#     stats   = c.get("statistics", {})
#     return {
#         "channel_id":   channel_id,
#         "name":         snippet.get("title", ""),
#         "description":  snippet.get("description", ""),
#         "country":      snippet.get("country", ""),
#         "subscribers":  stats.get("subscriberCount", "hidden"),
#         "total_views":  stats.get("viewCount", "0"),
#         "video_count":  stats.get("videoCount", "0"),
#         "url":          f"https://www.youtube.com/channel/{channel_id}",
#     }


# @mcp.tool()
# def youtube_list_channel_videos(channel_id: str, max_results: int = 20) -> list:
#     """List the most recent videos from a channel."""
#     # Get uploads playlist ID
#     ch = get_youtube().channels().list(
#         part="contentDetails", id=channel_id
#     ).execute()
#     items = ch.get("items", [])
#     if not items:
#         return []
#     uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

#     response = get_youtube().playlistItems().list(
#         part="snippet",
#         playlistId=uploads_id,
#         maxResults=max_results,
#     ).execute()
#     return [
#         {
#             "video_id":  item["snippet"]["resourceId"]["videoId"],
#             "title":     item["snippet"].get("title", ""),
#             "published": item["snippet"].get("publishedAt", ""),
#             "url":       f"https://www.youtube.com/watch?v={item['snippet']['resourceId']['videoId']}",
#         }
#         for item in response.get("items", [])
#     ]


# @mcp.tool()
# def youtube_my_channel() -> dict:
#     """Get details of the authenticated user's own YouTube channel."""
#     response = get_youtube().channels().list(
#         part="snippet,statistics,contentDetails",
#         mine=True,
#     ).execute()
#     items = response.get("items", [])
#     if not items:
#         return {"error": "No channel found for authenticated user"}
#     c = items[0]
#     snippet = c.get("snippet", {})
#     stats   = c.get("statistics", {})
#     return {
#         "channel_id":  c["id"],
#         "name":        snippet.get("title", ""),
#         "description": snippet.get("description", ""),
#         "subscribers": stats.get("subscriberCount", "hidden"),
#         "total_views": stats.get("viewCount", "0"),
#         "video_count": stats.get("videoCount", "0"),
#         "url":         f"https://www.youtube.com/channel/{c['id']}",
#     }


# # ── COMMENTS ──────────────────────────────────────────────────────────────────

# @mcp.tool()
# def youtube_get_comments(video_id: str, max_results: int = 20) -> list:
#     """Get top-level comments on a video."""
#     response = get_youtube().commentThreads().list(
#         part="snippet",
#         videoId=video_id,
#         maxResults=max_results,
#         order="relevance",
#     ).execute()
#     return [
#         {
#             "comment_id": item["id"],
#             "author":     item["snippet"]["topLevelComment"]["snippet"].get("authorDisplayName", ""),
#             "text":       item["snippet"]["topLevelComment"]["snippet"].get("textDisplay", ""),
#             "likes":      item["snippet"]["topLevelComment"]["snippet"].get("likeCount", 0),
#             "published":  item["snippet"]["topLevelComment"]["snippet"].get("publishedAt", ""),
#             "reply_count": item["snippet"].get("totalReplyCount", 0),
#         }
#         for item in response.get("items", [])
#     ]


# @mcp.tool()
# def youtube_reply_to_comment(parent_comment_id: str, text: str) -> dict:
#     """Reply to a comment on a video."""
#     response = get_youtube().comments().insert(
#         part="snippet",
#         body={
#             "snippet": {
#                 "parentId": parent_comment_id,
#                 "textOriginal": text,
#             }
#         },
#     ).execute()
#     return {
#         "replied": True,
#         "comment_id": response["id"],
#         "text": text,
#         "parent_id": parent_comment_id,
#     }


# @mcp.tool()
# def youtube_post_comment(video_id: str, text: str) -> dict:
#     """Post a new top-level comment on a video."""
#     response = get_youtube().commentThreads().insert(
#         part="snippet",
#         body={
#             "snippet": {
#                 "videoId": video_id,
#                 "topLevelComment": {
#                     "snippet": {"textOriginal": text}
#                 },
#             }
#         },
#     ).execute()
#     return {
#         "posted": True,
#         "comment_id": response["id"],
#         "video_id": video_id,
#         "text": text,
#     }


# @mcp.tool()
# def youtube_delete_comment(comment_id: str) -> dict:
#     """Delete a comment by its ID (must be your own comment)."""
#     get_youtube().comments().delete(id=comment_id).execute()
#     return {"deleted": True, "comment_id": comment_id}


# # ── PLAYLIST MANAGEMENT ───────────────────────────────────────────────────────

# @mcp.tool()
# def youtube_list_my_playlists(max_results: int = 20) -> list:
#     """List all playlists belonging to the authenticated user."""
#     response = get_youtube().playlists().list(
#         part="snippet,contentDetails",
#         mine=True,
#         maxResults=max_results,
#     ).execute()
#     return [
#         {
#             "playlist_id": item["id"],
#             "title":       item["snippet"].get("title", ""),
#             "description": item["snippet"].get("description", ""),
#             "video_count": item["contentDetails"].get("itemCount", 0),
#             "url":         f"https://www.youtube.com/playlist?list={item['id']}",
#         }
#         for item in response.get("items", [])
#     ]


# @mcp.tool()
# def youtube_create_playlist(title: str, description: str = "", privacy: str = "public") -> dict:
#     """
#     Create a new YouTube playlist.
#     privacy: 'public', 'private', 'unlisted'
#     """
#     response = get_youtube().playlists().insert(
#         part="snippet,status",
#         body={
#             "snippet": {"title": title, "description": description},
#             "status":  {"privacyStatus": privacy},
#         },
#     ).execute()
#     return {
#         "playlist_id": response["id"],
#         "title":       title,
#         "privacy":     privacy,
#         "url":         f"https://www.youtube.com/playlist?list={response['id']}",
#     }


# @mcp.tool()
# def youtube_update_playlist(playlist_id: str, title: str = None, description: str = None, privacy: str = None) -> dict:
#     """Update a playlist's title, description, or privacy."""
#     yt = get_youtube()
#     current = yt.playlists().list(part="snippet,status", id=playlist_id).execute()
#     if not current.get("items"):
#         return {"error": f"Playlist {playlist_id} not found"}
#     item    = current["items"][0]
#     snippet = item["snippet"]
#     status  = item["status"]

#     body = {
#         "id": playlist_id,
#         "snippet": {
#             "title":       title       or snippet.get("title", ""),
#             "description": description or snippet.get("description", ""),
#         },
#         "status": {
#             "privacyStatus": privacy or status.get("privacyStatus", "public"),
#         },
#     }
#     yt.playlists().update(part="snippet,status", body=body).execute()
#     return {"updated": True, "playlist_id": playlist_id, "title": body["snippet"]["title"]}


# @mcp.tool()
# def youtube_delete_playlist(playlist_id: str) -> dict:
#     """Permanently delete a playlist."""
#     get_youtube().playlists().delete(id=playlist_id).execute()
#     return {"deleted": True, "playlist_id": playlist_id}


# @mcp.tool()
# def youtube_list_playlist_videos(playlist_id: str, max_results: int = 20) -> list:
#     """List all videos inside a playlist."""
#     response = get_youtube().playlistItems().list(
#         part="snippet",
#         playlistId=playlist_id,
#         maxResults=max_results,
#     ).execute()
#     return [
#         {
#             "item_id":    item["id"],
#             "video_id":   item["snippet"]["resourceId"]["videoId"],
#             "title":      item["snippet"].get("title", ""),
#             "position":   item["snippet"].get("position", 0),
#             "url":        f"https://www.youtube.com/watch?v={item['snippet']['resourceId']['videoId']}",
#         }
#         for item in response.get("items", [])
#     ]


# @mcp.tool()
# def youtube_add_video_to_playlist(playlist_id: str, video_id: str) -> dict:
#     """Add a video to a playlist."""
#     response = get_youtube().playlistItems().insert(
#         part="snippet",
#         body={
#             "snippet": {
#                 "playlistId": playlist_id,
#                 "resourceId": {"kind": "youtube#video", "videoId": video_id},
#             }
#         },
#     ).execute()
#     return {
#         "added": True,
#         "item_id":     response["id"],
#         "playlist_id": playlist_id,
#         "video_id":    video_id,
#     }


# @mcp.tool()
# def youtube_remove_video_from_playlist(playlist_item_id: str) -> dict:
#     """
#     Remove a video from a playlist using its playlist item ID.
#     Get the item_id from youtube_list_playlist_videos.
#     """
#     get_youtube().playlistItems().delete(id=playlist_item_id).execute()
#     return {"removed": True, "playlist_item_id": playlist_item_id}


# # ── VIDEO MANAGEMENT ──────────────────────────────────────────────────────────

# @mcp.tool()
# def youtube_update_video(video_id: str, title: str = None, description: str = None,
#                          tags: list = None, privacy: str = None) -> dict:
#     """Update a video's title, description, tags, or privacy status."""
#     yt = get_youtube()
#     current = yt.videos().list(part="snippet,status", id=video_id).execute()
#     if not current.get("items"):
#         return {"error": f"Video {video_id} not found"}
#     item    = current["items"][0]
#     snippet = item["snippet"]
#     status  = item["status"]

#     body = {
#         "id": video_id,
#         "snippet": {
#             "title":       title       or snippet.get("title", ""),
#             "description": description or snippet.get("description", ""),
#             "tags":        tags        or snippet.get("tags", []),
#             "categoryId":  snippet.get("categoryId", "22"),
#         },
#         "status": {
#             "privacyStatus": privacy or status.get("privacyStatus", "public"),
#         },
#     }
#     yt.videos().update(part="snippet,status", body=body).execute()
#     return {"updated": True, "video_id": video_id, "title": body["snippet"]["title"]}


# @mcp.tool()
# def youtube_delete_video(video_id: str) -> dict:
#     """Permanently delete a video from your channel."""
#     get_youtube().videos().delete(id=video_id).execute()
#     return {"deleted": True, "video_id": video_id}


# @mcp.tool()
# def youtube_upload_video(
#     file_path: str,
#     title: str,
#     description: str = "",
#     tags: list = None,
#     privacy: str = "public",
#     category_id: str = "22",
# ) -> dict:
#     """
#     Upload a video file to YouTube.
#     file_path: absolute or relative path to the video file (mp4, mov, avi, etc.)
#     privacy: 'public', 'private', 'unlisted'
#     category_id: '22' = People & Blogs (default). See YouTube category list for others.
#     """
#     from googleapiclient.http import MediaFileUpload

#     body = {
#         "snippet": {
#             "title":       title,
#             "description": description,
#             "tags":        tags or [],
#             "categoryId":  category_id,
#         },
#         "status": {"privacyStatus": privacy},
#     }

#     media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
#     request = get_youtube().videos().insert(
#         part="snippet,status",
#         body=body,
#         media_body=media,
#     )

#     print(f"  Uploading {file_path}...", file=sys.stderr)
#     response = None
#     while response is None:
#         status, response = request.next_chunk()
#         if status:
#             print(f"  Upload progress: {int(status.progress() * 100)}%", file=sys.stderr)

#     video_id = response["id"]
#     return {
#         "uploaded": True,
#         "video_id": video_id,
#         "title":    title,
#         "privacy":  privacy,
#         "url":      f"https://www.youtube.com/watch?v={video_id}",
#     }


# @mcp.tool()
# def youtube_like_video(video_id: str) -> dict:
#     """Like a video."""
#     get_youtube().videos().rate(id=video_id, rating="like").execute()
#     return {"liked": True, "video_id": video_id}


# @mcp.tool()
# def youtube_unlike_video(video_id: str) -> dict:
#     """Remove like/dislike rating from a video."""
#     get_youtube().videos().rate(id=video_id, rating="none").execute()
#     return {"unliked": True, "video_id": video_id}

# # ══════════════════════════════════════════════════════════════════════════════
# # GMAIL
# # ══════════════════════════════════════════════════════════════════════════════
# # Extra setup:
# #   1. Enable "Gmail API" in Google Cloud Console
# #   2. Delete tokens\gmail_token.json if it exists and run gmail_auth.py once
# # ══════════════════════════════════════════════════════════════════════════════

# import base64
# import email as email_lib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from email.mime.base import MIMEBase
# from email import encoders

# GMAIL_SCOPES = [
#     "https://www.googleapis.com/auth/gmail.modify",
#     "https://www.googleapis.com/auth/gmail.compose",
#     "https://www.googleapis.com/auth/gmail.send",
# ]
# GMAIL_TOKEN_FILE = r"tokens\gmail_token.json"


# def get_gmail_creds() -> Credentials:
#     """Separate token for Gmail."""
#     creds = None
#     _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     if os.path.exists(GMAIL_TOKEN_FILE):
#         creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_FILE, GMAIL_SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, GMAIL_SCOPES)
#             creds = flow.run_local_server(port=0)
#         os.makedirs(os.path.dirname(GMAIL_TOKEN_FILE), exist_ok=True)
#         with open(GMAIL_TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())
#     return creds


# def get_gmail():
#     _, build, _, _, _ = _lazy_imports()
#     return build("gmail", "v1", credentials=get_gmail_creds())


# def _decode_body(payload: dict) -> str:
#     """Recursively extract plain text body from email payload."""
#     mime_type = payload.get("mimeType", "")
#     if mime_type == "text/plain":
#         data = payload.get("body", {}).get("data", "")
#         return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore") if data else ""
#     if mime_type.startswith("multipart/"):
#         for part in payload.get("parts", []):
#             text = _decode_body(part)
#             if text:
#                 return text
#     return ""


# def _parse_headers(headers: list) -> dict:
#     """Extract common headers into a dict."""
#     result = {}
#     for h in headers:
#         name = h["name"].lower()
#         if name in ("from", "to", "cc", "subject", "date"):
#             result[name] = h["value"]
#     return result


# # ── READ / SEARCH ─────────────────────────────────────────────────────────────

# @mcp.tool()
# def gmail_list_emails(max_results: int = 10, label: str = "INBOX") -> list:
#     """
#     List recent emails from a Gmail label.
#     label: 'INBOX', 'SENT', 'DRAFTS', 'SPAM', 'TRASH', or any custom label name.
#     """
#     service = get_gmail()
#     response = service.users().messages().list(
#         userId="me",
#         labelIds=[label],
#         maxResults=max_results,
#     ).execute()
#     messages = response.get("messages", [])
#     result = []
#     for msg in messages:
#         m = service.users().messages().get(
#             userId="me", id=msg["id"], format="metadata",
#             metadataHeaders=["From", "To", "Subject", "Date"],
#         ).execute()
#         headers = _parse_headers(m.get("payload", {}).get("headers", []))
#         result.append({
#             "message_id": m["id"],
#             "thread_id":  m.get("threadId", ""),
#             "subject":    headers.get("subject", "(no subject)"),
#             "from":       headers.get("from", ""),
#             "to":         headers.get("to", ""),
#             "date":       headers.get("date", ""),
#             "snippet":    m.get("snippet", ""),
#             "labels":     m.get("labelIds", []),
#         })
#     return result


# @mcp.tool()
# def gmail_search(query: str, max_results: int = 10) -> list:
#     """
#     Search emails using Gmail search syntax.
#     Examples:
#       'from:boss@company.com'
#       'subject:invoice is:unread'
#       'has:attachment after:2024/01/01'
#       'to:me label:important'
#     """
#     service = get_gmail()
#     response = service.users().messages().list(
#         userId="me",
#         q=query,
#         maxResults=max_results,
#     ).execute()
#     messages = response.get("messages", [])
#     result = []
#     for msg in messages:
#         m = service.users().messages().get(
#             userId="me", id=msg["id"], format="metadata",
#             metadataHeaders=["From", "To", "Subject", "Date"],
#         ).execute()
#         headers = _parse_headers(m.get("payload", {}).get("headers", []))
#         result.append({
#             "message_id": m["id"],
#             "thread_id":  m.get("threadId", ""),
#             "subject":    headers.get("subject", "(no subject)"),
#             "from":       headers.get("from", ""),
#             "to":         headers.get("to", ""),
#             "date":       headers.get("date", ""),
#             "snippet":    m.get("snippet", ""),
#         })
#     return result


# @mcp.tool()
# def gmail_read_email(message_id: str) -> dict:
#     """
#     Read the full content of an email by its message ID.
#     Returns headers, full body text, and attachment filenames if any.
#     """
#     service = get_gmail()
#     m = service.users().messages().get(
#         userId="me", id=message_id, format="full"
#     ).execute()
#     payload = m.get("payload", {})
#     headers = _parse_headers(payload.get("headers", []))
#     body    = _decode_body(payload)

#     # Collect attachment names
#     attachments = []
#     for part in payload.get("parts", []):
#         filename = part.get("filename", "")
#         if filename:
#             attachments.append({
#                 "filename":      filename,
#                 "attachment_id": part.get("body", {}).get("attachmentId", ""),
#                 "mime_type":     part.get("mimeType", ""),
#             })

#     return {
#         "message_id":  message_id,
#         "thread_id":   m.get("threadId", ""),
#         "subject":     headers.get("subject", "(no subject)"),
#         "from":        headers.get("from", ""),
#         "to":          headers.get("to", ""),
#         "cc":          headers.get("cc", ""),
#         "date":        headers.get("date", ""),
#         "body":        body,
#         "attachments": attachments,
#         "labels":      m.get("labelIds", []),
#     }


# @mcp.tool()
# def gmail_get_thread(thread_id: str) -> dict:
#     """
#     Get all messages in an email thread (full conversation).
#     """
#     service = get_gmail()
#     thread = service.users().threads().get(
#         userId="me", id=thread_id, format="full"
#     ).execute()
#     messages = []
#     for m in thread.get("messages", []):
#         payload = m.get("payload", {})
#         headers = _parse_headers(payload.get("headers", []))
#         body    = _decode_body(payload)
#         messages.append({
#             "message_id": m["id"],
#             "from":       headers.get("from", ""),
#             "to":         headers.get("to", ""),
#             "date":       headers.get("date", ""),
#             "body":       body[:2000],   # cap at 2000 chars per message
#         })
#     return {
#         "thread_id":     thread_id,
#         "message_count": len(messages),
#         "messages":      messages,
#     }


# @mcp.tool()
# def gmail_download_attachment(message_id: str, attachment_id: str, save_path: str) -> dict:
#     """
#     Download an email attachment and save it locally.
#     Get attachment_id from gmail_read_email.
#     save_path: local path to save the file e.g. 'downloads/invoice.pdf'
#     """
#     service = get_gmail()
#     attachment = service.users().messages().attachments().get(
#         userId="me", messageId=message_id, id=attachment_id
#     ).execute()
#     data = base64.urlsafe_b64decode(attachment["data"] + "==")
#     os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else ".", exist_ok=True)
#     with open(save_path, "wb") as f:
#         f.write(data)
#     return {"downloaded": True, "saved_to": save_path, "size_bytes": len(data)}


# # ── SEND / COMPOSE ────────────────────────────────────────────────────────────

# @mcp.tool()
# def gmail_send_email(to: str, subject: str, body: str, cc: str = "", bcc: str = "") -> dict:
#     """
#     Send a plain text email.
#     to: recipient email address (comma-separated for multiple)
#     cc/bcc: optional, comma-separated addresses
#     """
#     msg = MIMEMultipart()
#     msg["To"]      = to
#     msg["Subject"] = subject
#     if cc:  msg["Cc"]  = cc
#     if bcc: msg["Bcc"] = bcc
#     msg.attach(MIMEText(body, "plain"))

#     raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
#     sent = get_gmail().users().messages().send(
#         userId="me", body={"raw": raw}
#     ).execute()
#     return {"sent": True, "message_id": sent["id"], "to": to, "subject": subject}


# @mcp.tool()
# def gmail_send_html_email(to: str, subject: str, html_body: str, cc: str = "") -> dict:
#     """
#     Send an HTML-formatted email.
#     html_body: full HTML string e.g. '<h1>Hello</h1><p>This is a message.</p>'
#     """
#     msg = MIMEMultipart("alternative")
#     msg["To"]      = to
#     msg["Subject"] = subject
#     if cc: msg["Cc"] = cc
#     msg.attach(MIMEText(html_body, "html"))

#     raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
#     sent = get_gmail().users().messages().send(
#         userId="me", body={"raw": raw}
#     ).execute()
#     return {"sent": True, "message_id": sent["id"], "to": to, "subject": subject}


# @mcp.tool()
# def gmail_reply_to_email(message_id: str, body: str) -> dict:
#     """
#     Reply to an existing email, keeping the thread intact.
#     """
#     service = get_gmail()
#     original = service.users().messages().get(
#         userId="me", id=message_id, format="metadata",
#         metadataHeaders=["From", "To", "Subject", "Message-ID"],
#     ).execute()
#     headers  = {h["name"].lower(): h["value"] for h in original.get("payload", {}).get("headers", [])}
#     reply_to = headers.get("from", "")
#     subject  = headers.get("subject", "")
#     if not subject.lower().startswith("re:"):
#         subject = f"Re: {subject}"
#     thread_id   = original.get("threadId", "")
#     message_id_header = headers.get("message-id", "")

#     msg = MIMEMultipart()
#     msg["To"]         = reply_to
#     msg["Subject"]    = subject
#     msg["In-Reply-To"] = message_id_header
#     msg["References"]  = message_id_header
#     msg.attach(MIMEText(body, "plain"))

#     raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
#     sent = service.users().messages().send(
#         userId="me", body={"raw": raw, "threadId": thread_id}
#     ).execute()
#     return {"replied": True, "message_id": sent["id"], "thread_id": thread_id, "to": reply_to}


# @mcp.tool()
# def gmail_forward_email(message_id: str, to: str, note: str = "") -> dict:
#     """
#     Forward an email to another address, with an optional note prepended.
#     """
#     service = get_gmail()
#     original = service.users().messages().get(
#         userId="me", id=message_id, format="full"
#     ).execute()
#     payload = original.get("payload", {})
#     headers = _parse_headers(payload.get("headers", []))
#     body    = _decode_body(payload)

#     fwd_subject = headers.get("subject", "")
#     if not fwd_subject.lower().startswith("fwd:"):
#         fwd_subject = f"Fwd: {fwd_subject}"

#     fwd_body = ""
#     if note:
#         fwd_body += f"{note}\n\n"
#     fwd_body += f"---------- Forwarded message ----------\n"
#     fwd_body += f"From: {headers.get('from', '')}\n"
#     fwd_body += f"Date: {headers.get('date', '')}\n"
#     fwd_body += f"Subject: {headers.get('subject', '')}\n\n"
#     fwd_body += body

#     msg = MIMEMultipart()
#     msg["To"]      = to
#     msg["Subject"] = fwd_subject
#     msg.attach(MIMEText(fwd_body, "plain"))

#     raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
#     sent = service.users().messages().send(
#         userId="me", body={"raw": raw}
#     ).execute()
#     return {"forwarded": True, "message_id": sent["id"], "to": to, "subject": fwd_subject}


# # ── DRAFTS ────────────────────────────────────────────────────────────────────

# @mcp.tool()
# def gmail_create_draft(to: str, subject: str, body: str, cc: str = "") -> dict:
#     """Save an email as a draft without sending it."""
#     msg = MIMEMultipart()
#     msg["To"]      = to
#     msg["Subject"] = subject
#     if cc: msg["Cc"] = cc
#     msg.attach(MIMEText(body, "plain"))

#     raw   = base64.urlsafe_b64encode(msg.as_bytes()).decode()
#     draft = get_gmail().users().drafts().create(
#         userId="me", body={"message": {"raw": raw}}
#     ).execute()
#     return {"draft_id": draft["id"], "to": to, "subject": subject, "saved": True}


# @mcp.tool()
# def gmail_list_drafts(max_results: int = 10) -> list:
#     """List saved email drafts."""
#     service  = get_gmail()
#     response = service.users().drafts().list(userId="me", maxResults=max_results).execute()
#     drafts   = []
#     for d in response.get("drafts", []):
#         draft = service.users().drafts().get(userId="me", id=d["id"], format="metadata").execute()
#         headers = _parse_headers(draft.get("message", {}).get("payload", {}).get("headers", []))
#         drafts.append({
#             "draft_id": d["id"],
#             "subject":  headers.get("subject", "(no subject)"),
#             "to":       headers.get("to", ""),
#             "date":     headers.get("date", ""),
#         })
#     return drafts


# @mcp.tool()
# def gmail_send_draft(draft_id: str) -> dict:
#     """Send a saved draft by its draft ID."""
#     sent = get_gmail().users().drafts().send(
#         userId="me", body={"id": draft_id}
#     ).execute()
#     return {"sent": True, "message_id": sent["id"], "draft_id": draft_id}


# @mcp.tool()
# def gmail_delete_draft(draft_id: str) -> dict:
#     """Delete a draft permanently."""
#     get_gmail().users().drafts().delete(userId="me", id=draft_id).execute()
#     return {"deleted": True, "draft_id": draft_id}


# # ── MANAGE / ORGANISE ─────────────────────────────────────────────────────────

# @mcp.tool()
# def gmail_delete_email(message_id: str) -> dict:
#     """Move an email to Trash."""
#     get_gmail().users().messages().trash(userId="me", id=message_id).execute()
#     return {"trashed": True, "message_id": message_id}


# @mcp.tool()
# def gmail_permanently_delete_email(message_id: str) -> dict:
#     """Permanently delete an email (cannot be undone)."""
#     get_gmail().users().messages().delete(userId="me", id=message_id).execute()
#     return {"deleted": True, "message_id": message_id}


# @mcp.tool()
# def gmail_mark_as_read(message_id: str) -> dict:
#     """Mark an email as read."""
#     get_gmail().users().messages().modify(
#         userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]}
#     ).execute()
#     return {"marked_read": True, "message_id": message_id}


# @mcp.tool()
# def gmail_mark_as_unread(message_id: str) -> dict:
#     """Mark an email as unread."""
#     get_gmail().users().messages().modify(
#         userId="me", id=message_id, body={"addLabelIds": ["UNREAD"]}
#     ).execute()
#     return {"marked_unread": True, "message_id": message_id}


# @mcp.tool()
# def gmail_star_email(message_id: str) -> dict:
#     """Star an email."""
#     get_gmail().users().messages().modify(
#         userId="me", id=message_id, body={"addLabelIds": ["STARRED"]}
#     ).execute()
#     return {"starred": True, "message_id": message_id}


# @mcp.tool()
# def gmail_unstar_email(message_id: str) -> dict:
#     """Remove star from an email."""
#     get_gmail().users().messages().modify(
#         userId="me", id=message_id, body={"removeLabelIds": ["STARRED"]}
#     ).execute()
#     return {"unstarred": True, "message_id": message_id}


# @mcp.tool()
# def gmail_move_to_label(message_id: str, label_name: str) -> dict:
#     """
#     Move an email to a label/folder.
#     label_name: e.g. 'INBOX', 'SPAM', 'TRASH', or any custom label name.
#     """
#     service = get_gmail()
#     # Find label ID by name
#     labels_response = service.users().labels().list(userId="me").execute()
#     label_id = None
#     for lbl in labels_response.get("labels", []):
#         if lbl["name"].upper() == label_name.upper():
#             label_id = lbl["id"]
#             break
#     if not label_id:
#         return {"error": f"Label '{label_name}' not found"}
#     service.users().messages().modify(
#         userId="me", id=message_id,
#         body={"addLabelIds": [label_id], "removeLabelIds": ["INBOX"]}
#     ).execute()
#     return {"moved": True, "message_id": message_id, "label": label_name}


# @mcp.tool()
# def gmail_list_labels() -> list:
#     """List all Gmail labels (system + custom)."""
#     response = get_gmail().users().labels().list(userId="me").execute()
#     return [
#         {"label_id": lbl["id"], "name": lbl["name"], "type": lbl.get("type", "")}
#         for lbl in response.get("labels", [])
#     ]


# @mcp.tool()
# def gmail_create_label(label_name: str) -> dict:
#     """Create a new Gmail label."""
#     label = get_gmail().users().labels().create(
#         userId="me", body={"name": label_name}
#     ).execute()
#     return {"label_id": label["id"], "name": label["name"], "created": True}


# @mcp.tool()
# def gmail_delete_label(label_id: str) -> dict:
#     """Delete a Gmail label by its ID. Get IDs from gmail_list_labels."""
#     get_gmail().users().labels().delete(userId="me", id=label_id).execute()
#     return {"deleted": True, "label_id": label_id}


# @mcp.tool()
# def gmail_get_profile() -> dict:
#     """Get the authenticated Gmail account profile: email, total messages, threads."""
#     profile = get_gmail().users().getProfile(userId="me").execute()
#     return {
#         "email":          profile.get("emailAddress", ""),
#         "total_messages": profile.get("messagesTotal", 0),
#         "total_threads":  profile.get("threadsTotal", 0),
#         "history_id":     profile.get("historyId", ""),
#     }

# # ══════════════════════════════════════════════════════════════════════════════



# # ══════════════════════════════════════════════════════════════════════════════
# # META — FACEBOOK + INSTAGRAM + THREADS
# # ══════════════════════════════════════════════════════════════════════════════
# # Auth: API tokens (NOT OAuth — uses env variables)
# # Setup:
# #   set META_ACCESS_TOKEN=your_long_lived_user_token
# #   set META_PAGE_ID=your_facebook_page_id
# #   set META_PAGE_TOKEN=your_page_specific_token
# #   set INSTAGRAM_ACCOUNT_ID=your_instagram_business_account_id
# #
# # Requirements:
# #   pip install requests
# # ══════════════════════════════════════════════════════════════════════════════

import requests as _requests

META_ACCESS_TOKEN    = os.environ.get("META_ACCESS_TOKEN", "")
META_PAGE_ID         = os.environ.get("META_PAGE_ID", "")
INSTAGRAM_ACCOUNT_ID = os.environ.get("INSTAGRAM_ACCOUNT_ID", "")
META_BASE            = "https://graph.facebook.com/v19.0"

# Cache for page token — fetched fresh on first use
_page_token_cache = None


def _get_page_token() -> str:
    """
    Always fetch a fresh page token using the user token + direct page access.
    This is more reliable than storing META_PAGE_TOKEN as an env variable.
    Caches the result for the session.
    """
    global _page_token_cache
    if _page_token_cache:
        return _page_token_cache
    if not META_ACCESS_TOKEN or not META_PAGE_ID:
        raise ValueError("META_ACCESS_TOKEN and META_PAGE_ID env variables must be set.")
    r = _requests.get(f"{META_BASE}/{META_PAGE_ID}", params={
        "fields":       "access_token",
        "access_token": META_ACCESS_TOKEN,
    })
    token = r.json().get("access_token", "")
    if not token:
        raise ValueError(f"Could not fetch page token. Response: {r.json()}")
    _page_token_cache = token
    return token


def _meta_get(endpoint: str, params: dict = None, token: str = None) -> dict:
    """Make a GET request to the Meta Graph API."""
    params = params or {}
    params["access_token"] = token or _get_page_token()
    r = _requests.get(f"{META_BASE}/{endpoint}", params=params)
    return r.json()


def _meta_post(endpoint: str, data: dict = None, token: str = None) -> dict:
    """Make a POST request to the Meta Graph API."""
    data = data or {}
    data["access_token"] = token or _get_page_token()
    r = _requests.post(f"{META_BASE}/{endpoint}", data=data)
    return r.json()


def _meta_delete(endpoint: str, token: str = None) -> dict:
    """Make a DELETE request to the Meta Graph API."""
    r = _requests.delete(f"{META_BASE}/{endpoint}", params={
        "access_token": token or _get_page_token()
    })
    return r.json()


def _check_meta_env():
    """Raise if required env variables are missing."""
    if not META_ACCESS_TOKEN:
        raise ValueError("META_ACCESS_TOKEN env variable not set.")
    if not META_PAGE_ID:
        raise ValueError("META_PAGE_ID env variable not set.")


# ── FACEBOOK PAGE ─────────────────────────────────────────────────────────────

@mcp.tool()
def fb_get_page_info() -> dict:
    """Get details about your Facebook Page — name, followers, category, about."""
    _check_meta_env()
    return _meta_get(META_PAGE_ID, {
        "fields": "id,name,about,category,fan_count,followers_count,website,phone,emails,link"
    })


@mcp.tool()
def fb_list_posts(max_results: int = 10) -> list:
    """List recent posts on your Facebook Page."""
    _check_meta_env()
    result = _meta_get(f"{META_PAGE_ID}/posts", {
        "fields": "id,message,story,created_time,permalink_url,full_picture,likes.summary(true),comments.summary(true)",
        "limit":  max_results,
    })
    return result.get("data", [])


@mcp.tool()
def fb_create_post(message: str, link: str = None) -> dict:
    """
    Create a new post on your Facebook Page.
    message: the text content of the post.
    link: optional URL to attach to the post.
    """
    _check_meta_env()
    data = {"message": message}
    if link:
        data["link"] = link
    return _meta_post(f"{META_PAGE_ID}/feed", data)


@mcp.tool()
def fb_delete_post(post_id: str) -> dict:
    """Delete a post from your Facebook Page by its post ID."""
    _check_meta_env()
    return _meta_delete(post_id)


@mcp.tool()
def fb_get_post(post_id: str) -> dict:
    """Get details of a specific Facebook post including likes and comments."""
    _check_meta_env()
    return _meta_get(post_id, {
        "fields": "id,message,created_time,permalink_url,full_picture,likes.summary(true),comments.summary(true),shares"
    })


@mcp.tool()
def fb_list_comments(post_id: str, max_results: int = 20) -> list:
    """List comments on a Facebook post."""
    _check_meta_env()
    result = _meta_get(f"{post_id}/comments", {
        "fields": "id,message,from,created_time,like_count",
        "limit":  max_results,
    })
    return result.get("data", [])


@mcp.tool()
def fb_reply_to_comment(comment_id: str, message: str) -> dict:
    """Reply to a comment on a Facebook post."""
    _check_meta_env()
    return _meta_post(f"{comment_id}/comments", {"message": message})


@mcp.tool()
def fb_like_post(post_id: str) -> dict:
    """Like a Facebook post."""
    _check_meta_env()
    return _meta_post(f"{post_id}/likes")


@mcp.tool()
def fb_get_page_insights(metric: str = "page_impressions,page_engaged_users,page_fans", period: str = "day") -> dict:
    """
    Get analytics/insights for your Facebook Page.
    metric: comma-separated metrics e.g.
      'page_impressions'       — total reach
      'page_engaged_users'     — people who engaged
      'page_fans'              — total page likes
      'page_views_total'       — page views
      'page_post_engagements'  — post engagements
    period: 'day', 'week', 'month', 'lifetime'
    """
    _check_meta_env()
    return _meta_get(f"{META_PAGE_ID}/insights", {
        "metric": metric,
        "period": period,
    })


@mcp.tool()
def fb_send_message(recipient_id: str, message: str) -> dict:
    """
    Send a Messenger message from your Page to a user.
    recipient_id: the Facebook user ID of the recipient.
    Note: user must have messaged your Page first (24-hour messaging window rule).
    """
    _check_meta_env()
    return _meta_post(f"{META_PAGE_ID}/messages", {
        "recipient": f'{{"id":"{recipient_id}"}}',
        "message":   f'{{"text":"{message}"}}',
    })


@mcp.tool()
def fb_get_conversations() -> list:
    """Get recent Messenger conversations on your Facebook Page."""
    _check_meta_env()
    result = _meta_get(f"{META_PAGE_ID}/conversations", {
        "fields": "id,participants,updated_time,message_count,unread_count"
    })
    return result.get("data", [])


@mcp.tool()
def fb_get_conversation_messages(conversation_id: str, max_results: int = 20) -> list:
    """Get messages in a specific Messenger conversation."""
    _check_meta_env()
    result = _meta_get(f"{conversation_id}/messages", {
        "fields": "id,message,from,created_time",
        "limit":  max_results,
    })
    return result.get("data", [])


@mcp.tool()
def fb_create_scheduled_post(
    message: str, 
    scheduled_time: datetime | str | int,
    link: str = None
) -> dict:
    """
    Schedule a new post on your Facebook Page.
    
    message: the text content of the post.
    scheduled_time: when to publish (datetime, ISO string, or Unix timestamp).
    link: optional URL to attach to the post.
    
    Returns: post_id and scheduled_publish_time.
    """
    _check_meta_env()
    
    timestamp = _to_unix_timestamp(scheduled_time)
    if not _validate_schedule_time(timestamp):
        return {"error": "scheduled_time must be between now and 75 days in the future"}
    
    data = {
        "message": message,
        "published": False,
        "scheduled_publish_time": timestamp,
    }
    if link:
        data["link"] = link
        
    result = _meta_post(f"{META_PAGE_ID}/feed", data)
    
    if "id" in result:
        return {
            "success": True,
            "post_id": result["id"],
            "scheduled_publish_time": timestamp,
            "scheduled_datetime": datetime.fromtimestamp(timestamp).isoformat()
        }
    return {"error": "Failed to schedule post", "details": result}


@mcp.tool()
def fb_list_scheduled_posts(max_results: int = 10) -> list:
    """List scheduled (unpublished) posts on your Facebook Page."""
    _check_meta_env()
    result = _meta_get(f"{META_PAGE_ID}/posts", {
        "fields": "id,message,scheduled_publish_time,created_time,permalink_url",
        "filter": "scheduled",  # Only scheduled posts
        "limit": max_results,
    })
    return result.get("data", [])


@mcp.tool()
def fb_update_scheduled_post(
    post_id: str, 
    message: str = None, 
    scheduled_time: datetime | str | int = None,
    link: str = None
) -> dict:
    """
    Update a scheduled Facebook post.
    Only works for posts that haven't been published yet.
    """
    _check_meta_env()
    
    data = {}
    if message is not None:
        data["message"] = message
    if link is not None:
        data["link"] = link
    if scheduled_time is not None:
        timestamp = _to_unix_timestamp(scheduled_time)
        if not _validate_schedule_time(timestamp):
            return {"error": "scheduled_time must be between now and 75 days in the future"}
        data["scheduled_publish_time"] = timestamp
        
    if not data:
        return {"error": "No fields provided to update"}
        
    return _meta_post(post_id, data)  # POST to post_id updates it


@mcp.tool()
def fb_publish_now(post_id: str) -> dict:
    """
    Publish a scheduled Facebook post immediately.
    """
    _check_meta_env()
    return _meta_post(post_id, {
        "published": True
    })

@mcp.tool()
def fb_cancel_scheduled_post(post_id: str) -> dict:
    """
    Cancel/delete a scheduled Facebook post before it publishes.
    """
    _check_meta_env()
    return _meta_delete(post_id)


# ── INSTAGRAM ─────────────────────────────────────────────────────────────────

@mcp.tool()
def ig_get_profile() -> dict:
    """Get your Instagram Business account profile details."""
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    return _meta_get(INSTAGRAM_ACCOUNT_ID, {
        "fields": "id,name,username,biography,followers_count,follows_count,media_count,profile_picture_url,website"
    })


@mcp.tool()
def ig_list_posts(max_results: int = 10) -> list:
    """List recent posts on your Instagram account."""
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    result = _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "fields": "id,caption,media_type,media_url,permalink,thumbnail_url,timestamp,like_count,comments_count",
        "limit":  max_results,
    })
    return result.get("data", [])


@mcp.tool()
def ig_get_post(media_id: str) -> dict:
    """Get details of a specific Instagram post."""
    return _meta_get(media_id, {
        "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count"
    })


@mcp.tool()
def ig_create_photo_post(image_url: str, caption: str = "") -> dict:
    """
    Create a new Instagram photo post.
    image_url: publicly accessible URL of the image to post.
    caption: post caption text (can include hashtags).
    Note: image must be publicly accessible via HTTPS.
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")

    # Step 1: Create media container
    container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "image_url": image_url,
        "caption":   caption,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create media container", "details": container}

    # Step 2: Publish the container
    result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
        "creation_id": container_id,
    })
    return {"published": True, "media_id": result.get("id"), "container_id": container_id}


@mcp.tool()
def ig_create_video_post(video_url: str, caption: str = "") -> dict:
    """
    Create a new Instagram video/Reel post.
    video_url: publicly accessible URL of the video to post.
    caption: post caption text.
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")

    container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "video_url":  video_url,
        "caption":    caption,
        "media_type": "REELS",
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create video container", "details": container}

    result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
        "creation_id": container_id,
    })
    return {"published": True, "media_id": result.get("id"), "container_id": container_id}


@mcp.tool()
def ig_list_comments(media_id: str, max_results: int = 20) -> list:
    """List comments on an Instagram post."""
    result = _meta_get(f"{media_id}/comments", {
        "fields": "id,text,username,timestamp,like_count,replies",
        "limit":  max_results,
    })
    return result.get("data", [])


@mcp.tool()
def ig_reply_to_comment(comment_id: str, message: str) -> dict:
    """Reply to a comment on an Instagram post."""
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    return _meta_post(f"{comment_id}/replies", {"message": message})


@mcp.tool()
def ig_delete_comment(comment_id: str) -> dict:
    """Delete a comment on your Instagram post."""
    return _meta_delete(comment_id)


@mcp.tool()
def ig_get_insights(media_id: str) -> dict:
    """
    Get insights/analytics for a specific Instagram post.
    Returns impressions, reach, likes, comments, shares, saves.
    """
    return _meta_get(f"{media_id}/insights", {
        "metric": "impressions,reach,likes,comments,shares,saved,total_interactions"
    })


@mcp.tool()
def ig_get_account_insights(period: str = "day", days: int = 7) -> dict:
    """
    Get account-level Instagram insights.
    period: 'day', 'week', 'month'
    days: how many days of data to retrieve (max 30)
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    import time
    since = int(time.time()) - (days * 86400)
    return _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/insights", {
        "metric": "impressions,reach,profile_views,follower_count,accounts_engaged",
        "period": period,
        "since":  since,
    })


@mcp.tool()
def ig_get_mentions() -> list:
    """Get posts and comments where your Instagram account is mentioned."""
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    result = _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/tags", {
        "fields": "id,caption,media_type,permalink,timestamp"
    })
    return result.get("data", [])


@mcp.tool()
def ig_create_scheduled_photo_post(
    image_url: str, 
    caption: str, 
    scheduled_time: datetime | str | int
) -> dict:
    """
    Schedule a new Instagram photo post.
    
    image_url: publicly accessible HTTPS URL of the image.
    caption: post caption text.
    scheduled_time: when to publish (datetime, ISO string, or Unix timestamp).
    
    Note: Requires Instagram Business account connected to Facebook Page.
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    
    timestamp = _to_unix_timestamp(scheduled_time)
    if not _validate_schedule_time(timestamp):
        return {"error": "scheduled_time must be between now and 75 days in the future"}
    
    # Step 1: Create media container with scheduling params
    container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "image_url": image_url,
        "caption": caption,
        "published": False,
        "scheduled_publish_time": timestamp,
    })
    
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create media container", "details": container}
    
    # Step 2: Publish the container (this registers the schedule)
    result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
        "creation_id": container_id,
    })
    
    return {
        "success": True,
        "media_id": result.get("id"),
        "container_id": container_id,
        "scheduled_publish_time": timestamp,
        "scheduled_datetime": datetime.fromtimestamp(timestamp).isoformat()
    }


@mcp.tool()
def ig_create_scheduled_video_post(
    video_url: str, 
    caption: str, 
    scheduled_time: datetime | str | int,
    media_type: str = "REELS"  # or "IGTV", "FEED"
) -> dict:
    """
    Schedule a new Instagram video/Reel post.
    
    video_url: publicly accessible HTTPS URL of the video.
    caption: post caption text.
    scheduled_time: when to publish.
    media_type: "REELS" (default), "IGTV", or "FEED".
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
    
    timestamp = _to_unix_timestamp(scheduled_time)
    if not _validate_schedule_time(timestamp):
        return {"error": "scheduled_time must be between now and 75 days in the future"}
    
    container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "video_url": video_url,
        "caption": caption,
        "media_type": media_type,
        "published": False,
        "scheduled_publish_time": timestamp,
    })
    
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create video container", "details": container}
    
    result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
        "creation_id": container_id,
    })
    
    return {
        "success": True,
        "media_id": result.get("id"),
        "container_id": container_id,
        "scheduled_publish_time": timestamp,
        "scheduled_datetime": datetime.fromtimestamp(timestamp).isoformat()
    }


@mcp.tool()
def ig_list_scheduled_posts(max_results: int = 10) -> list:
    """
    List scheduled Instagram posts.
    Note: Instagram API doesn't have a direct 'scheduled' filter,
    so we fetch recent media and filter client-side by status.
    """
    if not INSTAGRAM_ACCOUNT_ID:
        raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
        
    result = _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/media", {
        "fields": "id,caption,media_type,timestamp,status_code,scheduled_publish_time",
        "limit": max_results,
    })
    
    posts = result.get("data", [])
    # Filter for scheduled posts (status_code=1 means scheduled)
    scheduled = [p for p in posts if p.get("status_code") == 1]
    return scheduled




@mcp.tool()
def ig_cancel_scheduled_post(media_id: str) -> dict:
    """
    Cancel/delete a scheduled Instagram post before it publishes.
    """
    return _meta_delete(media_id)
# ══════════════════════════════════════════════════════════════════════════════
# THREADS API
# ══════════════════════════════════════════════════════════════════════════════
# Setup:
#   1. Create a NEW Meta App with "Access the Threads API" use case
#   2. Add scopes: threads_basic, threads_content_publish,
#      threads_manage_replies, threads_read_replies, threads_manage_insights,
#      threads_manage_mentions, threads_keyword_search, threads_delete,
#      threads_location_tagging, threads_profile_discovery,
#      threads_share_to_instagram
#   3. Run threads_get_token.py to generate long-lived token
#   4. Set env variables (auto-set by threads_get_token.py):
#        THREAD_ACCESS_TOKEN=your_long_lived_token
#        THREAD_USER_ID=your_user_id
# ══════════════════════════════════════════════════════════════════════════════

import urllib.request
import urllib.parse
import json as _json

THREADS_BASE = "https://graph.threads.net/v1.0"


def _threads_token() -> str:
    t = os.environ.get("THREAD_ACCESS_TOKEN", "")
    if not t:
        raise ValueError("THREAD_ACCESS_TOKEN not set. Run threads_get_token.py first.")
    return t


def _threads_uid() -> str:
    uid = os.environ.get("THREAD_USER_ID", "")
    if not uid:
        raise ValueError("THREAD_USER_ID not set. Run threads_get_token.py first.")
    return uid


def _threads_get(endpoint: str, params: dict = None) -> dict:
    p = {"access_token": _threads_token()}
    if params:
        p.update(params)
    url = f"{THREADS_BASE}/{endpoint}?{urllib.parse.urlencode(p)}"
    with urllib.request.urlopen(url) as resp:
        return _json.loads(resp.read())


def _threads_post(endpoint: str, data: dict = None) -> dict:
    payload = {"access_token": _threads_token()}
    if data:
        payload.update(data)
    encoded = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(f"{THREADS_BASE}/{endpoint}", data=encoded, method="POST")
    with urllib.request.urlopen(req) as resp:
        return _json.loads(resp.read())


def _threads_delete(endpoint: str) -> dict:
    params = urllib.parse.urlencode({"access_token": _threads_token()})
    req = urllib.request.Request(f"{THREADS_BASE}/{endpoint}?{params}", method="DELETE")
    with urllib.request.urlopen(req) as resp:
        return _json.loads(resp.read())


def _fmt_thread(p: dict) -> dict:
    return {
        "post_id":    p.get("id", ""),
        "text":       p.get("text", ""),
        "media_type": p.get("media_type", ""),
        "timestamp":  p.get("timestamp", ""),
        "permalink":  p.get("permalink", ""),
        "username":   p.get("username", ""),
        "like_count": p.get("like_count", 0),
        "reply_count": p.get("reply_count", 0),
        "repost_count": p.get("repost_count", 0),
    }


# ── PROFILE ───────────────────────────────────────────────────────────────────

@mcp.tool()
def threads_get_profile() -> dict:
    """Get your Threads profile: username, name, bio, and profile picture."""
    uid    = _threads_uid()
    result = _threads_get(uid, {
        "fields": "id,username,name,threads_profile_picture_url,threads_biography"
    })
    return {
        "user_id":  result.get("id", ""),
        "username": result.get("username", ""),
        "name":     result.get("name", ""),
        "bio":      result.get("threads_biography", ""),
        "picture":  result.get("threads_profile_picture_url", ""),
    }


# ── PUBLISH ───────────────────────────────────────────────────────────────────

@mcp.tool()
def threads_post_text(text: str) -> dict:
    """
    Post a text-only thread to your Threads account.
    text: the content of your post (max 500 characters).
    """
    uid = _threads_uid()

    # Step 1: Create media container
    container = _threads_post(f"{uid}/threads", {
        "media_type": "TEXT",
        "text":       text,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create thread container", "detail": container}

    # Step 2: Publish container
    result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
    return {
        "published": True,
        "post_id":   result.get("id", ""),
        "text":      text,
    }


@mcp.tool()
def threads_post_image(image_url: str, text: str = "") -> dict:
    """
    Post an image thread.
    image_url: publicly accessible direct URL to image (jpg/png/gif/webp).
    text: optional caption (max 500 characters).
    """
    uid = _threads_uid()

    container = _threads_post(f"{uid}/threads", {
        "media_type": "IMAGE",
        "image_url":  image_url,
        "text":       text,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create image container", "detail": container}

    result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
    return {
        "published": True,
        "post_id":   result.get("id", ""),
        "text":      text,
        "image_url": image_url,
    }


@mcp.tool()
def threads_post_video(video_url: str, text: str = "") -> dict:
    """
    Post a video thread.
    video_url: publicly accessible direct URL to video (mp4).
    text: optional caption (max 500 characters).
    """
    uid = _threads_uid()

    container = _threads_post(f"{uid}/threads", {
        "media_type": "VIDEO",
        "video_url":  video_url,
        "text":       text,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create video container", "detail": container}

    result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
    return {
        "published": True,
        "post_id":   result.get("id", ""),
        "text":      text,
        "video_url": video_url,
    }


@mcp.tool()
def threads_post_carousel(items: list, text: str = "") -> dict:
    """
    Post a carousel (multiple images/videos) thread.
    items: list of dicts, each with 'type' ('IMAGE' or 'VIDEO') and 'url'.
      e.g. [{'type': 'IMAGE', 'url': 'https://...'}, {'type': 'IMAGE', 'url': 'https://...'}]
    text: optional caption for the carousel.
    Max 20 items per carousel.
    """
    uid = _threads_uid()

    # Step 1: Create individual item containers
    child_ids = []
    for item in items[:20]:
        media_type = item.get("type", "IMAGE").upper()
        url_key    = "video_url" if media_type == "VIDEO" else "image_url"
        child = _threads_post(f"{uid}/threads", {
            "media_type":    media_type,
            "is_carousel_item": True,
            url_key:         item["url"],
        })
        if "id" not in child:
            return {"error": f"Failed to create carousel item", "detail": child}
        child_ids.append(child["id"])

    # Step 2: Create carousel container
    container = _threads_post(f"{uid}/threads", {
        "media_type":   "CAROUSEL",
        "children":     ",".join(child_ids),
        "text":         text,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create carousel container", "detail": container}

    # Step 3: Publish
    result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
    return {
        "published":   True,
        "post_id":     result.get("id", ""),
        "text":        text,
        "item_count":  len(child_ids),
    }


# ── READ POSTS ────────────────────────────────────────────────────────────────

@mcp.tool()
def threads_list_my_posts(max_results: int = 10) -> list:
    """List your recent Threads posts with text, timestamp, likes and replies."""
    uid    = _threads_uid()
    result = _threads_get(f"{uid}/threads", {
        "fields":   "id,text,media_type,timestamp,permalink,like_count,reply_count,repost_count",
        "limit":    max_results,
    })
    return [_fmt_thread(p) for p in result.get("data", [])]


@mcp.tool()
def threads_get_post(post_id: str) -> dict:
    """Get full details of a specific post by its ID."""
    result = _threads_get(post_id, {
        "fields": "id,text,media_type,timestamp,permalink,like_count,reply_count,repost_count,username"
    })
    return _fmt_thread(result)


@mcp.tool()
def threads_get_replies(post_id: str, max_results: int = 20) -> list:
    """Get all replies to a specific post."""
    result = _threads_get(f"{post_id}/replies", {
        "fields": "id,text,timestamp,username,permalink,like_count",
        "limit":  max_results,
    })
    return [_fmt_thread(r) for r in result.get("data", [])]


@mcp.tool()
def threads_get_conversation(post_id: str) -> list:
    """
    Get the full conversation thread (post + all nested replies).
    Returns the entire reply tree for a post.
    """
    result = _threads_get(f"{post_id}/conversation", {
        "fields": "id,text,timestamp,username,permalink,like_count,reply_count",
    })
    return [_fmt_thread(r) for r in result.get("data", [])]


# ── REPLY & INTERACT ──────────────────────────────────────────────────────────

@mcp.tool()
def threads_reply(post_id: str, text: str) -> dict:
    """
    Reply to a thread post.
    post_id: the ID of the post to reply to.
    text: your reply text (max 500 characters).
    """
    uid = _threads_uid()

    container = _threads_post(f"{uid}/threads", {
        "media_type":      "TEXT",
        "text":            text,
        "reply_to_id":     post_id,
    })
    container_id = container.get("id")
    if not container_id:
        return {"error": "Failed to create reply container", "detail": container}

    result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
    return {
        "published":    True,
        "reply_id":     result.get("id", ""),
        "replied_to":   post_id,
        "text":         text,
    }


@mcp.tool()
def threads_delete_post(post_id: str) -> dict:
    """Permanently delete one of your Threads posts."""
    result = _threads_delete(post_id)
    return {
        "deleted": result.get("success", False),
        "post_id": post_id,
    }


@mcp.tool()
def threads_manage_reply(reply_id: str, action: str) -> dict:
    """
    Manage a reply on your post.
    action: 'hide' to hide the reply, 'unhide' to show it again.
    """
    result = _threads_post(f"{reply_id}/manage_reply", {
        "hide": "true" if action == "hide" else "false",
    })
    return {
        "reply_id": reply_id,
        "action":   action,
        "success":  result.get("success", False),
    }


# ── INSIGHTS ──────────────────────────────────────────────────────────────────

@mcp.tool()
def threads_get_post_insights(post_id: str) -> dict:
    """
    Get engagement metrics for a specific post:
    views, likes, replies, reposts, quotes.
    """
    result = _threads_get(f"{post_id}/insights", {
        "metric": "views,likes,replies,reposts,quotes",
    })
    insights = {}
    for item in result.get("data", []):
        insights[item["name"]] = item.get("values", [{}])[0].get("value", 0)
    return {"post_id": post_id, "insights": insights}


@mcp.tool()
def threads_get_account_insights(
    period: str = "day",
    since: str = None,
    until: str = None,
) -> dict:
    """
    Get account-level analytics.
    period: 'day', 'week', 'days_28', 'month', 'lifetime'
    since / until: optional date range 'YYYY-MM-DD'
    Metrics: views, likes, replies, reposts, quotes, followers_count.
    """
    uid    = _threads_uid()
    params = {
        "metric": "views,likes,replies,reposts,quotes,followers_count",
        "period": period,
    }
    if since:
        import time, datetime as _dtlib
        params["since"] = int(time.mktime(_dtlib.datetime.strptime(since, "%Y-%m-%d").timetuple()))
    if until:
        import time, datetime as _dtlib
        params["until"] = int(time.mktime(_dtlib.datetime.strptime(until, "%Y-%m-%d").timetuple()))

    result   = _threads_get(f"{uid}/threads_insights", params)
    insights = {}
    for item in result.get("data", []):
        insights[item["name"]] = item.get("values", [{}])[0].get("value", 0)
    return {"period": period, "insights": insights}


# ── SEARCH & MENTIONS ─────────────────────────────────────────────────────────

@mcp.tool()
def threads_search(keyword: str, max_results: int = 20) -> list:
    """
    Search public Threads posts by keyword.
    Returns matching posts with text, username, and timestamp.
    """
    result = _threads_get("threads", {
        "q":      keyword,
        "fields": "id,text,timestamp,username,permalink,like_count,reply_count",
        "limit":  max_results,
    })
    return [_fmt_thread(p) for p in result.get("data", [])]


@mcp.tool()
def threads_get_mentions(max_results: int = 20) -> list:
    """Get recent posts where you have been mentioned (@yourusername)."""
    uid    = _threads_uid()
    result = _threads_get(f"{uid}/threads", {
        "fields":   "id,text,timestamp,username,permalink,like_count",
        "limit":    max_results,
        "mentioned_user_id": uid,
    })
    return [_fmt_thread(p) for p in result.get("data", [])]



# ══════════════════════════════════════════════════════════════════════════════
# LINKEDIN
# ══════════════════════════════════════════════════════════════════════════════
# Auth: OAuth2 via linkedin_auth.py — generates tokens\linkedin_token.json
# Setup:
#   1. pip install requests python-dotenv
#   2. Set in .env: LINKEDIN_CLIENT_ID, LINKEDIN_PRIMARY_CLIENT_SECRET
#   3. Run linkedin_auth.py once → tokens\linkedin_token.json
# ══════════════════════════════════════════════════════════════════════════════
 
import json
import time
import requests as _requests
 
LINKEDIN_TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens", "linkedin_token.json")
LINKEDIN_V2         = "https://api.linkedin.com/v2"
LINKEDIN_USERINFO   = "https://api.linkedin.com/v2/userinfo"
LINKEDIN_UGC        = "https://api.linkedin.com/v2/ugcPosts"
 
 
def _get_linkedin_token() -> str:
    """Load access token, raise clearly if missing or expired."""
    if not os.path.exists(LINKEDIN_TOKEN_FILE):
        raise FileNotFoundError(
            "LinkedIn token not found. Run linkedin_auth.py first."
        )
    with open(LINKEDIN_TOKEN_FILE) as f:
        data = json.load(f)
    obtained_at = data.get("obtained_at", 0)
    expires_in  = data.get("expires_in", 0)
    if obtained_at and expires_in:
        elapsed = int(time.time()) - obtained_at
        if elapsed >= expires_in:
            raise ValueError(
                f"LinkedIn token expired. Run linkedin_auth.py again."
            )
    return data["access_token"]
 
 
def _li_headers() -> dict:
    return {
        "Authorization":               f"Bearer {_get_linkedin_token()}",
        "Content-Type":                "application/json",
        "X-Restli-Protocol-Version":   "2.0.0",
    }
 
 
def _li_person_urn() -> str:
    """Get the current user's LinkedIn person URN."""
    resp = _requests.get(LINKEDIN_USERINFO, headers=_li_headers())
    resp.raise_for_status()
    sub = resp.json().get("sub", "")
    return f"urn:li:person:{sub}"
 
 
# ── PROFILE ───────────────────────────────────────────────────────────────────
 
@mcp.tool()
def linkedin_get_profile() -> dict:
    """
    Get your own LinkedIn profile: name, email, picture, and LinkedIn ID.
    """
    resp = _requests.get(LINKEDIN_USERINFO, headers=_li_headers())
    resp.raise_for_status()
    d = resp.json()
    return {
        "linkedin_id": d.get("sub", ""),
        "name":        d.get("name", ""),
        "first_name":  d.get("given_name", ""),
        "last_name":   d.get("family_name", ""),
        "email":       d.get("email", ""),
        "picture_url": d.get("picture", ""),
    }
 
 
# ── POSTS ─────────────────────────────────────────────────────────────────────
 
@mcp.tool()
def linkedin_create_post(text: str, visibility: str = "PUBLIC") -> dict:
    """
    Create a text post on your LinkedIn profile.
    text: content of your post (line breaks supported).
    visibility: 'PUBLIC' (everyone) or 'CONNECTIONS' (connections only).
    """
    author = _li_person_urn()
    body   = {
        "author":         author,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary":    {"text": text},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        },
    }
    resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
    resp.raise_for_status()
    post_id = resp.headers.get("x-restli-id", "")
    return {
        "created":    True,
        "post_id":    post_id,
        "visibility": visibility,
        "text_preview": text[:120] + "..." if len(text) > 120 else text,
        "post_url":   f"https://www.linkedin.com/feed/update/{post_id}",
    }
 
 
@mcp.tool()
def linkedin_create_post_with_link(
    text: str,
    url: str,
    url_title: str = "",
    url_description: str = "",
    visibility: str = "PUBLIC",
) -> dict:
    """
    Create a LinkedIn post that includes a link/article preview.
    text: post caption.
    url: the article or webpage URL to share.
    url_title: title shown in the link preview card.
    url_description: description shown in the link preview card.
    """
    author = _li_person_urn()
    media  = {
        "status":      "READY",
        "originalUrl": url,
    }
    if url_title:       media["title"]       = {"text": url_title}
    if url_description: media["description"] = {"text": url_description}
 
    body = {
        "author":         author,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary":    {"text": text},
                "shareMediaCategory": "ARTICLE",
                "media":              [media],
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        },
    }
    resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
    resp.raise_for_status()
    post_id = resp.headers.get("x-restli-id", "")
    return {
        "created":      True,
        "post_id":      post_id,
        "url":          url,
        "text_preview": text[:120] + "..." if len(text) > 120 else text,
        "post_url":     f"https://www.linkedin.com/feed/update/{post_id}",
    }
 
 
@mcp.tool()
def linkedin_get_my_posts(count: int = 10) -> list:
    """
    Get your most recent LinkedIn posts.
    """
    author  = _li_person_urn()
    encoded = _requests.utils.quote(author, safe="")
    resp    = _requests.get(
        f"{LINKEDIN_V2}/ugcPosts",
        headers=_li_headers(),
        params={"q": "authors", "authors": f"List({author})", "count": count},
    )
    resp.raise_for_status()
    posts = []
    for p in resp.json().get("elements", []):
        content  = p.get("specificContent", {}).get("com.linkedin.ugc.ShareContent", {})
        text     = content.get("shareCommentary", {}).get("text", "")
        posts.append({
            "post_id":    p.get("id", ""),
            "text":       text[:200],
            "visibility": p.get("visibility", {}).get("com.linkedin.ugc.MemberNetworkVisibility", ""),
            "created_at": p.get("created", {}).get("time", ""),
            "post_url":   f"https://www.linkedin.com/feed/update/{p.get('id', '')}",
        })
    return posts
 
 
@mcp.tool()
def linkedin_delete_post(post_id: str) -> dict:
    """
    Delete one of your LinkedIn posts by its post ID.
    post_id: the ID returned by linkedin_create_post or linkedin_get_my_posts.
    """
    encoded = _requests.utils.quote(post_id, safe="")
    resp    = _requests.delete(
        f"{LINKEDIN_V2}/ugcPosts/{encoded}",
        headers=_li_headers(),
    )
    resp.raise_for_status()
    return {"deleted": True, "post_id": post_id}
 
 
# ── COMPANY PAGE ──────────────────────────────────────────────────────────────
 
@mcp.tool()
def linkedin_get_company_pages() -> list:
    """
    List all LinkedIn company pages you are an admin of.
    Returns company name, ID, and URN — needed for posting on behalf of a page.
    """
    resp = _requests.get(
        f"{LINKEDIN_V2}/organizationAcls",
        headers=_li_headers(),
        params={
            "q":          "roleAssignee",
            "role":       "ADMINISTRATOR",
            "projection": "(elements*(organization~(id,localizedName,vanityName)))",
        },
    )
    resp.raise_for_status()
    pages = []
    for el in resp.json().get("elements", []):
        org = el.get("organization~", {})
        pages.append({
            "company_id":  org.get("id", ""),
            "company_urn": f"urn:li:organization:{org.get('id', '')}",
            "name":        org.get("localizedName", ""),
            "vanity_name": org.get("vanityName", ""),
            "page_url":    f"https://www.linkedin.com/company/{org.get('vanityName', '')}",
        })
    return pages
 
 
@mcp.tool()
def linkedin_post_as_company(
    company_urn: str,
    text: str,
    visibility: str = "PUBLIC",
) -> dict:
    """
    Post on a LinkedIn company page you manage.
    company_urn: from linkedin_get_company_pages() e.g. 'urn:li:organization:12345'
    """
    body = {
        "author":         company_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary":    {"text": text},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        },
    }
    resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
    resp.raise_for_status()
    post_id = resp.headers.get("x-restli-id", "")
    return {
        "created":      True,
        "post_id":      post_id,
        "company_urn":  company_urn,
        "text_preview": text[:120] + "..." if len(text) > 120 else text,
        "post_url":     f"https://www.linkedin.com/feed/update/{post_id}",
    }
 
 
# ── ENGAGEMENT ────────────────────────────────────────────────────────────────
 
@mcp.tool()
def linkedin_get_post_stats(post_id: str) -> dict:
    """
    Get like count and comment count for one of your posts.
    post_id: from linkedin_create_post or linkedin_get_my_posts.
    """
    encoded = _requests.utils.quote(post_id, safe="")
    resp    = _requests.get(
        f"{LINKEDIN_V2}/socialActions/{encoded}",
        headers=_li_headers(),
    )
    resp.raise_for_status()
    d = resp.json()
    return {
        "post_id":       post_id,
        "like_count":    d.get("likesSummary",    {}).get("totalLikes",                0),
        "comment_count": d.get("commentsSummary", {}).get("totalFirstLevelComments",   0),
        "liked_by_me":   d.get("likesSummary",    {}).get("likedByCurrentUser",        False),
    }
 



# # ══════════════════════════════════════════════════════════════════════════════
 
# # ══════════════════════════════════════════════════════════════════════════════
# # INTERNET BROWSING — Tavily
# # ══════════════════════════════════════════════════════════════════════════════
# # Setup:
# #   1. pip install tavily-python
# #   2. Get API key from https://app.tavily.com
# #   3. Add to .env: TAVILY_API_KEY=tvly-...
# # ══════════════════════════════════════════════════════════════════════════════
 
def get_tavily():
    """Return a Tavily client using the API key from .env."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    from tavily import TavilyClient
    key = os.environ.get("TAVILY_API_KEY", "")
    if not key:
        raise ValueError(
            "TAVILY_API_KEY not set. "
            "Get your key at https://app.tavily.com and add it to .env"
        )
    return TavilyClient(api_key=key)
 
 
# ── WEB SEARCH ────────────────────────────────────────────────────────────────
 
@mcp.tool()
def web_search(query: str, max_results: int = 5, include_answer: bool = True) -> dict:
    """
    Search the web for any topic or question.
    Returns an AI-generated answer plus source links with content snippets.
    query: what to search e.g. 'best Python frameworks 2025'
    max_results: number of sources to return (1-10)
    include_answer: if True, returns a direct AI answer on top of sources
    """
    client = get_tavily()
    resp   = client.search(
        query=query,
        max_results=max_results,
        include_answer=include_answer,
        include_raw_content=False,
    )
    return {
        "query":        query,
        "answer":       resp.get("answer", ""),
        "sources": [
            {
                "title":   r.get("title", ""),
                "url":     r.get("url", ""),
                "snippet": r.get("content", ""),
                "score":   round(r.get("score", 0), 3),
            }
            for r in resp.get("results", [])
        ],
        "result_count": len(resp.get("results", [])),
    }
 
 
@mcp.tool()
def web_search_detailed(query: str, max_results: int = 5) -> dict:
    """
    Deep web search that returns full page content from each result (not just snippets).
    Best for research tasks where you need complete information from sources.
    query: e.g. 'how to structure a SaaS pricing page'
    """
    client = get_tavily()
    resp   = client.search(
        query=query,
        max_results=max_results,
        include_answer=True,
        include_raw_content=True,
        search_depth="advanced",
    )
    return {
        "query":  query,
        "answer": resp.get("answer", ""),
        "sources": [
            {
                "title":        r.get("title", ""),
                "url":          r.get("url", ""),
                "snippet":      r.get("content", ""),
                "full_content": (r.get("raw_content") or "")[:3000],
                "score":        round(r.get("score", 0), 3),
            }
            for r in resp.get("results", [])
        ],
        "result_count": len(resp.get("results", [])),
    }
 
 
# ── NEWS SEARCH ───────────────────────────────────────────────────────────────
 
@mcp.tool()
def web_search_news(query: str, max_results: int = 5, days: int = 7) -> dict:
    """
    Search for recent news articles on a topic.
    query: topic to search e.g. 'AI startups Pakistan'
    max_results: number of articles to return
    days: only return news from the last N days (default 7)
    """
    client = get_tavily()
    resp   = client.search(
        query=query,
        max_results=max_results,
        include_answer=True,
        topic="news",
        days=days,
    )
    return {
        "query":         query,
        "answer":        resp.get("answer", ""),
        "articles": [
            {
                "title":     r.get("title", ""),
                "url":       r.get("url", ""),
                "summary":   r.get("content", ""),
                "published": r.get("published_date", ""),
                "score":     round(r.get("score", 0), 3),
            }
            for r in resp.get("results", [])
        ],
        "article_count": len(resp.get("results", [])),
        "days_searched": days,
    }
 
 
# ── EXTRACT URL CONTENT ───────────────────────────────────────────────────────
 
@mcp.tool()
def web_extract_url(url: str) -> dict:
    """
    Extract the full readable content from a specific URL.
    Useful for reading articles, blog posts, documentation, or any webpage.
    url: full URL e.g. 'https://example.com/article'
    """
    client  = get_tavily()
    resp    = client.extract(urls=[url])
    results = resp.get("results", [])
    if not results:
        failed = resp.get("failed_results", [])
        return {
            "url":     url,
            "success": False,
            "error":   failed[0].get("error", "No content returned") if failed else "Unknown error",
        }
    r       = results[0]
    content = r.get("raw_content", "")
    return {
        "url":            url,
        "success":        True,
        "title":          r.get("title", ""),
        "content":        content[:8000],
        "content_length": len(content),
        "truncated":      len(content) > 8000,
    }
 
 
@mcp.tool()
def web_extract_multiple_urls(urls: list) -> list:
    """
    Extract readable content from multiple URLs at once (max 5).
    urls: list of full URLs e.g. ['https://site1.com', 'https://site2.com']
    """
    client      = get_tavily()
    urls        = urls[:5]
    resp        = client.extract(urls=urls)
    success_map = {r["url"]: r for r in resp.get("results", [])}
    failed_map  = {r["url"]: r for r in resp.get("failed_results", [])}
    output      = []
    for url in urls:
        if url in success_map:
            r       = success_map[url]
            content = r.get("raw_content", "")
            output.append({
                "url":       url,
                "success":   True,
                "title":     r.get("title", ""),
                "content":   content[:5000],
                "truncated": len(content) > 5000,
            })
        else:
            output.append({
                "url":     url,
                "success": False,
                "error":   failed_map.get(url, {}).get("error", "Failed to extract"),
            })
    return output
 
 
# ── RESEARCH ──────────────────────────────────────────────────────────────────
 
@mcp.tool()
def web_research_topic(topic: str, max_sources: int = 5) -> dict:
    """
    Research a topic in depth — searches the web, reads top sources,
    and returns a comprehensive summary with citations.
    Best for: market research, competitor analysis, learning about a subject.
    topic: e.g. 'SaaS pricing strategies for startups 2025'
    max_sources: how many sources to pull from (3-7 recommended)
    """
    client = get_tavily()
    resp   = client.search(
        query=topic,
        max_results=max_sources,
        include_answer=True,
        include_raw_content=True,
        search_depth="advanced",
    )
    sources      = []
    full_content = ""
    for i, r in enumerate(resp.get("results", []), 1):
        content = (r.get("raw_content") or r.get("content", ""))[:2000]
        full_content += f"\n\nSource {i} — {r.get('title', '')}:\n{content}"
        sources.append({
            "index":   i,
            "title":   r.get("title", ""),
            "url":     r.get("url", ""),
            "snippet": r.get("content", ""),
        })
    return {
        "topic":        topic,
        "summary":      resp.get("answer", ""),
        "sources":      sources,
        "source_count": len(sources),
        "full_content": full_content.strip(),
    }



# ══════════════════════════════════════════════════════════════════════════════
# IMAGE GENERATION
# ══════════════════════════════════════════════════════════════════════════════
# Setup:
#   pip install google-genai openai pillow
#   .env: GOOGLE_API_KEY=AIza...   OPENAI_API_KEY=sk-...
# ══════════════════════════════════════════════════════════════════════════════
 
# import base64
# import uuid
# from pathlib import Path
 
# IMG_OUTPUT_DIR = "generated_images"
 
 
# def _ensure_img_dir():
#     Path(IMG_OUTPUT_DIR).mkdir(exist_ok=True)
 
 
# def _save_image_bytes(data: bytes, ext: str = "png") -> str:
#     """Save raw image bytes to disk, return the file path."""
#     _ensure_img_dir()
#     filename = f"{IMG_OUTPUT_DIR}/{uuid.uuid4().hex}.{ext}"
#     Path(filename).write_bytes(data)
#     return filename
 
 
# # ── NANO BANANA (Gemini Image Generation) ────────────────────────────────────
 
# def get_gemini_client():
#     try:
#         from dotenv import load_dotenv
#         load_dotenv()
#     except ImportError:
#         pass
#     from google import genai
#     key = os.environ.get("GOOGLE_API_KEY", "")
#     if not key:
#         raise ValueError("GOOGLE_API_KEY not set in .env")
#     return genai.Client(api_key=key)
 
 
# @mcp.tool()
# def nanobana_generate_image(
#     prompt: str,
#     output_file: str = None,
# ) -> dict:
#     """
#     Generate an image using Nano Banana (Gemini 2.0 Flash) — free tier available.
#     Uses Gemini's native multimodal image generation.
#     prompt: describe the image you want e.g. 'a futuristic city at sunset, cinematic'
#     output_file: optional filename e.g. 'my_image.png' — saved to generated_images/
#     """
#     from google import genai
#     from google.genai import types
 
#     client   = get_gemini_client()
#     response = client.models.generate_content(
#         model="gemini-2.0-flash-exp",
#         contents=prompt,
#         config=types.GenerateContentConfig(
#             response_modalities=["Text", "Image"]
#         ),
#     )
 
#     saved_files = []
#     description = ""
 
#     for part in response.candidates[0].content.parts:
#         if part.text:
#             description = part.text
#         elif part.inline_data:
#             ext      = part.inline_data.mime_type.split("/")[-1]
#             filename = output_file or f"{uuid.uuid4().hex}.{ext}"
#             filepath = f"{IMG_OUTPUT_DIR}/{filename}"
#             _ensure_img_dir()
#             Path(filepath).write_bytes(part.inline_data.data)
#             saved_files.append(filepath)
 
#     return {
#         "platform":    "Nano Banana (Gemini 2.0 Flash)",
#         "prompt":      prompt,
#         "files":       saved_files,
#         "description": description,
#         "count":       len(saved_files),
#     }
 
 
# @mcp.tool()
# def nanobana_generate_imagen(
#     prompt: str,
#     number_of_images: int = 1,
#     aspect_ratio: str = "1:1",
#     negative_prompt: str = "",
# ) -> dict:
#     """
#     Generate high-quality images using Google Imagen 3 via Nano Banana.
#     Higher quality than gemini-2.0-flash but costs ~$0.03/image (no free tier).
#     prompt: describe the image e.g. 'portrait of a CEO in a modern office, professional'
#     number_of_images: 1-4
#     aspect_ratio: '1:1', '16:9', '9:16', '4:3', '3:4'
#     negative_prompt: what to exclude e.g. 'blurry, low quality, text'
#     """
#     from google import genai
#     from google.genai import types
 
#     client   = get_gemini_client()
#     config   = types.GenerateImagesConfig(
#         number_of_images=min(number_of_images, 4),
#         aspect_ratio=aspect_ratio,
#         output_mime_type="image/jpeg",
#     )
#     if negative_prompt:
#         config.negative_prompt = negative_prompt
 
#     response = client.models.generate_images(
#         model="imagen-3.0-generate-002",
#         prompt=prompt,
#         config=config,
#     )
 
#     saved_files = []
#     for img in response.generated_images:
#         filepath = _save_image_bytes(img.image.image_bytes, "jpg")
#         saved_files.append(filepath)
 
#     return {
#         "platform":    "Nano Banana (Imagen 3)",
#         "prompt":      prompt,
#         "aspect_ratio": aspect_ratio,
#         "files":       saved_files,
#         "count":       len(saved_files),
#     }
 
 
# @mcp.tool()
# def nanobana_edit_image(
#     image_path: str,
#     instruction: str,
# ) -> dict:
#     """
#     Edit an existing image using Nano Banana (Gemini 2.0 Flash).
#     image_path: path to the source image file e.g. 'generated_images/abc.png'
#     instruction: what to change e.g. 'replace the background with a beach sunset'
#     """
#     from google import genai
#     from google.genai import types
 
#     client    = get_gemini_client()
#     img_bytes = Path(image_path).read_bytes()
#     ext       = Path(image_path).suffix.lstrip(".")
#     mime      = f"image/{ext}" if ext in ("png", "jpg", "jpeg", "webp") else "image/png"
 
#     response = client.models.generate_content(
#         model="gemini-2.0-flash-exp",
#         contents=[
#             instruction,
#             types.Part.from_bytes(data=img_bytes, mime_type=mime),
#         ],
#         config=types.GenerateContentConfig(
#             response_modalities=["Text", "Image"]
#         ),
#     )
 
#     saved_files = []
#     description = ""
#     for part in response.candidates[0].content.parts:
#         if part.text:
#             description = part.text
#         elif part.inline_data:
#             ext2     = part.inline_data.mime_type.split("/")[-1]
#             filepath = _save_image_bytes(part.inline_data.data, ext2)
#             saved_files.append(filepath)
 
#     return {
#         "platform":    "Nano Banana (Gemini 2.0 Flash Edit)",
#         "source":      image_path,
#         "instruction": instruction,
#         "files":       saved_files,
#         "description": description,
#         "count":       len(saved_files),
#     }
 
 
# # ── OPENAI DALL-E 3 ───────────────────────────────────────────────────────────
 
# def get_openai_client():
#     try:
#         from dotenv import load_dotenv
#         load_dotenv()
#     except ImportError:
#         pass
#     from openai import OpenAI
#     key = os.environ.get("OPENAI_API_KEY", "")
#     if not key:
#         raise ValueError("OPENAI_API_KEY not set in .env")
#     return OpenAI(api_key=key)
 
 
# @mcp.tool()
# def openai_generate_image(
#     prompt: str,
#     size: str = "1024x1024",
#     quality: str = "standard",
#     style: str = "vivid",
#     n: int = 1,
# ) -> dict:
#     """
#     Generate an image using OpenAI DALL-E 3.
#     prompt: describe the image e.g. 'a minimalist logo for a tech startup, flat design'
#     size: '1024x1024', '1792x1024' (landscape), '1024x1792' (portrait)
#     quality: 'standard' (faster, cheaper) or 'hd' (more detail, costs more)
#     style: 'vivid' (hyper-real, dramatic) or 'natural' (more realistic, subtle)
#     n: number of images — DALL-E 3 only supports n=1
#     """
#     import urllib.request
 
#     client   = get_openai_client()
#     response = client.images.generate(
#         model="dall-e-3",
#         prompt=prompt,
#         size=size,
#         quality=quality,
#         style=style,
#         n=1,
#         response_format="b64_json",
#     )
 
#     saved_files = []
#     revised_prompts = []
 
#     for img in response.data:
#         revised_prompts.append(img.revised_prompt or prompt)
#         if img.b64_json:
#             data     = base64.b64decode(img.b64_json)
#             filepath = _save_image_bytes(data, "png")
#             saved_files.append(filepath)
 
#     return {
#         "platform":        "OpenAI DALL-E 3",
#         "prompt":          prompt,
#         "revised_prompts": revised_prompts,
#         "size":            size,
#         "quality":         quality,
#         "style":           style,
#         "files":           saved_files,
#         "count":           len(saved_files),
#     }
 
 
# @mcp.tool()
# def openai_edit_image(
#     image_path: str,
#     prompt: str,
#     mask_path: str = None,
#     size: str = "1024x1024",
# ) -> dict:
#     """
#     Edit an image using OpenAI DALL-E 2 inpainting.
#     image_path: path to PNG image (must be square, max 4MB)
#     prompt: describe what you want in the edited area
#     mask_path: optional PNG with transparent areas showing where to edit
#     size: '256x256', '512x512', or '1024x1024'
#     """
#     client = get_openai_client()
 
#     with open(image_path, "rb") as img_f:
#         kwargs = {
#             "image":  img_f,
#             "prompt": prompt,
#             "size":   size,
#             "response_format": "b64_json",
#             "n": 1,
#         }
#         if mask_path:
#             with open(mask_path, "rb") as mask_f:
#                 kwargs["mask"] = mask_f
#                 response = client.images.edit(**kwargs)
#         else:
#             response = client.images.edit(**kwargs)
 
#     saved_files = []
#     for img in response.data:
#         if img.b64_json:
#             data     = base64.b64decode(img.b64_json)
#             filepath = _save_image_bytes(data, "png")
#             saved_files.append(filepath)
 
#     return {
#         "platform": "OpenAI DALL-E 2 Edit",
#         "source":   image_path,
#         "prompt":   prompt,
#         "size":     size,
#         "files":    saved_files,
#         "count":    len(saved_files),
#     }
 
 
# @mcp.tool()
# def openai_variate_image(
#     image_path: str,
#     n: int = 2,
#     size: str = "1024x1024",
# ) -> dict:
#     """
#     Generate variations of an existing image using OpenAI DALL-E 2.
#     image_path: path to a square PNG image (max 4MB)
#     n: number of variations to generate (1-4)
#     size: '256x256', '512x512', or '1024x1024'
#     """
#     client = get_openai_client()
#     with open(image_path, "rb") as img_f:
#         response = client.images.create_variation(
#             image=img_f,
#             n=min(n, 4),
#             size=size,
#             response_format="b64_json",
#         )
 
#     saved_files = []
#     for img in response.data:
#         if img.b64_json:
#             data     = base64.b64decode(img.b64_json)
#             filepath = _save_image_bytes(data, "png")
#             saved_files.append(filepath)
 
#     return {
#         "platform": "OpenAI DALL-E 2 Variations",
#         "source":   image_path,
#         "files":    saved_files,
#         "count":    len(saved_files),
#     }
 
 
# @mcp.tool()
# def image_list_generated(platform: str = "all") -> list:
#     """
#     List all previously generated images saved locally.
#     platform: 'all' to show everything, or filter by name in filename.
#     """
#     _ensure_img_dir()
#     files = sorted(Path(IMG_OUTPUT_DIR).glob("*.*"), key=lambda f: f.stat().st_mtime, reverse=True)
#     return [
#         {
#             "filename": f.name,
#             "path":     str(f),
#             "size_kb":  round(f.stat().st_size / 1024, 1),
#             "modified": f.stat().st_mtime,
#         }
#         for f in files
#         if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
#     ]



# ══════════════════════════════════════════════════════════════════════════════
# SCHEDULING MODULE — Add this to your server.py
# ══════════════════════════════════════════════════════════════════════════════
#
# STRATEGY:
#   Facebook  → Native Graph API scheduling (published=false + scheduled_publish_time)
#   Instagram → APScheduler background job (Meta has no native schedule param)
#   LinkedIn  → APScheduler background job
#   Threads   → APScheduler background job
#
# SETUP:
#   pip install apscheduler
#
# HOW IT WORKS:
#   - A JSON file (scheduled_posts.json) acts as a persistent job store.
#   - On server start, APScheduler is initialised and all pending jobs are reloaded.
#   - Each schedule_* tool writes a record to the JSON store and registers a job.
#   - When the scheduled time arrives, the job calls the matching publish function
#     and marks the record as "published" or "failed".
#
# USAGE (paste the whole block into server.py, after your existing imports):
# ══════════════════════════════════════════════════════════════════════════════

import json
import time
import threading
import datetime as _dt
from pathlib import Path

# ── APScheduler (lazy import so server still starts if not installed) ─────────
_scheduler = None
_scheduler_lock = threading.Lock()
SCHEDULE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scheduled_posts.json")


def _load_schedule() -> list:
    """Load all scheduled posts from the JSON store."""
    if not os.path.exists(SCHEDULE_FILE):
        return []
    try:
        with open(SCHEDULE_FILE) as f:
            return json.load(f)
    except Exception:
        return []


def _save_schedule(records: list) -> None:
    """Persist the schedule store to disk."""
    with open(SCHEDULE_FILE, "w") as f:
        json.dump(records, f, indent=2, default=str)


def _upsert_record(record: dict) -> None:
    """Insert or update a record in the JSON store by job_id."""
    records = _load_schedule()
    existing = next((r for r in records if r["job_id"] == record["job_id"]), None)
    if existing:
        existing.update(record)
    else:
        records.append(record)
    _save_schedule(records)


def _mark_record(job_id: str, status: str, error: str = "") -> None:
    """Update a record's status after execution."""
    records = _load_schedule()
    for r in records:
        if r["job_id"] == job_id:
            r["status"] = status
            r["executed_at"] = _dt.datetime.utcnow().isoformat()
            if error:
                r["error"] = error
    _save_schedule(records)


def _get_scheduler():
    """Return (and lazily initialise) the APScheduler instance."""
    global _scheduler
    with _scheduler_lock:
        if _scheduler is None:
            try:
                from apscheduler.schedulers.background import BackgroundScheduler
                _scheduler = BackgroundScheduler()
                _scheduler.start()
                _reload_pending_jobs()
            except ImportError:
                raise ImportError(
                    "APScheduler is required for scheduling.\n"
                    "Install it with:  pip install apscheduler"
                )
    return _scheduler


def _reload_pending_jobs() -> None:
    """On startup, re-register any pending jobs that haven't fired yet."""
    records = _load_schedule()
    now_ts = time.time()
    for r in records:
        if r.get("status") != "pending":
            continue
        fire_ts = r.get("scheduled_unix", 0)
        if fire_ts <= now_ts:
            # Overdue — run immediately
            _dispatch_job(r["job_id"], r["platform"], r["payload"])
        else:
            fire_dt = _dt.datetime.utcfromtimestamp(fire_ts)
            _schedule_apscheduler_job(r["job_id"], r["platform"], r["payload"], fire_dt)


def _schedule_apscheduler_job(job_id: str, platform: str, payload: dict, fire_at: _dt.datetime) -> None:
    """Register a one-shot APScheduler job."""
    scheduler = _get_scheduler()
    scheduler.add_job(
        func=_dispatch_job,
        trigger="date",
        run_date=fire_at,
        args=[job_id, platform, payload],
        id=job_id,
        replace_existing=True,
        misfire_grace_time=300,  # fire up to 5 min late if server was down
    )


def _dispatch_job(job_id: str, platform: str, payload: dict) -> None:
    """Called by APScheduler at the scheduled time — publishes the post."""
    try:
        if platform == "instagram":
            _publish_ig(payload)
        elif platform == "linkedin":
            _publish_li(payload)
        elif platform == "threads":
            _publish_threads(payload)
        # Facebook uses native scheduling — no dispatch needed
        _mark_record(job_id, "published")
    except Exception as exc:
        _mark_record(job_id, "failed", error=str(exc))


# ── Platform publish helpers (called by the dispatcher) ───────────────────────

def _publish_ig(payload: dict) -> None:
    media_type = payload.get("media_type", "IMAGE")
    uid = INSTAGRAM_ACCOUNT_ID
    if not uid:
        raise ValueError("INSTAGRAM_ACCOUNT_ID not set.")
    data = {"caption": payload.get("caption", "")}
    if media_type == "IMAGE":
        data["image_url"] = payload["image_url"]
    elif media_type == "VIDEO":
        data["video_url"] = payload["video_url"]
        data["media_type"] = "REELS"
    container = _meta_post(f"{uid}/media", data)
    cid = container.get("id")
    if not cid:
        raise RuntimeError(f"IG container creation failed: {container}")
    result = _meta_post(f"{uid}/media_publish", {"creation_id": cid})
    if not result.get("id"):
        raise RuntimeError(f"IG publish failed: {result}")


def _publish_li(payload: dict) -> None:
    author = _li_person_urn()
    body = {
        "author": payload.get("company_urn") or author,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": payload["text"]},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": payload.get("visibility", "PUBLIC")
        },
    }
    resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
    resp.raise_for_status()


def _publish_threads(payload: dict) -> None:
    uid = _threads_uid()
    data = {"media_type": "TEXT", "text": payload["text"]}
    if payload.get("reply_to_id"):
        data["reply_to_id"] = payload["reply_to_id"]
    container = _threads_post(f"{uid}/threads", data)
    cid = container.get("id")
    if not cid:
        raise RuntimeError(f"Threads container failed: {container}")
    result = _threads_post(f"{uid}/threads_publish", {"creation_id": cid})
    if not result.get("id"):
        raise RuntimeError(f"Threads publish failed: {result}")


# ── Shared helpers ─────────────────────────────────────────────────────────────

def _parse_schedule_time(scheduled_time: str) -> tuple[float, _dt.datetime]:
    """
    Accept either:
      - ISO 8601 string:   "2025-08-01T14:30:00"  or  "2025-08-01T14:30:00Z"
      - Unix timestamp:    "1753955400"
    Returns (unix_ts, datetime_utc).
    Must be at least 10 minutes in the future.
    """
    try:
        ts = float(scheduled_time)
        dt_utc = _dt.datetime.utcfromtimestamp(ts)
    except ValueError:
        s = scheduled_time.replace("Z", "+00:00")
        try:
            dt = _dt.datetime.fromisoformat(s)
        except Exception:
            raise ValueError(
                f"Cannot parse scheduled_time '{scheduled_time}'. "
                "Use ISO 8601 (e.g. '2025-08-01T14:30:00Z') or a Unix timestamp."
            )
        dt_utc = dt.astimezone(_dt.timezone.utc).replace(tzinfo=None)
        ts = dt_utc.timestamp()

    min_ts = time.time() + 600  # 10 minutes minimum
    if ts < min_ts:
        raise ValueError(
            "scheduled_time must be at least 10 minutes in the future."
        )
    return ts, dt_utc


def _new_job_id(platform: str) -> str:
    import uuid
    return f"{platform}_{uuid.uuid4().hex[:12]}"


# ══════════════════════════════════════════════════════════════════════════════
# MCP TOOLS — SCHEDULING
# ══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def fb_schedule_post(
    message: str,
    scheduled_time: str,
    link: str = "",
) -> dict:
    """
    Schedule a Facebook Page post using the native Graph API scheduler.

    scheduled_time: ISO 8601 string or Unix timestamp (UTC).
      e.g. "2025-08-01T09:00:00Z"  or  "1753948800"
      Must be at least 10 minutes and at most 6 months in the future.
    message: the text content of the post.
    link: optional URL to attach.

    Returns the Facebook post ID and scheduled time.
    Note: Facebook handles the actual scheduling — no background process needed.
    """
    _check_meta_env()
    unix_ts, dt_utc = _parse_schedule_time(scheduled_time)

    data = {
        "message":                message,
        "published":              "false",
        "scheduled_publish_time": int(unix_ts),
    }
    if link:
        data["link"] = link

    result = _meta_post(f"{META_PAGE_ID}/feed", data)
    post_id = result.get("id", "")
    if not post_id:
        return {"error": "Facebook scheduling failed", "details": result}

    return {
        "scheduled":          True,
        "platform":           "facebook",
        "post_id":            post_id,
        "scheduled_time_utc": dt_utc.isoformat() + "Z",
        "message_preview":    message[:120] + "..." if len(message) > 120 else message,
        "note":               "Stored natively in Facebook — visible in Page Publishing Tools.",
    }


@mcp.tool()
def fb_list_scheduled_posts(max_results: int = 10) -> list:
    """
    List all scheduled (unpublished) posts on your Facebook Page.
    """
    _check_meta_env()
    result = _meta_get(f"{META_PAGE_ID}/scheduled_posts", {
        "fields": "id,message,scheduled_publish_time,created_time,permalink_url",
        "limit": max_results,
    })
    posts = result.get("data", [])
    output = []
    for p in posts:
        raw_ts = p.get("scheduled_publish_time")
        scheduled_str = (
            _dt.datetime.utcfromtimestamp(raw_ts).isoformat() + "Z"
            if raw_ts else ""
        )
        output.append({
            "post_id":            p.get("id", ""),
            "message":            p.get("message", ""),
            "scheduled_time_utc": scheduled_str,
            "created_time":       p.get("created_time", ""),
            "permalink":          p.get("permalink_url", ""),
        })
    return output


@mcp.tool()
def fb_cancel_scheduled_post(post_id: str) -> dict:
    """
    Cancel (delete) a scheduled Facebook Page post by its post ID.
    Get post IDs from fb_list_scheduled_posts.
    """
    _check_meta_env()
    result = _meta_delete(post_id)
    return {
        "cancelled": result.get("success", False),
        "post_id":   post_id,
        "platform":  "facebook",
    }


@mcp.tool()
def ig_schedule_photo_post(
    image_url: str,
    scheduled_time: str,
    caption: str = "",
) -> dict:
    """
    Schedule an Instagram photo post.

    image_url: publicly accessible URL of the image.
    scheduled_time: ISO 8601 string or Unix timestamp (UTC).
      e.g. "2025-08-01T09:00:00Z"  or  "1753948800"
      Must be at least 10 minutes in the future.
    caption: post caption (hashtags supported).

    Uses an in-process APScheduler job (requires: pip install apscheduler).
    The server must stay running until the post fires.
    """
    unix_ts, dt_utc = _parse_schedule_time(scheduled_time)
    job_id = _new_job_id("instagram")
    payload = {
        "media_type": "IMAGE",
        "image_url":  image_url,
        "caption":    caption,
    }
    record = {
        "job_id":          job_id,
        "platform":        "instagram",
        "type":            "photo",
        "payload":         payload,
        "scheduled_unix":  unix_ts,
        "scheduled_utc":   dt_utc.isoformat() + "Z",
        "status":          "pending",
        "created_at":      _dt.datetime.utcnow().isoformat(),
    }
    _upsert_record(record)
    _schedule_apscheduler_job(job_id, "instagram", payload, dt_utc)
    return {
        "scheduled":          True,
        "platform":           "instagram",
        "job_id":             job_id,
        "scheduled_time_utc": dt_utc.isoformat() + "Z",
        "image_url":          image_url,
        "caption_preview":    caption[:80] + "..." if len(caption) > 80 else caption,
    }


@mcp.tool()
def ig_schedule_video_post(
    video_url: str,
    scheduled_time: str,
    caption: str = "",
) -> dict:
    """
    Schedule an Instagram Reel/video post.

    video_url: publicly accessible URL of the video (mp4).
    scheduled_time: ISO 8601 string or Unix timestamp (UTC).
    caption: post caption.
    """
    unix_ts, dt_utc = _parse_schedule_time(scheduled_time)
    job_id = _new_job_id("instagram")
    payload = {
        "media_type": "VIDEO",
        "video_url":  video_url,
        "caption":    caption,
    }
    record = {
        "job_id":         job_id,
        "platform":       "instagram",
        "type":           "video",
        "payload":        payload,
        "scheduled_unix": unix_ts,
        "scheduled_utc":  dt_utc.isoformat() + "Z",
        "status":         "pending",
        "created_at":     _dt.datetime.utcnow().isoformat(),
    }
    _upsert_record(record)
    _schedule_apscheduler_job(job_id, "instagram", payload, dt_utc)
    return {
        "scheduled":          True,
        "platform":           "instagram",
        "job_id":             job_id,
        "scheduled_time_utc": dt_utc.isoformat() + "Z",
        "video_url":          video_url,
        "caption_preview":    caption[:80] + "..." if len(caption) > 80 else caption,
    }


@mcp.tool()
def linkedin_schedule_post(
    text: str,
    scheduled_time: str,
    visibility: str = "PUBLIC",
    company_urn: str = "",
) -> dict:
    """
    Schedule a LinkedIn post (personal profile or company page).

    text: the content of the post.
    scheduled_time: ISO 8601 string or Unix timestamp (UTC).
      e.g. "2025-08-01T09:00:00Z"  or  "1753948800"
      Must be at least 10 minutes in the future.
    visibility: 'PUBLIC' or 'CONNECTIONS'.
    company_urn: optional — post as a company page instead of personal profile.
      Get URN from linkedin_get_company_pages() e.g. 'urn:li:organization:12345'.

    Uses an in-process APScheduler job (requires: pip install apscheduler).
    The server must stay running until the post fires.
    """
    unix_ts, dt_utc = _parse_schedule_time(scheduled_time)
    job_id = _new_job_id("linkedin")
    payload = {
        "text":        text,
        "visibility":  visibility,
        "company_urn": company_urn,
    }
    record = {
        "job_id":         job_id,
        "platform":       "linkedin",
        "type":           "text_post",
        "payload":        payload,
        "scheduled_unix": unix_ts,
        "scheduled_utc":  dt_utc.isoformat() + "Z",
        "status":         "pending",
        "created_at":     _dt.datetime.utcnow().isoformat(),
    }
    _upsert_record(record)
    _schedule_apscheduler_job(job_id, "linkedin", payload, dt_utc)
    return {
        "scheduled":          True,
        "platform":           "linkedin",
        "job_id":             job_id,
        "scheduled_time_utc": dt_utc.isoformat() + "Z",
        "visibility":         visibility,
        "author":             company_urn if company_urn else "personal profile",
        "text_preview":       text[:120] + "..." if len(text) > 120 else text,
    }


@mcp.tool()
def threads_schedule_post(
    text: str,
    scheduled_time: str,
    reply_to_id: str = "",
) -> dict:
    """
    Schedule a Threads text post (or reply).

    text: the content of the post (max 500 characters).
    scheduled_time: ISO 8601 string or Unix timestamp (UTC).
      e.g. "2025-08-01T09:00:00Z"  or  "1753948800"
      Must be at least 10 minutes in the future.
    reply_to_id: optional post ID to reply to instead of creating a new thread.

    Uses an in-process APScheduler job (requires: pip install apscheduler).
    The server must stay running until the post fires.
    """
    unix_ts, dt_utc = _parse_schedule_time(scheduled_time)
    job_id = _new_job_id("threads")
    payload = {
        "text":        text,
        "reply_to_id": reply_to_id,
    }
    record = {
        "job_id":         job_id,
        "platform":       "threads",
        "type":           "reply" if reply_to_id else "post",
        "payload":        payload,
        "scheduled_unix": unix_ts,
        "scheduled_utc":  dt_utc.isoformat() + "Z",
        "status":         "pending",
        "created_at":     _dt.datetime.utcnow().isoformat(),
    }
    _upsert_record(record)
    _schedule_apscheduler_job(job_id, "threads", payload, dt_utc)
    return {
        "scheduled":          True,
        "platform":           "threads",
        "job_id":             job_id,
        "scheduled_time_utc": dt_utc.isoformat() + "Z",
        "text_preview":       text[:80] + "..." if len(text) > 80 else text,
        "reply_to_id":        reply_to_id or None,
    }


@mcp.tool()
def schedule_list_all(
    platform: str = "all",
    status: str = "all",
) -> list:
    """
    List all scheduled posts across Instagram, LinkedIn, and Threads.
    (Facebook scheduled posts are managed natively — use fb_list_scheduled_posts.)

    platform: 'all', 'instagram', 'linkedin', or 'threads'
    status:   'all', 'pending', 'published', or 'failed'
    """
    records = _load_schedule()
    results = []
    for r in records:
        if platform != "all" and r.get("platform") != platform:
            continue
        if status != "all" and r.get("status") != status:
            continue
        results.append({
            "job_id":             r.get("job_id"),
            "platform":           r.get("platform"),
            "type":               r.get("type"),
            "status":             r.get("status"),
            "scheduled_time_utc": r.get("scheduled_utc"),
            "created_at":         r.get("created_at"),
            "executed_at":        r.get("executed_at", ""),
            "error":              r.get("error", ""),
            "preview":            (
                r.get("payload", {}).get("text", "")
                or r.get("payload", {}).get("caption", "")
                or r.get("payload", {}).get("image_url", "")
            )[:100],
        })
    # Sort by scheduled time ascending
    results.sort(key=lambda x: x.get("scheduled_time_utc", ""))
    return results


@mcp.tool()
def schedule_cancel(job_id: str) -> dict:
    """
    Cancel a pending scheduled post for Instagram, LinkedIn, or Threads.
    Get job_id from schedule_list_all or from the response of any schedule_* tool.
    (For Facebook, use fb_cancel_scheduled_post instead.)
    """
    records = _load_schedule()
    record = next((r for r in records if r["job_id"] == job_id), None)
    if not record:
        return {"error": f"No scheduled post found with job_id '{job_id}'"}
    if record.get("status") != "pending":
        return {
            "error": f"Post has status '{record.get('status')}' — only pending jobs can be cancelled.",
            "job_id": job_id,
        }
    # Remove from APScheduler
    try:
        sched = _get_scheduler()
        sched.remove_job(job_id)
    except Exception:
        pass  # Job may have already fired
    # Update record
    record["status"] = "cancelled"
    record["cancelled_at"] = _dt.datetime.utcnow().isoformat()
    _save_schedule(records)
    return {
        "cancelled": True,
        "job_id":    job_id,
        "platform":  record.get("platform"),
    }


@mcp.tool()
def schedule_reschedule(job_id: str, new_scheduled_time: str) -> dict:
    """
    Reschedule a pending post to a new time.
    Get job_id from schedule_list_all.
    new_scheduled_time: ISO 8601 string or Unix timestamp (UTC).

    Note: For Facebook posts, delete and recreate instead — use
    fb_cancel_scheduled_post then fb_schedule_post.
    """
    records = _load_schedule()
    record = next((r for r in records if r["job_id"] == job_id), None)
    if not record:
        return {"error": f"No scheduled post found with job_id '{job_id}'"}
    if record.get("status") != "pending":
        return {
            "error": f"Only pending posts can be rescheduled (current status: '{record.get('status')}').",
            "job_id": job_id,
        }
    unix_ts, dt_utc = _parse_schedule_time(new_scheduled_time)

    # Remove old job and add a new one
    try:
        sched = _get_scheduler()
        sched.remove_job(job_id)
    except Exception:
        pass
    _schedule_apscheduler_job(job_id, record["platform"], record["payload"], dt_utc)

    record["scheduled_unix"] = unix_ts
    record["scheduled_utc"]  = dt_utc.isoformat() + "Z"
    record["rescheduled_at"] = _dt.datetime.utcnow().isoformat()
    _save_schedule(records)
    return {
        "rescheduled":        True,
        "job_id":             job_id,
        "platform":           record.get("platform"),
        "new_scheduled_time": dt_utc.isoformat() + "Z",
    }


# ── Initialise APScheduler on module load (non-blocking) ─────────────────────
# This ensures pending jobs from previous server runs are reloaded automatically.
def _init_scheduler_background():
    """Start APScheduler in a daemon thread so server.py startup isn't blocked."""
    def _start():
        try:
            _get_scheduler()
        except Exception as e:
            print(f"[scheduler] Warning: APScheduler not available — {e}", flush=True)
    t = threading.Thread(target=_start, daemon=True)
    t.start()

_init_scheduler_background()
# ══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run(transport="stdio")