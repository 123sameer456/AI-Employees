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
# # ENTRY POINT
# # ══════════════════════════════════════════════════════════════════════════════

# if __name__ == "__main__":
#     mcp.run(transport="stdio")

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
# # GOOGLE CALENDAR
# # ══════════════════════════════════════════════════════════════════════════════
# # Extra setup:
# #   1. Enable "Google Calendar API" in Google Cloud Console
# #   2. Run calendar_auth.py once to generate tokens\calendar_token.json
# # ══════════════════════════════════════════════════════════════════════════════

# from datetime import datetime, timedelta
# from datetime import timezone as _tz
# import datetime as _dt

# CALENDAR_SCOPES     = ["https://www.googleapis.com/auth/calendar"]
# CALENDAR_TOKEN_FILE = r"tokens\calendar_token.json"


# def get_calendar_creds():
#     """Separate token for Google Calendar."""
#     _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     creds = None
#     if os.path.exists(CALENDAR_TOKEN_FILE):
#         creds = Credentials.from_authorized_user_file(CALENDAR_TOKEN_FILE, CALENDAR_SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, CALENDAR_SCOPES)
#             creds = flow.run_local_server(port=0)
#         os.makedirs(os.path.dirname(CALENDAR_TOKEN_FILE), exist_ok=True)
#         with open(CALENDAR_TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())
#     return creds


# def get_calendar():
#     _, build, _, _, _ = _lazy_imports()
#     return build("calendar", "v3", credentials=get_calendar_creds())


# def _utcnow() -> datetime:
#     """Return current UTC time as aware datetime."""
#     return datetime.now(_tz.utc)


# def _fmt_event(e: dict) -> dict:
#     """Normalize a raw Calendar event into a clean dict."""
#     start = e.get("start", {})
#     end   = e.get("end", {})
#     return {
#         "event_id":    e.get("id", ""),
#         "title":       e.get("summary", "(no title)"),
#         "description": e.get("description", ""),
#         "location":    e.get("location", ""),
#         "start":       start.get("dateTime") or start.get("date", ""),
#         "end":         end.get("dateTime")   or end.get("date", ""),
#         "all_day":     "date" in start and "dateTime" not in start,
#         "status":      e.get("status", ""),
#         "organizer":   e.get("organizer", {}).get("email", ""),
#         "attendees": [
#             {"email": a.get("email", ""), "status": a.get("responseStatus", "")}
#             for a in e.get("attendees", [])
#         ],
#         "meet_link":  e.get("hangoutLink", ""),
#         "html_link":  e.get("htmlLink", ""),
#         "recurrence": e.get("recurrence", []),
#     }


# # ── CALENDARS ─────────────────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_list_calendars() -> list:
#     """List all calendars in the user's Google Calendar account."""
#     response = get_calendar().calendarList().list().execute()
#     return [
#         {
#             "calendar_id": c["id"],
#             "name":        c.get("summary", ""),
#             "description": c.get("description", ""),
#             "timezone":    c.get("timeZone", ""),
#             "primary":     c.get("primary", False),
#             "color":       c.get("backgroundColor", ""),
#         }
#         for c in response.get("items", [])
#     ]


# @mcp.tool()
# def calendar_create_calendar(name: str, tz: str = "UTC", description: str = "") -> dict:
#     """Create a new Google Calendar. tz is timezone string e.g. 'Asia/Karachi'."""
#     cal = get_calendar().calendars().insert(body={
#         "summary":     name,
#         "description": description,
#         "timeZone":    tz,
#     }).execute()
#     return {"calendar_id": cal["id"], "name": cal["summary"], "created": True}


# @mcp.tool()
# def calendar_delete_calendar(calendar_id: str) -> dict:
#     """Permanently delete a calendar and all its events."""
#     get_calendar().calendars().delete(calendarId=calendar_id).execute()
#     return {"deleted": True, "calendar_id": calendar_id}


# # ── LIST & SEARCH EVENTS ──────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_list_upcoming_events(
#     max_results: int = 10,
#     calendar_id: str = "primary",
#     days_ahead: int = 7,
# ) -> list:
#     """
#     List upcoming events from a calendar.
#     calendar_id: 'primary' for main calendar, or a specific calendar ID.
#     days_ahead: how many days into the future to look (default 7).
#     """
#     now   = _utcnow()
#     until = now + timedelta(days=days_ahead)
#     result = get_calendar().events().list(
#         calendarId=calendar_id,
#         timeMin=now.isoformat(),
#         timeMax=until.isoformat(),
#         maxResults=max_results,
#         singleEvents=True,
#         orderBy="startTime",
#     ).execute()
#     return [_fmt_event(e) for e in result.get("items", [])]


# @mcp.tool()
# def calendar_search_events(
#     query: str,
#     max_results: int = 10,
#     calendar_id: str = "primary",
# ) -> list:
#     """Search events by keyword in title or description."""
#     result = get_calendar().events().list(
#         calendarId=calendar_id,
#         q=query,
#         maxResults=max_results,
#         singleEvents=True,
#         orderBy="startTime",
#         timeMin=_utcnow().isoformat(),
#     ).execute()
#     return [_fmt_event(e) for e in result.get("items", [])]


# @mcp.tool()
# def calendar_list_events_on_date(date: str, calendar_id: str = "primary") -> list:
#     """
#     List all events on a specific date.
#     date: 'YYYY-MM-DD' e.g. '2026-03-15'
#     """
#     day_start = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=_tz.utc)
#     day_end   = day_start + timedelta(days=1)
#     result = get_calendar().events().list(
#         calendarId=calendar_id,
#         timeMin=day_start.isoformat(),
#         timeMax=day_end.isoformat(),
#         singleEvents=True,
#         orderBy="startTime",
#     ).execute()
#     return [_fmt_event(e) for e in result.get("items", [])]


# @mcp.tool()
# def calendar_get_event(event_id: str, calendar_id: str = "primary") -> dict:
#     """Get full details of a specific event by its ID."""
#     e = get_calendar().events().get(calendarId=calendar_id, eventId=event_id).execute()
#     return _fmt_event(e)


# # ── CREATE & UPDATE EVENTS ────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_create_event(
#     title: str,
#     start_datetime: str,
#     end_datetime: str,
#     description: str = "",
#     location: str = "",
#     attendees: list = None,
#     tz: str = "Asia/Karachi",
#     add_meet_link: bool = False,
#     calendar_id: str = "primary",
# ) -> dict:
#     """
#     Create a new calendar event.
#     start_datetime / end_datetime: 'YYYY-MM-DDTHH:MM:SS' e.g. '2026-03-20T14:00:00'
#     attendees: list of email strings e.g. ['alice@gmail.com', 'bob@gmail.com']
#     tz: timezone string e.g. 'Asia/Karachi' (default)
#     add_meet_link: if True, auto-generates a Google Meet link.
#     """
#     body = {
#         "summary":     title,
#         "description": description,
#         "location":    location,
#         "start":       {"dateTime": start_datetime, "timeZone": tz},
#         "end":         {"dateTime": end_datetime,   "timeZone": tz},
#     }
#     if attendees:
#         body["attendees"] = [{"email": a} for a in attendees]
#     if add_meet_link:
#         body["conferenceData"] = {
#             "createRequest": {
#                 "requestId": f"meet-{title[:10]}",
#                 "conferenceSolutionKey": {"type": "hangoutsMeet"},
#             }
#         }
#     event = get_calendar().events().insert(
#         calendarId=calendar_id,
#         body=body,
#         conferenceDataVersion=1 if add_meet_link else 0,
#         sendUpdates="all" if attendees else "none",
#     ).execute()
#     return _fmt_event(event)


# @mcp.tool()
# def calendar_create_all_day_event(
#     title: str,
#     date: str,
#     description: str = "",
#     location: str = "",
#     attendees: list = None,
#     calendar_id: str = "primary",
# ) -> dict:
#     """
#     Create an all-day event.
#     date: 'YYYY-MM-DD' e.g. '2026-03-20'
#     """
#     body = {
#         "summary":     title,
#         "description": description,
#         "location":    location,
#         "start":       {"date": date},
#         "end":         {"date": date},
#     }
#     if attendees:
#         body["attendees"] = [{"email": a} for a in attendees]
#     event = get_calendar().events().insert(
#         calendarId=calendar_id,
#         body=body,
#         sendUpdates="all" if attendees else "none",
#     ).execute()
#     return _fmt_event(event)


# @mcp.tool()
# def calendar_update_event(
#     event_id: str,
#     title: str = None,
#     start_datetime: str = None,
#     end_datetime: str = None,
#     description: str = None,
#     location: str = None,
#     tz: str = "Asia/Karachi",
#     calendar_id: str = "primary",
# ) -> dict:
#     """Update an existing event. Only pass the fields you want to change."""
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     if title:        current["summary"]     = title
#     if description:  current["description"] = description
#     if location:     current["location"]    = location
#     if start_datetime:
#         current["start"] = {"dateTime": start_datetime, "timeZone": tz}
#     if end_datetime:
#         current["end"]   = {"dateTime": end_datetime,   "timeZone": tz}
#     updated = svc.events().update(
#         calendarId=calendar_id, eventId=event_id, body=current
#     ).execute()
#     return _fmt_event(updated)


# @mcp.tool()
# def calendar_delete_event(event_id: str, calendar_id: str = "primary") -> dict:
#     """Delete a calendar event permanently."""
#     get_calendar().events().delete(calendarId=calendar_id, eventId=event_id).execute()
#     return {"deleted": True, "event_id": event_id}


# @mcp.tool()
# def calendar_cancel_event(event_id: str, calendar_id: str = "primary") -> dict:
#     """Cancel an event (marks it cancelled but keeps it visible)."""
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     current["status"] = "cancelled"
#     updated = svc.events().update(
#         calendarId=calendar_id, eventId=event_id, body=current
#     ).execute()
#     return {"cancelled": True, "event_id": event_id, "title": updated.get("summary", "")}


# # ── ATTENDEES ─────────────────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_invite_attendees(
#     event_id: str,
#     emails: list,
#     calendar_id: str = "primary",
# ) -> dict:
#     """Add attendees to an existing event and send them invites."""
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     existing = [a["email"] for a in current.get("attendees", [])]
#     for email in emails:
#         if email not in existing:
#             current.setdefault("attendees", []).append({"email": email})
#     updated = svc.events().update(
#         calendarId=calendar_id,
#         eventId=event_id,
#         body=current,
#         sendUpdates="all",
#     ).execute()
#     return {
#         "event_id":        event_id,
#         "invited":         emails,
#         "total_attendees": len(updated.get("attendees", [])),
#     }


# @mcp.tool()
# def calendar_remove_attendee(
#     event_id: str,
#     email: str,
#     calendar_id: str = "primary",
# ) -> dict:
#     """Remove an attendee from an event."""
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     current["attendees"] = [
#         a for a in current.get("attendees", []) if a.get("email") != email
#     ]
#     svc.events().update(
#         calendarId=calendar_id, eventId=event_id,
#         body=current, sendUpdates="all",
#     ).execute()
#     return {"removed": True, "email": email, "event_id": event_id}


# # ── AVAILABILITY ──────────────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_check_availability(
#     emails: list,
#     start_datetime: str,
#     end_datetime: str,
#     tz: str = "Asia/Karachi",
# ) -> dict:
#     """
#     Check if one or more people are free during a time window.
#     start_datetime / end_datetime: 'YYYY-MM-DDTHH:MM:SS'
#     Returns busy slots per person.
#     """
#     body = {
#         "timeMin":  start_datetime + "+00:00",
#         "timeMax":  end_datetime   + "+00:00",
#         "timeZone": tz,
#         "items":    [{"id": email} for email in emails],
#     }
#     result    = get_calendar().freebusy().query(body=body).execute()
#     calendars = result.get("calendars", {})
#     availability = {}
#     for email in emails:
#         busy_slots = calendars.get(email, {}).get("busy", [])
#         availability[email] = {
#             "is_free":    len(busy_slots) == 0,
#             "busy_slots": busy_slots,
#         }
#     return {
#         "window_start": start_datetime,
#         "window_end":   end_datetime,
#         "availability": availability,
#     }


# @mcp.tool()
# def calendar_find_free_slot(
#     emails: list,
#     duration_minutes: int = 60,
#     search_from: str = None,
#     search_days: int = 7,
#     work_hours_start: int = 9,
#     work_hours_end: int = 18,
#     tz: str = "Asia/Karachi",
# ) -> dict:
#     """
#     Find the next available time slot when all given people are free.
#     duration_minutes: length of meeting needed.
#     search_from: 'YYYY-MM-DDTHH:MM:SS' — defaults to right now.
#     search_days: how many days ahead to scan.
#     work_hours_start/end: only suggest slots within working hours (24h format).
#     """
#     now      = _utcnow()
#     start_dt = datetime.strptime(search_from, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=_tz.utc) if search_from else now
#     end_dt   = start_dt + timedelta(days=search_days)

#     body = {
#         "timeMin":  start_dt.isoformat(),
#         "timeMax":  end_dt.isoformat(),
#         "timeZone": tz,
#         "items":    [{"id": email} for email in emails],
#     }
#     result    = get_calendar().freebusy().query(body=body).execute()
#     calendars = result.get("calendars", {})

#     all_busy = []
#     for email in emails:
#         for slot in calendars.get(email, {}).get("busy", []):
#             all_busy.append((
#                 datetime.fromisoformat(slot["start"]),
#                 datetime.fromisoformat(slot["end"]),
#             ))
#     all_busy.sort()

#     duration  = timedelta(minutes=duration_minutes)
#     candidate = start_dt

#     while candidate < end_dt:
#         if not (work_hours_start <= candidate.hour < work_hours_end):
#             if candidate.hour >= work_hours_end:
#                 candidate = (candidate + timedelta(days=1)).replace(
#                     hour=work_hours_start, minute=0, second=0, microsecond=0
#                 )
#             else:
#                 candidate = candidate.replace(
#                     hour=work_hours_start, minute=0, second=0, microsecond=0
#                 )
#             continue

#         slot_end = candidate + duration
#         if slot_end.hour > work_hours_end:
#             candidate = (candidate + timedelta(days=1)).replace(
#                 hour=work_hours_start, minute=0, second=0, microsecond=0
#             )
#             continue

#         conflict = any(b_start < slot_end and b_end > candidate for b_start, b_end in all_busy)
#         if not conflict:
#             return {
#                 "found":              True,
#                 "suggested_start":    candidate.isoformat(),
#                 "suggested_end":      slot_end.isoformat(),
#                 "duration_minutes":   duration_minutes,
#                 "all_attendees_free": True,
#             }
#         candidate += timedelta(minutes=30)

#     return {"found": False, "message": f"No free slot found in the next {search_days} days"}


# # ── RECURRING EVENTS ──────────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_create_recurring_event(
#     title: str,
#     start_datetime: str,
#     end_datetime: str,
#     recurrence_rule: str,
#     description: str = "",
#     location: str = "",
#     attendees: list = None,
#     tz: str = "Asia/Karachi",
#     calendar_id: str = "primary",
# ) -> dict:
#     """
#     Create a recurring calendar event.
#     recurrence_rule examples:
#       'RRULE:FREQ=DAILY;COUNT=5'
#       'RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR'
#       'RRULE:FREQ=MONTHLY;BYMONTHDAY=1'
#     start_datetime / end_datetime: 'YYYY-MM-DDTHH:MM:SS'
#     """
#     body = {
#         "summary":     title,
#         "description": description,
#         "location":    location,
#         "start":       {"dateTime": start_datetime, "timeZone": tz},
#         "end":         {"dateTime": end_datetime,   "timeZone": tz},
#         "recurrence":  [recurrence_rule],
#     }
#     if attendees:
#         body["attendees"] = [{"email": a} for a in attendees]
#     event = get_calendar().events().insert(
#         calendarId=calendar_id,
#         body=body,
#         sendUpdates="all" if attendees else "none",
#     ).execute()
#     return _fmt_event(event)


# # ── QUICK HELPERS ─────────────────────────────────────────────────────────────

# @mcp.tool()
# def calendar_get_todays_events(calendar_id: str = "primary") -> list:
#     """Get all events scheduled for today."""
#     today = _utcnow().strftime("%Y-%m-%d")
#     return calendar_list_events_on_date(date=today, calendar_id=calendar_id)


# @mcp.tool()
# def calendar_get_this_weeks_events(calendar_id: str = "primary") -> list:
#     """Get all events for the current week (next 7 days)."""
#     return calendar_list_upcoming_events(max_results=50, calendar_id=calendar_id, days_ahead=7)


# @mcp.tool()
# def calendar_respond_to_event(
#     event_id: str,
#     response: str,
#     calendar_id: str = "primary",
# ) -> dict:
#     """
#     Respond to a calendar event invitation.
#     response: 'accepted', 'declined', or 'tentative'
#     """
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     me      = svc.calendars().get(calendarId="primary").execute().get("id", "")
#     for attendee in current.get("attendees", []):
#         if attendee.get("email") == me:
#             attendee["responseStatus"] = response
#             break
#     updated = svc.events().update(
#         calendarId=calendar_id, eventId=event_id, body=current
#     ).execute()
#     return {"event_id": event_id, "response": response, "updated": True}

# # ══════════════════════════════════════════════════════════════════════════════
# # GOOGLE FORMS
# # ══════════════════════════════════════════════════════════════════════════════
# # Extra setup:
# #   1. Enable "Google Forms API" in Google Cloud Console
# #   2. Run forms_auth.py once to generate tokens\forms_token.json
# #
# # Note: Google Forms API uses a special discovery URL — we pass it explicitly
# # ══════════════════════════════════════════════════════════════════════════════

# FORMS_SCOPES = [
#     "https://www.googleapis.com/auth/forms.body",
#     "https://www.googleapis.com/auth/forms.responses.readonly",
#     "https://www.googleapis.com/auth/drive",
# ]
# FORMS_TOKEN_FILE  = r"tokens\forms_token.json"
# FORMS_DISCOVERY   = "https://forms.googleapis.com/$discovery/rest?version=v1"


# def get_forms_creds():
#     """Separate token for Google Forms."""
#     _, _, Credentials, InstalledAppFlow, Request = _lazy_imports()
#     creds = None
#     if os.path.exists(FORMS_TOKEN_FILE):
#         creds = Credentials.from_authorized_user_file(FORMS_TOKEN_FILE, FORMS_SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, FORMS_SCOPES)
#             creds = flow.run_local_server(port=0)
#         os.makedirs(os.path.dirname(FORMS_TOKEN_FILE), exist_ok=True)
#         with open(FORMS_TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())
#     return creds


# def get_forms():
#     """Return Google Forms API service client."""
#     _, build, _, _, _ = _lazy_imports()
#     return build(
#         "forms", "v1",
#         credentials=get_forms_creds(),
#         discoveryServiceUrl=FORMS_DISCOVERY,
#         static_discovery=False,
#     )


# def _fmt_form(f: dict) -> dict:
#     """Normalize a raw form object into a clean summary dict."""
#     return {
#         "form_id":      f.get("formId", ""),
#         "title":        f.get("info", {}).get("title", ""),
#         "description":  f.get("info", {}).get("description", ""),
#         "is_quiz":      f.get("settings", {}).get("quizSettings", {}).get("isQuiz", False),
#         "item_count":   len(f.get("items", [])),
#         "responder_url": f.get("responderUri", ""),
#         "edit_url":     f.get("info", {}).get("documentTitle", ""),
#     }


# # ── FORM MANAGEMENT ───────────────────────────────────────────────────────────

# @mcp.tool()
# def forms_create(title: str, description: str = "") -> dict:
#     """
#     Create a new blank Google Form.
#     Returns form_id and responder_url (shareable link for respondents).
#     """
#     svc    = get_forms()
#     result = svc.forms().create(body={"info": {"title": title}}).execute()
#     form_id = result["formId"]

#     # Add description via batchUpdate if provided
#     if description:
#         svc.forms().batchUpdate(
#             formId=form_id,
#             body={"requests": [{
#                 "updateFormInfo": {
#                     "info": {"description": description},
#                     "updateMask": "description",
#                 }
#             }]}
#         ).execute()

#     form = svc.forms().get(formId=form_id).execute()
#     return {
#         "form_id":       form_id,
#         "title":         title,
#         "description":   description,
#         "responder_url": form.get("responderUri", ""),
#         "edit_url":      f"https://docs.google.com/forms/d/{form_id}/edit",
#     }


# @mcp.tool()
# def forms_create_quiz(title: str, description: str = "") -> dict:
#     """
#     Create a new Google Form configured as a Quiz (auto-grading enabled).
#     """
#     svc     = get_forms()
#     result  = svc.forms().create(body={"info": {"title": title}}).execute()
#     form_id = result["formId"]

#     requests = [
#         {"updateSettings": {
#             "settings": {"quizSettings": {"isQuiz": True}},
#             "updateMask": "quizSettings.isQuiz",
#         }}
#     ]
#     if description:
#         requests.append({
#             "updateFormInfo": {
#                 "info": {"description": description},
#                 "updateMask": "description",
#             }
#         })

#     svc.forms().batchUpdate(formId=form_id, body={"requests": requests}).execute()
#     form = svc.forms().get(formId=form_id).execute()
#     return {
#         "form_id":       form_id,
#         "title":         title,
#         "is_quiz":       True,
#         "responder_url": form.get("responderUri", ""),
#         "edit_url":      f"https://docs.google.com/forms/d/{form_id}/edit",
#     }


# @mcp.tool()
# def forms_get(form_id: str) -> dict:
#     """Get full details of a form including all questions."""
#     svc  = get_forms()
#     form = svc.forms().get(formId=form_id).execute()
#     items = []
#     for item in form.get("items", []):
#         entry = {
#             "item_id": item.get("itemId", ""),
#             "title":   item.get("title", ""),
#             "type":    "unknown",
#         }
#         if "questionItem" in item:
#             q = item["questionItem"]["question"]
#             if "choiceQuestion" in q:
#                 entry["type"]    = q["choiceQuestion"]["type"].lower()   # radio/checkbox/drop_down
#                 entry["options"] = [o["value"] for o in q["choiceQuestion"].get("options", [])]
#             elif "textQuestion" in q:
#                 entry["type"] = "paragraph" if q["textQuestion"].get("paragraph") else "short_answer"
#             elif "scaleQuestion" in q:
#                 entry["type"] = "scale"
#                 entry["low"]  = q["scaleQuestion"].get("low", 1)
#                 entry["high"] = q["scaleQuestion"].get("high", 5)
#             elif "dateQuestion" in q:
#                 entry["type"] = "date"
#             elif "timeQuestion" in q:
#                 entry["type"] = "time"
#             entry["required"] = q.get("required", False)
#         elif "pageBreakItem" in item:
#             entry["type"] = "page_break"
#         elif "textItem" in item:
#             entry["type"] = "text_block"
#         items.append(entry)

#     return {
#         "form_id":       form.get("formId", ""),
#         "title":         form.get("info", {}).get("title", ""),
#         "description":   form.get("info", {}).get("description", ""),
#         "is_quiz":       form.get("settings", {}).get("quizSettings", {}).get("isQuiz", False),
#         "responder_url": form.get("responderUri", ""),
#         "edit_url":      f"https://docs.google.com/forms/d/{form_id}/edit",
#         "items":         items,
#     }


# @mcp.tool()
# def forms_list(max_results: int = 20) -> list:
#     """List all Google Forms in the user's Drive."""
#     _, drive_build, _, _, _ = _lazy_imports()
#     drive = get_drive_service()
#     results = drive.files().list(
#         q="mimeType='application/vnd.google-apps.form' and trashed=false",
#         pageSize=max_results,
#         fields="files(id, name, modifiedTime)",
#     ).execute()
#     return [
#         {"form_id": f["id"], "title": f["name"], "modified": f.get("modifiedTime", "")}
#         for f in results.get("files", [])
#     ]


# @mcp.tool()
# def forms_delete(form_id: str) -> dict:
#     """Delete a Google Form permanently (uses Drive API)."""
#     get_drive_service().files().delete(fileId=form_id).execute()
#     return {"deleted": True, "form_id": form_id}


# @mcp.tool()
# def forms_update_info(form_id: str, title: str = None, description: str = None) -> dict:
#     """Update a form's title and/or description."""
#     info        = {}
#     update_mask = []
#     if title:
#         info["title"]       = title
#         update_mask.append("title")
#     if description:
#         info["description"] = description
#         update_mask.append("description")
#     if not info:
#         return {"updated": False, "reason": "No fields to update"}

#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "updateFormInfo": {
#                 "info":       info,
#                 "updateMask": ",".join(update_mask),
#             }
#         }]}
#     ).execute()
#     return {"updated": True, "form_id": form_id, "info": info}


# # ── ADD QUESTIONS ─────────────────────────────────────────────────────────────

# @mcp.tool()
# def forms_add_short_answer(
#     form_id: str,
#     question: str,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """Add a short answer (single-line text) question to a form."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required":     required,
#                             "textQuestion": {"paragraph": False},
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "short_answer", "question": question}


# @mcp.tool()
# def forms_add_paragraph(
#     form_id: str,
#     question: str,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """Add a paragraph (multi-line text) question to a form."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required":     required,
#                             "textQuestion": {"paragraph": True},
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "paragraph", "question": question}


# @mcp.tool()
# def forms_add_multiple_choice(
#     form_id: str,
#     question: str,
#     options: list,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """
#     Add a multiple choice (radio) question to a form.
#     options: list of strings e.g. ['Option A', 'Option B', 'Option C']
#     """
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required": required,
#                             "choiceQuestion": {
#                                 "type":    "RADIO",
#                                 "options": [{"value": o} for o in options],
#                             },
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "multiple_choice", "question": question, "options": options}


# @mcp.tool()
# def forms_add_checkbox(
#     form_id: str,
#     question: str,
#     options: list,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """
#     Add a checkbox (multi-select) question to a form.
#     options: list of strings e.g. ['Option A', 'Option B', 'Option C']
#     """
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required": required,
#                             "choiceQuestion": {
#                                 "type":    "CHECKBOX",
#                                 "options": [{"value": o} for o in options],
#                             },
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "checkbox", "question": question, "options": options}


# @mcp.tool()
# def forms_add_dropdown(
#     form_id: str,
#     question: str,
#     options: list,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """
#     Add a dropdown question to a form.
#     options: list of strings e.g. ['Option A', 'Option B', 'Option C']
#     """
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required": required,
#                             "choiceQuestion": {
#                                 "type":    "DROP_DOWN",
#                                 "options": [{"value": o} for o in options],
#                             },
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "dropdown", "question": question, "options": options}


# @mcp.tool()
# def forms_add_scale(
#     form_id: str,
#     question: str,
#     low: int = 1,
#     high: int = 5,
#     low_label: str = "",
#     high_label: str = "",
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """
#     Add a linear scale question to a form.
#     low/high: numeric range e.g. 1 to 5 or 0 to 10
#     low_label/high_label: optional labels for ends of the scale
#     """
#     scale = {"low": low, "high": high}
#     if low_label:  scale["lowLabel"]  = low_label
#     if high_label: scale["highLabel"] = high_label

#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required":      required,
#                             "scaleQuestion": scale,
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "scale", "question": question, "range": f"{low}-{high}"}


# @mcp.tool()
# def forms_add_date(
#     form_id: str,
#     question: str,
#     include_time: bool = False,
#     required: bool = False,
#     index: int = 0,
# ) -> dict:
#     """Add a date (and optionally time) question to a form."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title": question,
#                     "questionItem": {
#                         "question": {
#                             "required":     required,
#                             "dateQuestion": {"includeTime": include_time, "includeYear": True},
#                         }
#                     },
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "date", "question": question}


# @mcp.tool()
# def forms_add_section(
#     form_id: str,
#     title: str,
#     description: str = "",
#     index: int = 0,
# ) -> dict:
#     """Add a section header / page break to organize a form into sections."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title":         title,
#                     "description":   description,
#                     "pageBreakItem": {},
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "section", "title": title}


# @mcp.tool()
# def forms_add_text_block(
#     form_id: str,
#     text: str,
#     index: int = 0,
# ) -> dict:
#     """Add a static text block (instructions, labels) to a form."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "createItem": {
#                 "item": {
#                     "title":    text,
#                     "textItem": {},
#                 },
#                 "location": {"index": index},
#             }
#         }]}
#     ).execute()
#     return {"added": True, "type": "text_block", "text": text}


# # ── UPDATE / DELETE QUESTIONS ─────────────────────────────────────────────────

# @mcp.tool()
# def forms_update_question(
#     form_id: str,
#     item_id: str,
#     new_title: str = None,
#     new_options: list = None,
#     required: bool = None,
# ) -> dict:
#     """
#     Update an existing question's title, options, or required flag.
#     item_id: get this from forms_get().
#     """
#     svc  = get_forms()
#     form = svc.forms().get(formId=form_id).execute()

#     # Find current item
#     current_item = next((i for i in form.get("items", []) if i.get("itemId") == item_id), None)
#     if not current_item:
#         return {"error": f"Item {item_id} not found in form {form_id}"}

#     update_mask_parts = []
#     if new_title:
#         current_item["title"] = new_title
#         update_mask_parts.append("title")

#     if "questionItem" in current_item:
#         q = current_item["questionItem"]["question"]
#         if required is not None:
#             q["required"] = required
#             update_mask_parts.append("questionItem.question.required")
#         if new_options and "choiceQuestion" in q:
#             q["choiceQuestion"]["options"] = [{"value": o} for o in new_options]
#             update_mask_parts.append("questionItem.question.choiceQuestion.options")

#     svc.forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{
#             "updateItem": {
#                 "item":       current_item,
#                 "location":   {"index": next(
#                     i for i, x in enumerate(form.get("items", [])) if x.get("itemId") == item_id
#                 )},
#                 "updateMask": ",".join(update_mask_parts) or "title",
#             }
#         }]}
#     ).execute()
#     return {"updated": True, "item_id": item_id}


# @mcp.tool()
# def forms_delete_question(form_id: str, item_id: str) -> dict:
#     """Delete a question/item from a form by its item ID."""
#     get_forms().forms().batchUpdate(
#         formId=form_id,
#         body={"requests": [{"deleteItem": {"location": {"itemId": item_id}}}]}
#     ).execute()
#     return {"deleted": True, "item_id": item_id, "form_id": form_id}


# # ── RESPONSES ─────────────────────────────────────────────────────────────────

# @mcp.tool()
# def forms_list_responses(form_id: str, max_results: int = 50) -> dict:
#     """
#     List all responses submitted to a form.
#     Returns response count and each response with answer values.
#     """
#     svc      = get_forms()
#     form     = svc.forms().get(formId=form_id).execute()
#     result   = svc.forms().responses().list(formId=form_id, pageSize=max_results).execute()
#     responses = result.get("responses", [])

#     # Build question ID → title map for readable output
#     q_map = {}
#     for item in form.get("items", []):
#         if "questionItem" in item:
#             q_id = item["questionItem"]["question"].get("questionId", "")
#             q_map[q_id] = item.get("title", q_id)

#     parsed = []
#     for resp in responses:
#         answers = {}
#         for q_id, ans in resp.get("answers", {}).items():
#             label = q_map.get(q_id, q_id)
#             text_answers = ans.get("textAnswers", {}).get("answers", [])
#             answers[label] = [a.get("value", "") for a in text_answers]
#         parsed.append({
#             "response_id":  resp.get("responseId", ""),
#             "submitted_at": resp.get("createTime", ""),
#             "answers":      answers,
#         })

#     return {
#         "form_id":        form_id,
#         "form_title":     form.get("info", {}).get("title", ""),
#         "response_count": len(parsed),
#         "responses":      parsed,
#     }


# @mcp.tool()
# def forms_get_response(form_id: str, response_id: str) -> dict:
#     """Get a single response by its response ID."""
#     svc    = get_forms()
#     form   = svc.forms().get(formId=form_id).execute()
#     resp   = svc.forms().responses().get(formId=form_id, responseId=response_id).execute()

#     q_map = {}
#     for item in form.get("items", []):
#         if "questionItem" in item:
#             q_id = item["questionItem"]["question"].get("questionId", "")
#             q_map[q_id] = item.get("title", q_id)

#     answers = {}
#     for q_id, ans in resp.get("answers", {}).items():
#         label = q_map.get(q_id, q_id)
#         text_answers = ans.get("textAnswers", {}).get("answers", [])
#         answers[label] = [a.get("value", "") for a in text_answers]

#     return {
#         "response_id":  resp.get("responseId", ""),
#         "submitted_at": resp.get("createTime", ""),
#         "answers":      answers,
#     }


# @mcp.tool()
# def forms_get_response_summary(form_id: str) -> dict:
#     """
#     Get a summary of all responses: how many people answered each option
#     for choice questions, and all text answers for open questions.
#     """
#     svc      = get_forms()
#     form     = svc.forms().get(formId=form_id).execute()
#     result   = svc.forms().responses().list(formId=form_id).execute()
#     responses = result.get("responses", [])

#     q_map    = {}
#     q_types  = {}
#     for item in form.get("items", []):
#         if "questionItem" in item:
#             q     = item["questionItem"]["question"]
#             q_id  = q.get("questionId", "")
#             title = item.get("title", q_id)
#             q_map[q_id]   = title
#             if "choiceQuestion" in q:
#                 q_types[q_id] = "choice"
#             else:
#                 q_types[q_id] = "text"

#     summary = {q_map[qid]: {} if q_types[qid] == "choice" else [] for qid in q_map}

#     for resp in responses:
#         for q_id, ans in resp.get("answers", {}).items():
#             label = q_map.get(q_id, q_id)
#             if label not in summary:
#                 continue
#             text_answers = [a.get("value", "") for a in ans.get("textAnswers", {}).get("answers", [])]
#             if q_types.get(q_id) == "choice":
#                 for val in text_answers:
#                     summary[label][val] = summary[label].get(val, 0) + 1
#             else:
#                 summary[label].extend(text_answers)

#     return {
#         "form_id":        form_id,
#         "form_title":     form.get("info", {}).get("title", ""),
#         "response_count": len(responses),
#         "summary":        summary,
#     }

# # ══════════════════════════════════════════════════════════════════════════════

# # ══════════════════════════════════════════════════════════════════════════════
# # GOOGLE MEET (via Calendar API)
# # ══════════════════════════════════════════════════════════════════════════════
# # No extra setup needed — uses your existing calendar_token.json
# # ══════════════════════════════════════════════════════════════════════════════

# @mcp.tool()
# def meet_create_link(
#     title: str,
#     start_datetime: str,
#     end_datetime: str,
#     attendees: list = None,
#     description: str = "",
#     tz: str = "Asia/Karachi",
#     calendar_id: str = "primary",
# ) -> dict:
#     """
#     Create a Google Meet link by creating a Calendar event with conferencing.
#     start_datetime / end_datetime: 'YYYY-MM-DDTHH:MM:SS' e.g. '2026-03-20T14:00:00'
#     attendees: list of email strings — they will receive a calendar invite with the Meet link.
#     Returns the Meet link, event ID, and calendar link.
#     """
#     import uuid
#     body = {
#         "summary":     title,
#         "description": description,
#         "start":       {"dateTime": start_datetime, "timeZone": tz},
#         "end":         {"dateTime": end_datetime,   "timeZone": tz},
#         "conferenceData": {
#             "createRequest": {
#                 "requestId":             str(uuid.uuid4()),
#                 "conferenceSolutionKey": {"type": "hangoutsMeet"},
#             }
#         },
#     }
#     if attendees:
#         body["attendees"] = [{"email": a} for a in attendees]

#     event = get_calendar().events().insert(
#         calendarId=calendar_id,
#         body=body,
#         conferenceDataVersion=1,
#         sendUpdates="all" if attendees else "none",
#     ).execute()

#     meet_link = event.get("hangoutLink", "")
#     return {
#         "title":        title,
#         "meet_link":    meet_link,
#         "event_id":     event.get("id", ""),
#         "start":        start_datetime,
#         "end":          end_datetime,
#         "attendees":    attendees or [],
#         "calendar_url": event.get("htmlLink", ""),
#     }


# @mcp.tool()
# def meet_get_link_from_event(event_id: str, calendar_id: str = "primary") -> dict:
#     """
#     Get the Google Meet link from an existing calendar event.
#     event_id: get this from calendar_create_event or calendar_list_upcoming_events.
#     """
#     event     = get_calendar().events().get(calendarId=calendar_id, eventId=event_id).execute()
#     meet_link = event.get("hangoutLink", "")
#     if not meet_link:
#         return {
#             "error":    "No Meet link found on this event.",
#             "event_id": event_id,
#             "title":    event.get("summary", ""),
#             "hint":     "The event was not created with conferencing enabled.",
#         }
#     return {
#         "event_id":     event_id,
#         "title":        event.get("summary", ""),
#         "meet_link":    meet_link,
#         "start":        event.get("start", {}).get("dateTime", ""),
#         "end":          event.get("end",   {}).get("dateTime", ""),
#         "attendees":    [a.get("email", "") for a in event.get("attendees", [])],
#         "calendar_url": event.get("htmlLink", ""),
#     }


# @mcp.tool()
# def meet_list_upcoming(max_results: int = 10, calendar_id: str = "primary") -> list:
#     """
#     List all upcoming calendar events that have a Google Meet link attached.
#     """
#     from datetime import datetime
#     now = datetime.now(_tz.utc).isoformat()
#     result = get_calendar().events().list(
#         calendarId=calendar_id,
#         timeMin=now,
#         maxResults=max_results * 3,   # fetch extra since we filter
#         singleEvents=True,
#         orderBy="startTime",
#     ).execute()

#     meetings = []
#     for e in result.get("items", []):
#         meet_link = e.get("hangoutLink", "")
#         if not meet_link:
#             continue
#         meetings.append({
#             "event_id":   e.get("id", ""),
#             "title":      e.get("summary", "(no title)"),
#             "start":      e.get("start", {}).get("dateTime", ""),
#             "end":        e.get("end",   {}).get("dateTime", ""),
#             "meet_link":  meet_link,
#             "attendees":  [a.get("email", "") for a in e.get("attendees", [])],
#         })
#         if len(meetings) >= max_results:
#             break

#     return meetings


# @mcp.tool()
# def meet_cancel(event_id: str, calendar_id: str = "primary") -> dict:
#     """
#     Cancel a Google Meet by deleting its calendar event.
#     Attendees will receive a cancellation notification.
#     """
#     get_calendar().events().delete(
#         calendarId=calendar_id,
#         eventId=event_id,
#         sendUpdates="all",
#     ).execute()
#     return {"cancelled": True, "event_id": event_id}


# @mcp.tool()
# def meet_add_attendees(event_id: str, emails: list, calendar_id: str = "primary") -> dict:
#     """
#     Add attendees to an existing Google Meet event and send them the invite + Meet link.
#     """
#     svc     = get_calendar()
#     current = svc.events().get(calendarId=calendar_id, eventId=event_id).execute()
#     existing = [a["email"] for a in current.get("attendees", [])]
#     for email in emails:
#         if email not in existing:
#             current.setdefault("attendees", []).append({"email": email})

#     updated = svc.events().update(
#         calendarId=calendar_id,
#         eventId=event_id,
#         body=current,
#         sendUpdates="all",
#     ).execute()

#     return {
#         "event_id":    event_id,
#         "title":       updated.get("summary", ""),
#         "meet_link":   updated.get("hangoutLink", ""),
#         "invited":     emails,
#         "all_attendees": [a.get("email", "") for a in updated.get("attendees", [])],
#     }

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

# import requests as _requests

# META_ACCESS_TOKEN    = os.environ.get("META_ACCESS_TOKEN", "")
# META_PAGE_ID         = os.environ.get("META_PAGE_ID", "")
# INSTAGRAM_ACCOUNT_ID = os.environ.get("INSTAGRAM_ACCOUNT_ID", "")
# META_BASE            = "https://graph.facebook.com/v19.0"

# # Cache for page token — fetched fresh on first use
# _page_token_cache = None


# def _get_page_token() -> str:
#     """
#     Always fetch a fresh page token using the user token + direct page access.
#     This is more reliable than storing META_PAGE_TOKEN as an env variable.
#     Caches the result for the session.
#     """
#     global _page_token_cache
#     if _page_token_cache:
#         return _page_token_cache
#     if not META_ACCESS_TOKEN or not META_PAGE_ID:
#         raise ValueError("META_ACCESS_TOKEN and META_PAGE_ID env variables must be set.")
#     r = _requests.get(f"{META_BASE}/{META_PAGE_ID}", params={
#         "fields":       "access_token",
#         "access_token": META_ACCESS_TOKEN,
#     })
#     token = r.json().get("access_token", "")
#     if not token:
#         raise ValueError(f"Could not fetch page token. Response: {r.json()}")
#     _page_token_cache = token
#     return token


# def _meta_get(endpoint: str, params: dict = None, token: str = None) -> dict:
#     """Make a GET request to the Meta Graph API."""
#     params = params or {}
#     params["access_token"] = token or _get_page_token()
#     r = _requests.get(f"{META_BASE}/{endpoint}", params=params)
#     return r.json()


# def _meta_post(endpoint: str, data: dict = None, token: str = None) -> dict:
#     """Make a POST request to the Meta Graph API."""
#     data = data or {}
#     data["access_token"] = token or _get_page_token()
#     r = _requests.post(f"{META_BASE}/{endpoint}", data=data)
#     return r.json()


# def _meta_delete(endpoint: str, token: str = None) -> dict:
#     """Make a DELETE request to the Meta Graph API."""
#     r = _requests.delete(f"{META_BASE}/{endpoint}", params={
#         "access_token": token or _get_page_token()
#     })
#     return r.json()


# def _check_meta_env():
#     """Raise if required env variables are missing."""
#     if not META_ACCESS_TOKEN:
#         raise ValueError("META_ACCESS_TOKEN env variable not set.")
#     if not META_PAGE_ID:
#         raise ValueError("META_PAGE_ID env variable not set.")


# # ── FACEBOOK PAGE ─────────────────────────────────────────────────────────────

# @mcp.tool()
# def fb_get_page_info() -> dict:
#     """Get details about your Facebook Page — name, followers, category, about."""
#     _check_meta_env()
#     return _meta_get(META_PAGE_ID, {
#         "fields": "id,name,about,category,fan_count,followers_count,website,phone,emails,link"
#     })


# @mcp.tool()
# def fb_list_posts(max_results: int = 10) -> list:
#     """List recent posts on your Facebook Page."""
#     _check_meta_env()
#     result = _meta_get(f"{META_PAGE_ID}/posts", {
#         "fields": "id,message,story,created_time,permalink_url,full_picture,likes.summary(true),comments.summary(true)",
#         "limit":  max_results,
#     })
#     return result.get("data", [])


# @mcp.tool()
# def fb_create_post(message: str, link: str = None) -> dict:
#     """
#     Create a new post on your Facebook Page.
#     message: the text content of the post.
#     link: optional URL to attach to the post.
#     """
#     _check_meta_env()
#     data = {"message": message}
#     if link:
#         data["link"] = link
#     return _meta_post(f"{META_PAGE_ID}/feed", data)


# @mcp.tool()
# def fb_delete_post(post_id: str) -> dict:
#     """Delete a post from your Facebook Page by its post ID."""
#     _check_meta_env()
#     return _meta_delete(post_id)


# @mcp.tool()
# def fb_get_post(post_id: str) -> dict:
#     """Get details of a specific Facebook post including likes and comments."""
#     _check_meta_env()
#     return _meta_get(post_id, {
#         "fields": "id,message,created_time,permalink_url,full_picture,likes.summary(true),comments.summary(true),shares"
#     })


# @mcp.tool()
# def fb_list_comments(post_id: str, max_results: int = 20) -> list:
#     """List comments on a Facebook post."""
#     _check_meta_env()
#     result = _meta_get(f"{post_id}/comments", {
#         "fields": "id,message,from,created_time,like_count",
#         "limit":  max_results,
#     })
#     return result.get("data", [])


# @mcp.tool()
# def fb_reply_to_comment(comment_id: str, message: str) -> dict:
#     """Reply to a comment on a Facebook post."""
#     _check_meta_env()
#     return _meta_post(f"{comment_id}/comments", {"message": message})


# @mcp.tool()
# def fb_like_post(post_id: str) -> dict:
#     """Like a Facebook post."""
#     _check_meta_env()
#     return _meta_post(f"{post_id}/likes")


# @mcp.tool()
# def fb_get_page_insights(metric: str = "page_impressions,page_engaged_users,page_fans", period: str = "day") -> dict:
#     """
#     Get analytics/insights for your Facebook Page.
#     metric: comma-separated metrics e.g.
#       'page_impressions'       — total reach
#       'page_engaged_users'     — people who engaged
#       'page_fans'              — total page likes
#       'page_views_total'       — page views
#       'page_post_engagements'  — post engagements
#     period: 'day', 'week', 'month', 'lifetime'
#     """
#     _check_meta_env()
#     return _meta_get(f"{META_PAGE_ID}/insights", {
#         "metric": metric,
#         "period": period,
#     })


# @mcp.tool()
# def fb_send_message(recipient_id: str, message: str) -> dict:
#     """
#     Send a Messenger message from your Page to a user.
#     recipient_id: the Facebook user ID of the recipient.
#     Note: user must have messaged your Page first (24-hour messaging window rule).
#     """
#     _check_meta_env()
#     return _meta_post(f"{META_PAGE_ID}/messages", {
#         "recipient": f'{{"id":"{recipient_id}"}}',
#         "message":   f'{{"text":"{message}"}}',
#     })


# @mcp.tool()
# def fb_get_conversations() -> list:
#     """Get recent Messenger conversations on your Facebook Page."""
#     _check_meta_env()
#     result = _meta_get(f"{META_PAGE_ID}/conversations", {
#         "fields": "id,participants,updated_time,message_count,unread_count"
#     })
#     return result.get("data", [])


# @mcp.tool()
# def fb_get_conversation_messages(conversation_id: str, max_results: int = 20) -> list:
#     """Get messages in a specific Messenger conversation."""
#     _check_meta_env()
#     result = _meta_get(f"{conversation_id}/messages", {
#         "fields": "id,message,from,created_time",
#         "limit":  max_results,
#     })
#     return result.get("data", [])


# # ── INSTAGRAM ─────────────────────────────────────────────────────────────────

# @mcp.tool()
# def ig_get_profile() -> dict:
#     """Get your Instagram Business account profile details."""
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
#     return _meta_get(INSTAGRAM_ACCOUNT_ID, {
#         "fields": "id,name,username,biography,followers_count,follows_count,media_count,profile_picture_url,website"
#     })


# @mcp.tool()
# def ig_list_posts(max_results: int = 10) -> list:
#     """List recent posts on your Instagram account."""
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
#     result = _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/media", {
#         "fields": "id,caption,media_type,media_url,permalink,thumbnail_url,timestamp,like_count,comments_count",
#         "limit":  max_results,
#     })
#     return result.get("data", [])


# @mcp.tool()
# def ig_get_post(media_id: str) -> dict:
#     """Get details of a specific Instagram post."""
#     return _meta_get(media_id, {
#         "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count"
#     })


# @mcp.tool()
# def ig_create_photo_post(image_url: str, caption: str = "") -> dict:
#     """
#     Create a new Instagram photo post.
#     image_url: publicly accessible URL of the image to post.
#     caption: post caption text (can include hashtags).
#     Note: image must be publicly accessible via HTTPS.
#     """
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")

#     # Step 1: Create media container
#     container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
#         "image_url": image_url,
#         "caption":   caption,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create media container", "details": container}

#     # Step 2: Publish the container
#     result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
#         "creation_id": container_id,
#     })
#     return {"published": True, "media_id": result.get("id"), "container_id": container_id}


# @mcp.tool()
# def ig_create_video_post(video_url: str, caption: str = "") -> dict:
#     """
#     Create a new Instagram video/Reel post.
#     video_url: publicly accessible URL of the video to post.
#     caption: post caption text.
#     """
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")

#     container = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media", {
#         "video_url":  video_url,
#         "caption":    caption,
#         "media_type": "REELS",
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create video container", "details": container}

#     result = _meta_post(f"{INSTAGRAM_ACCOUNT_ID}/media_publish", {
#         "creation_id": container_id,
#     })
#     return {"published": True, "media_id": result.get("id"), "container_id": container_id}


# @mcp.tool()
# def ig_list_comments(media_id: str, max_results: int = 20) -> list:
#     """List comments on an Instagram post."""
#     result = _meta_get(f"{media_id}/comments", {
#         "fields": "id,text,username,timestamp,like_count,replies",
#         "limit":  max_results,
#     })
#     return result.get("data", [])


# @mcp.tool()
# def ig_reply_to_comment(comment_id: str, message: str) -> dict:
#     """Reply to a comment on an Instagram post."""
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
#     return _meta_post(f"{comment_id}/replies", {"message": message})


# @mcp.tool()
# def ig_delete_comment(comment_id: str) -> dict:
#     """Delete a comment on your Instagram post."""
#     return _meta_delete(comment_id)


# @mcp.tool()
# def ig_get_insights(media_id: str) -> dict:
#     """
#     Get insights/analytics for a specific Instagram post.
#     Returns impressions, reach, likes, comments, shares, saves.
#     """
#     return _meta_get(f"{media_id}/insights", {
#         "metric": "impressions,reach,likes,comments,shares,saved,total_interactions"
#     })


# @mcp.tool()
# def ig_get_account_insights(period: str = "day", days: int = 7) -> dict:
#     """
#     Get account-level Instagram insights.
#     period: 'day', 'week', 'month'
#     days: how many days of data to retrieve (max 30)
#     """
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
#     import time
#     since = int(time.time()) - (days * 86400)
#     return _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/insights", {
#         "metric": "impressions,reach,profile_views,follower_count,accounts_engaged",
#         "period": period,
#         "since":  since,
#     })


# @mcp.tool()
# def ig_get_mentions() -> list:
#     """Get posts and comments where your Instagram account is mentioned."""
#     if not INSTAGRAM_ACCOUNT_ID:
#         raise ValueError("INSTAGRAM_ACCOUNT_ID env variable not set.")
#     result = _meta_get(f"{INSTAGRAM_ACCOUNT_ID}/tags", {
#         "fields": "id,caption,media_type,permalink,timestamp"
#     })
#     return result.get("data", [])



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

# import urllib.request
# import urllib.parse
# import json as _json

# THREADS_BASE = "https://graph.threads.net/v1.0"


# def _threads_token() -> str:
#     t = os.environ.get("THREAD_ACCESS_TOKEN", "")
#     if not t:
#         raise ValueError("THREAD_ACCESS_TOKEN not set. Run threads_get_token.py first.")
#     return t


# def _threads_uid() -> str:
#     uid = os.environ.get("THREAD_USER_ID", "")
#     if not uid:
#         raise ValueError("THREAD_USER_ID not set. Run threads_get_token.py first.")
#     return uid


# def _threads_get(endpoint: str, params: dict = None) -> dict:
#     p = {"access_token": _threads_token()}
#     if params:
#         p.update(params)
#     url = f"{THREADS_BASE}/{endpoint}?{urllib.parse.urlencode(p)}"
#     with urllib.request.urlopen(url) as resp:
#         return _json.loads(resp.read())


# def _threads_post(endpoint: str, data: dict = None) -> dict:
#     payload = {"access_token": _threads_token()}
#     if data:
#         payload.update(data)
#     encoded = urllib.parse.urlencode(payload).encode()
#     req = urllib.request.Request(f"{THREADS_BASE}/{endpoint}", data=encoded, method="POST")
#     with urllib.request.urlopen(req) as resp:
#         return _json.loads(resp.read())


# def _threads_delete(endpoint: str) -> dict:
#     params = urllib.parse.urlencode({"access_token": _threads_token()})
#     req = urllib.request.Request(f"{THREADS_BASE}/{endpoint}?{params}", method="DELETE")
#     with urllib.request.urlopen(req) as resp:
#         return _json.loads(resp.read())


# def _fmt_thread(p: dict) -> dict:
#     return {
#         "post_id":    p.get("id", ""),
#         "text":       p.get("text", ""),
#         "media_type": p.get("media_type", ""),
#         "timestamp":  p.get("timestamp", ""),
#         "permalink":  p.get("permalink", ""),
#         "username":   p.get("username", ""),
#         "like_count": p.get("like_count", 0),
#         "reply_count": p.get("reply_count", 0),
#         "repost_count": p.get("repost_count", 0),
#     }


# # ── PROFILE ───────────────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_get_profile() -> dict:
#     """Get your Threads profile: username, name, bio, and profile picture."""
#     uid    = _threads_uid()
#     result = _threads_get(uid, {
#         "fields": "id,username,name,threads_profile_picture_url,threads_biography"
#     })
#     return {
#         "user_id":  result.get("id", ""),
#         "username": result.get("username", ""),
#         "name":     result.get("name", ""),
#         "bio":      result.get("threads_biography", ""),
#         "picture":  result.get("threads_profile_picture_url", ""),
#     }


# # ── PUBLISH ───────────────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_post_text(text: str) -> dict:
#     """
#     Post a text-only thread to your Threads account.
#     text: the content of your post (max 500 characters).
#     """
#     uid = _threads_uid()

#     # Step 1: Create media container
#     container = _threads_post(f"{uid}/threads", {
#         "media_type": "TEXT",
#         "text":       text,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create thread container", "detail": container}

#     # Step 2: Publish container
#     result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
#     return {
#         "published": True,
#         "post_id":   result.get("id", ""),
#         "text":      text,
#     }


# @mcp.tool()
# def threads_post_image(image_url: str, text: str = "") -> dict:
#     """
#     Post an image thread.
#     image_url: publicly accessible direct URL to image (jpg/png/gif/webp).
#     text: optional caption (max 500 characters).
#     """
#     uid = _threads_uid()

#     container = _threads_post(f"{uid}/threads", {
#         "media_type": "IMAGE",
#         "image_url":  image_url,
#         "text":       text,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create image container", "detail": container}

#     result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
#     return {
#         "published": True,
#         "post_id":   result.get("id", ""),
#         "text":      text,
#         "image_url": image_url,
#     }


# @mcp.tool()
# def threads_post_video(video_url: str, text: str = "") -> dict:
#     """
#     Post a video thread.
#     video_url: publicly accessible direct URL to video (mp4).
#     text: optional caption (max 500 characters).
#     """
#     uid = _threads_uid()

#     container = _threads_post(f"{uid}/threads", {
#         "media_type": "VIDEO",
#         "video_url":  video_url,
#         "text":       text,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create video container", "detail": container}

#     result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
#     return {
#         "published": True,
#         "post_id":   result.get("id", ""),
#         "text":      text,
#         "video_url": video_url,
#     }


# @mcp.tool()
# def threads_post_carousel(items: list, text: str = "") -> dict:
#     """
#     Post a carousel (multiple images/videos) thread.
#     items: list of dicts, each with 'type' ('IMAGE' or 'VIDEO') and 'url'.
#       e.g. [{'type': 'IMAGE', 'url': 'https://...'}, {'type': 'IMAGE', 'url': 'https://...'}]
#     text: optional caption for the carousel.
#     Max 20 items per carousel.
#     """
#     uid = _threads_uid()

#     # Step 1: Create individual item containers
#     child_ids = []
#     for item in items[:20]:
#         media_type = item.get("type", "IMAGE").upper()
#         url_key    = "video_url" if media_type == "VIDEO" else "image_url"
#         child = _threads_post(f"{uid}/threads", {
#             "media_type":    media_type,
#             "is_carousel_item": True,
#             url_key:         item["url"],
#         })
#         if "id" not in child:
#             return {"error": f"Failed to create carousel item", "detail": child}
#         child_ids.append(child["id"])

#     # Step 2: Create carousel container
#     container = _threads_post(f"{uid}/threads", {
#         "media_type":   "CAROUSEL",
#         "children":     ",".join(child_ids),
#         "text":         text,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create carousel container", "detail": container}

#     # Step 3: Publish
#     result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
#     return {
#         "published":   True,
#         "post_id":     result.get("id", ""),
#         "text":        text,
#         "item_count":  len(child_ids),
#     }


# # ── READ POSTS ────────────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_list_my_posts(max_results: int = 10) -> list:
#     """List your recent Threads posts with text, timestamp, likes and replies."""
#     uid    = _threads_uid()
#     result = _threads_get(f"{uid}/threads", {
#         "fields":   "id,text,media_type,timestamp,permalink,like_count,reply_count,repost_count",
#         "limit":    max_results,
#     })
#     return [_fmt_thread(p) for p in result.get("data", [])]


# @mcp.tool()
# def threads_get_post(post_id: str) -> dict:
#     """Get full details of a specific post by its ID."""
#     result = _threads_get(post_id, {
#         "fields": "id,text,media_type,timestamp,permalink,like_count,reply_count,repost_count,username"
#     })
#     return _fmt_thread(result)


# @mcp.tool()
# def threads_get_replies(post_id: str, max_results: int = 20) -> list:
#     """Get all replies to a specific post."""
#     result = _threads_get(f"{post_id}/replies", {
#         "fields": "id,text,timestamp,username,permalink,like_count",
#         "limit":  max_results,
#     })
#     return [_fmt_thread(r) for r in result.get("data", [])]


# @mcp.tool()
# def threads_get_conversation(post_id: str) -> list:
#     """
#     Get the full conversation thread (post + all nested replies).
#     Returns the entire reply tree for a post.
#     """
#     result = _threads_get(f"{post_id}/conversation", {
#         "fields": "id,text,timestamp,username,permalink,like_count,reply_count",
#     })
#     return [_fmt_thread(r) for r in result.get("data", [])]


# # ── REPLY & INTERACT ──────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_reply(post_id: str, text: str) -> dict:
#     """
#     Reply to a thread post.
#     post_id: the ID of the post to reply to.
#     text: your reply text (max 500 characters).
#     """
#     uid = _threads_uid()

#     container = _threads_post(f"{uid}/threads", {
#         "media_type":      "TEXT",
#         "text":            text,
#         "reply_to_id":     post_id,
#     })
#     container_id = container.get("id")
#     if not container_id:
#         return {"error": "Failed to create reply container", "detail": container}

#     result = _threads_post(f"{uid}/threads_publish", {"creation_id": container_id})
#     return {
#         "published":    True,
#         "reply_id":     result.get("id", ""),
#         "replied_to":   post_id,
#         "text":         text,
#     }


# @mcp.tool()
# def threads_delete_post(post_id: str) -> dict:
#     """Permanently delete one of your Threads posts."""
#     result = _threads_delete(post_id)
#     return {
#         "deleted": result.get("success", False),
#         "post_id": post_id,
#     }


# @mcp.tool()
# def threads_manage_reply(reply_id: str, action: str) -> dict:
#     """
#     Manage a reply on your post.
#     action: 'hide' to hide the reply, 'unhide' to show it again.
#     """
#     result = _threads_post(f"{reply_id}/manage_reply", {
#         "hide": "true" if action == "hide" else "false",
#     })
#     return {
#         "reply_id": reply_id,
#         "action":   action,
#         "success":  result.get("success", False),
#     }


# # ── INSIGHTS ──────────────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_get_post_insights(post_id: str) -> dict:
#     """
#     Get engagement metrics for a specific post:
#     views, likes, replies, reposts, quotes.
#     """
#     result = _threads_get(f"{post_id}/insights", {
#         "metric": "views,likes,replies,reposts,quotes",
#     })
#     insights = {}
#     for item in result.get("data", []):
#         insights[item["name"]] = item.get("values", [{}])[0].get("value", 0)
#     return {"post_id": post_id, "insights": insights}


# @mcp.tool()
# def threads_get_account_insights(
#     period: str = "day",
#     since: str = None,
#     until: str = None,
# ) -> dict:
#     """
#     Get account-level analytics.
#     period: 'day', 'week', 'days_28', 'month', 'lifetime'
#     since / until: optional date range 'YYYY-MM-DD'
#     Metrics: views, likes, replies, reposts, quotes, followers_count.
#     """
#     uid    = _threads_uid()
#     params = {
#         "metric": "views,likes,replies,reposts,quotes,followers_count",
#         "period": period,
#     }
#     if since:
#         import time, datetime as _dtlib
#         params["since"] = int(time.mktime(_dtlib.datetime.strptime(since, "%Y-%m-%d").timetuple()))
#     if until:
#         import time, datetime as _dtlib
#         params["until"] = int(time.mktime(_dtlib.datetime.strptime(until, "%Y-%m-%d").timetuple()))

#     result   = _threads_get(f"{uid}/threads_insights", params)
#     insights = {}
#     for item in result.get("data", []):
#         insights[item["name"]] = item.get("values", [{}])[0].get("value", 0)
#     return {"period": period, "insights": insights}


# # ── SEARCH & MENTIONS ─────────────────────────────────────────────────────────

# @mcp.tool()
# def threads_search(keyword: str, max_results: int = 20) -> list:
#     """
#     Search public Threads posts by keyword.
#     Returns matching posts with text, username, and timestamp.
#     """
#     result = _threads_get("threads", {
#         "q":      keyword,
#         "fields": "id,text,timestamp,username,permalink,like_count,reply_count",
#         "limit":  max_results,
#     })
#     return [_fmt_thread(p) for p in result.get("data", [])]


# @mcp.tool()
# def threads_get_mentions(max_results: int = 20) -> list:
#     """Get recent posts where you have been mentioned (@yourusername)."""
#     uid    = _threads_uid()
#     result = _threads_get(f"{uid}/threads", {
#         "fields":   "id,text,timestamp,username,permalink,like_count",
#         "limit":    max_results,
#         "mentioned_user_id": uid,
#     })
#     return [_fmt_thread(p) for p in result.get("data", [])]



# ══════════════════════════════════════════════════════════════════════════════
# LINKEDIN
# ══════════════════════════════════════════════════════════════════════════════
# Auth: OAuth2 via linkedin_auth.py — generates tokens\linkedin_token.json
# Setup:
#   1. pip install requests python-dotenv
#   2. Set in .env: LINKEDIN_CLIENT_ID, LINKEDIN_PRIMARY_CLIENT_SECRET
#   3. Run linkedin_auth.py once → tokens\linkedin_token.json
# ══════════════════════════════════════════════════════════════════════════════
 
# import json
# import time
# import requests as _requests
 
# LINKEDIN_TOKEN_FILE = r"tokens\linkedin_token.json"
# LINKEDIN_V2         = "https://api.linkedin.com/v2"
# LINKEDIN_USERINFO   = "https://api.linkedin.com/v2/userinfo"
# LINKEDIN_UGC        = "https://api.linkedin.com/v2/ugcPosts"
 
 
# def _get_linkedin_token() -> str:
#     """Load access token, raise clearly if missing or expired."""
#     if not os.path.exists(LINKEDIN_TOKEN_FILE):
#         raise FileNotFoundError(
#             "LinkedIn token not found. Run linkedin_auth.py first."
#         )
#     with open(LINKEDIN_TOKEN_FILE) as f:
#         data = json.load(f)
#     obtained_at = data.get("obtained_at", 0)
#     expires_in  = data.get("expires_in", 0)
#     if obtained_at and expires_in:
#         elapsed = int(time.time()) - obtained_at
#         if elapsed >= expires_in:
#             raise ValueError(
#                 f"LinkedIn token expired. Run linkedin_auth.py again."
#             )
#     return data["access_token"]
 
 
# def _li_headers() -> dict:
#     return {
#         "Authorization":               f"Bearer {_get_linkedin_token()}",
#         "Content-Type":                "application/json",
#         "X-Restli-Protocol-Version":   "2.0.0",
#     }
 
 
# def _li_person_urn() -> str:
#     """Get the current user's LinkedIn person URN."""
#     resp = _requests.get(LINKEDIN_USERINFO, headers=_li_headers())
#     resp.raise_for_status()
#     sub = resp.json().get("sub", "")
#     return f"urn:li:person:{sub}"
 
 
# # ── PROFILE ───────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def linkedin_get_profile() -> dict:
#     """
#     Get your own LinkedIn profile: name, email, picture, and LinkedIn ID.
#     """
#     resp = _requests.get(LINKEDIN_USERINFO, headers=_li_headers())
#     resp.raise_for_status()
#     d = resp.json()
#     return {
#         "linkedin_id": d.get("sub", ""),
#         "name":        d.get("name", ""),
#         "first_name":  d.get("given_name", ""),
#         "last_name":   d.get("family_name", ""),
#         "email":       d.get("email", ""),
#         "picture_url": d.get("picture", ""),
#     }
 
 
# # ── POSTS ─────────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def linkedin_create_post(text: str, visibility: str = "PUBLIC") -> dict:
#     """
#     Create a text post on your LinkedIn profile.
#     text: content of your post (line breaks supported).
#     visibility: 'PUBLIC' (everyone) or 'CONNECTIONS' (connections only).
#     """
#     author = _li_person_urn()
#     body   = {
#         "author":         author,
#         "lifecycleState": "PUBLISHED",
#         "specificContent": {
#             "com.linkedin.ugc.ShareContent": {
#                 "shareCommentary":    {"text": text},
#                 "shareMediaCategory": "NONE",
#             }
#         },
#         "visibility": {
#             "com.linkedin.ugc.MemberNetworkVisibility": visibility
#         },
#     }
#     resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
#     resp.raise_for_status()
#     post_id = resp.headers.get("x-restli-id", "")
#     return {
#         "created":    True,
#         "post_id":    post_id,
#         "visibility": visibility,
#         "text_preview": text[:120] + "..." if len(text) > 120 else text,
#         "post_url":   f"https://www.linkedin.com/feed/update/{post_id}",
#     }
 
 
# @mcp.tool()
# def linkedin_create_post_with_link(
#     text: str,
#     url: str,
#     url_title: str = "",
#     url_description: str = "",
#     visibility: str = "PUBLIC",
# ) -> dict:
#     """
#     Create a LinkedIn post that includes a link/article preview.
#     text: post caption.
#     url: the article or webpage URL to share.
#     url_title: title shown in the link preview card.
#     url_description: description shown in the link preview card.
#     """
#     author = _li_person_urn()
#     media  = {
#         "status":      "READY",
#         "originalUrl": url,
#     }
#     if url_title:       media["title"]       = {"text": url_title}
#     if url_description: media["description"] = {"text": url_description}
 
#     body = {
#         "author":         author,
#         "lifecycleState": "PUBLISHED",
#         "specificContent": {
#             "com.linkedin.ugc.ShareContent": {
#                 "shareCommentary":    {"text": text},
#                 "shareMediaCategory": "ARTICLE",
#                 "media":              [media],
#             }
#         },
#         "visibility": {
#             "com.linkedin.ugc.MemberNetworkVisibility": visibility
#         },
#     }
#     resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
#     resp.raise_for_status()
#     post_id = resp.headers.get("x-restli-id", "")
#     return {
#         "created":      True,
#         "post_id":      post_id,
#         "url":          url,
#         "text_preview": text[:120] + "..." if len(text) > 120 else text,
#         "post_url":     f"https://www.linkedin.com/feed/update/{post_id}",
#     }
 
 
# @mcp.tool()
# def linkedin_get_my_posts(count: int = 10) -> list:
#     """
#     Get your most recent LinkedIn posts.
#     """
#     author  = _li_person_urn()
#     encoded = _requests.utils.quote(author, safe="")
#     resp    = _requests.get(
#         f"{LINKEDIN_V2}/ugcPosts",
#         headers=_li_headers(),
#         params={"q": "authors", "authors": f"List({author})", "count": count},
#     )
#     resp.raise_for_status()
#     posts = []
#     for p in resp.json().get("elements", []):
#         content  = p.get("specificContent", {}).get("com.linkedin.ugc.ShareContent", {})
#         text     = content.get("shareCommentary", {}).get("text", "")
#         posts.append({
#             "post_id":    p.get("id", ""),
#             "text":       text[:200],
#             "visibility": p.get("visibility", {}).get("com.linkedin.ugc.MemberNetworkVisibility", ""),
#             "created_at": p.get("created", {}).get("time", ""),
#             "post_url":   f"https://www.linkedin.com/feed/update/{p.get('id', '')}",
#         })
#     return posts
 
 
# @mcp.tool()
# def linkedin_delete_post(post_id: str) -> dict:
#     """
#     Delete one of your LinkedIn posts by its post ID.
#     post_id: the ID returned by linkedin_create_post or linkedin_get_my_posts.
#     """
#     encoded = _requests.utils.quote(post_id, safe="")
#     resp    = _requests.delete(
#         f"{LINKEDIN_V2}/ugcPosts/{encoded}",
#         headers=_li_headers(),
#     )
#     resp.raise_for_status()
#     return {"deleted": True, "post_id": post_id}
 
 
# # ── COMPANY PAGE ──────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def linkedin_get_company_pages() -> list:
#     """
#     List all LinkedIn company pages you are an admin of.
#     Returns company name, ID, and URN — needed for posting on behalf of a page.
#     """
#     resp = _requests.get(
#         f"{LINKEDIN_V2}/organizationAcls",
#         headers=_li_headers(),
#         params={
#             "q":          "roleAssignee",
#             "role":       "ADMINISTRATOR",
#             "projection": "(elements*(organization~(id,localizedName,vanityName)))",
#         },
#     )
#     resp.raise_for_status()
#     pages = []
#     for el in resp.json().get("elements", []):
#         org = el.get("organization~", {})
#         pages.append({
#             "company_id":  org.get("id", ""),
#             "company_urn": f"urn:li:organization:{org.get('id', '')}",
#             "name":        org.get("localizedName", ""),
#             "vanity_name": org.get("vanityName", ""),
#             "page_url":    f"https://www.linkedin.com/company/{org.get('vanityName', '')}",
#         })
#     return pages
 
 
# @mcp.tool()
# def linkedin_post_as_company(
#     company_urn: str,
#     text: str,
#     visibility: str = "PUBLIC",
# ) -> dict:
#     """
#     Post on a LinkedIn company page you manage.
#     company_urn: from linkedin_get_company_pages() e.g. 'urn:li:organization:12345'
#     """
#     body = {
#         "author":         company_urn,
#         "lifecycleState": "PUBLISHED",
#         "specificContent": {
#             "com.linkedin.ugc.ShareContent": {
#                 "shareCommentary":    {"text": text},
#                 "shareMediaCategory": "NONE",
#             }
#         },
#         "visibility": {
#             "com.linkedin.ugc.MemberNetworkVisibility": visibility
#         },
#     }
#     resp = _requests.post(LINKEDIN_UGC, headers=_li_headers(), json=body)
#     resp.raise_for_status()
#     post_id = resp.headers.get("x-restli-id", "")
#     return {
#         "created":      True,
#         "post_id":      post_id,
#         "company_urn":  company_urn,
#         "text_preview": text[:120] + "..." if len(text) > 120 else text,
#         "post_url":     f"https://www.linkedin.com/feed/update/{post_id}",
#     }
 
 
# # ── ENGAGEMENT ────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def linkedin_get_post_stats(post_id: str) -> dict:
#     """
#     Get like count and comment count for one of your posts.
#     post_id: from linkedin_create_post or linkedin_get_my_posts.
#     """
#     encoded = _requests.utils.quote(post_id, safe="")
#     resp    = _requests.get(
#         f"{LINKEDIN_V2}/socialActions/{encoded}",
#         headers=_li_headers(),
#     )
#     resp.raise_for_status()
#     d = resp.json()
#     return {
#         "post_id":       post_id,
#         "like_count":    d.get("likesSummary",    {}).get("totalLikes",                0),
#         "comment_count": d.get("commentsSummary", {}).get("totalFirstLevelComments",   0),
#         "liked_by_me":   d.get("likesSummary",    {}).get("likedByCurrentUser",        False),
#     }
 

# # ══════════════════════════════════════════════════════════════════════════════
# # SLACK
# # ══════════════════════════════════════════════════════════════════════════════
# # Setup:
# #   1. pip install slack-sdk python-dotenv
# #   2. Add to .env: SLACK_BOT_USER_OAUTH_TOKEN=xoxb-...
# # ══════════════════════════════════════════════════════════════════════════════
 
# def get_slack():
#     """Return a Slack WebClient using the bot token from .env."""
#     try:
#         from dotenv import load_dotenv
#         load_dotenv()
#     except ImportError:
#         pass
#     from slack_sdk import WebClient
#     token = os.environ.get("SLACK_BOT_USER_OAUTH_TOKEN", "")
#     if not token:
#         raise ValueError(
#             "SLACK_BOT_USER_OAUTH_TOKEN not set. "
#             "Add it to your .env file or environment variables."
#         )
#     return WebClient(token=token)
 
 
# def _channel_id(client, name_or_id: str) -> str:
#     """Resolve a channel name like '#general' or 'general' to its ID."""
#     if name_or_id.startswith("C") and len(name_or_id) > 8:
#         return name_or_id  # already an ID
#     name = name_or_id.lstrip("#")
#     resp = client.conversations_list(limit=200, types="public_channel,private_channel")
#     for ch in resp.get("channels", []):
#         if ch["name"] == name:
#             return ch["id"]
#     raise ValueError(f"Channel not found: {name_or_id}")
 
 
# def _user_id(client, email_or_id: str) -> str:
#     """Resolve an email, @username, display name, or real name to a Slack user ID."""
#     val = email_or_id.lstrip("@")
#     if val.startswith("U") and len(val) > 6:
#         return val
#     if "@" in val:
#         try:
#             resp = client.users_lookupByEmail(email=val)
#             return resp["user"]["id"]
#         except Exception:
#             pass
#     resp = client.users_list(limit=200)
#     needle = val.lower()
#     for u in resp.get("members", []):
#         if u.get("deleted"):
#             continue
#         profile = u.get("profile", {})
#         if any(
#             needle == (field or "").lower()
#             for field in [
#                 u.get("name"),
#                 profile.get("display_name"),
#                 profile.get("real_name"),
#                 u.get("real_name"),
#             ]
#         ):
#             return u["id"]
#     raise ValueError(
#         f"Slack user not found: '{email_or_id}'. "
#         "Try using their email address for best results."
#     )
 
 
# def _resolve_mentions(client, text: str) -> str:
#     """Replace @name patterns with proper Slack <@USER_ID> mentions."""
#     import re
#     def replace_mention(match):
#         name = match.group(1)
#         try:
#             uid = _user_id(client, name)
#             return f"<@{uid}>"
#         except ValueError:
#             return match.group(0)
#     return re.sub(r"@([\w.+-]+)", replace_mention, text)
 
 
# # ── MESSAGING ─────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_send_message(channel: str, text: str) -> dict:
#     """
#     Send a message to a public or private channel.
#     channel: channel name e.g. 'general' or '#general', or channel ID.
#     text: message content. Use @username or @email to mention people e.g. 'Hello @john'.
#     """
#     client       = get_slack()
#     ch_id        = _channel_id(client, channel)
#     resolved     = _resolve_mentions(client, text)
#     resp         = client.chat_postMessage(channel=ch_id, text=resolved)
#     return {
#         "sent":       True,
#         "channel":    channel,
#         "message_ts": resp["ts"],
#         "text":       resolved,
#     }
 
 
# @mcp.tool()
# def slack_send_dm(user: str, text: str) -> dict:
#     """
#     Send a direct message to a user.
#     user: email address (most reliable), display name, or Slack user ID.
#     NOTE: The recipient must be a member of your Slack workspace.
#           DMs appear in their Slack inbox under Direct Messages.
#     """
#     client  = get_slack()
#     user_id = _user_id(client, user)
#     # conversations_open creates or reopens a DM channel
#     resp    = client.conversations_open(users=[user_id])
#     dm_id   = resp["channel"]["id"]
#     already_open = resp["channel"].get("is_open", False)
#     msg     = client.chat_postMessage(channel=dm_id, text=text)
#     return {
#         "sent":        True,
#         "to":          user,
#         "user_id":     user_id,
#         "dm_channel":  dm_id,
#         "message_ts":  msg["ts"],
#         "text":        text,
#         "note": (
#             "Message delivered to their Slack DM inbox. "
#             "They will see it under Direct Messages in Slack."
#         ),
#     }
 
 
# @mcp.tool()
# def slack_send_group_dm(users: list, text: str) -> dict:
#     """
#     Send a message to a group DM with multiple users.
#     users: list of emails, display names, or user IDs.
#     """
#     client   = get_slack()
#     user_ids = [_user_id(client, u) for u in users]
#     resp     = client.conversations_open(users=user_ids)
#     dm_id    = resp["channel"]["id"]
#     msg      = client.chat_postMessage(channel=dm_id, text=text)
#     return {
#         "sent":       True,
#         "to":         users,
#         "message_ts": msg["ts"],
#         "text":       text,
#     }
 
 
# @mcp.tool()
# def slack_mention_user(user: str, channel: str, message: str) -> dict:
#     """
#     Send a message to a channel that explicitly mentions/tags a user.
#     user: email, display name, or Slack user ID of the person to mention.
#     channel: channel to post in e.g. 'general'
#     message: the rest of the message after the mention.
#     e.g. user='john@company.com', message='can you review the report?' 
#          → posts: '@John can you review the report?'
#     """
#     client  = get_slack()
#     user_id = _user_id(client, user)
#     ch_id   = _channel_id(client, channel)
#     text    = f"<@{user_id}> {message}"
#     resp    = client.chat_postMessage(channel=ch_id, text=text)
#     return {
#         "sent":       True,
#         "channel":    channel,
#         "mentioned":  user,
#         "user_id":    user_id,
#         "message_ts": resp["ts"],
#         "text":       text,
#     }
 
 
# @mcp.tool()
# def slack_reply_to_message(channel: str, thread_ts: str, text: str) -> dict:
#     """
#     Reply to a message in a thread.
#     channel: channel name or ID.
#     thread_ts: the ts value of the parent message (get it from slack_get_messages).
#     text: supports @mentions e.g. '@john great work!'
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     # Auto-join so bot can post
#     try:
#         client.conversations_join(channel=ch_id)
#     except Exception:
#         pass
#     resolved = _resolve_mentions(client, text)
#     resp     = client.chat_postMessage(channel=ch_id, thread_ts=thread_ts, text=resolved)
#     return {
#         "replied":    True,
#         "channel":    channel,
#         "thread_ts":  thread_ts,
#         "message_ts": resp["ts"],
#         "text":       resolved,
#     }
 
 
# @mcp.tool()
# def slack_reply_in_latest_thread(channel: str, text: str, message_index: int = 0) -> dict:
#     """
#     Reply in the thread of a recent message WITHOUT needing to know thread_ts.
#     Automatically fetches the latest messages and replies to the most recent one.
#     channel: channel name e.g. 'general'
#     text: reply text, supports @mentions.
#     message_index: 0 = most recent message, 1 = second most recent, etc.
#     Use this when the user says 'reply in the same thread' or 'reply to that message'.
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     try:
#         client.conversations_join(channel=ch_id)
#     except Exception:
#         pass
#     # Fetch recent messages to get thread_ts
#     history  = client.conversations_history(channel=ch_id, limit=20)
#     messages = history.get("messages", [])
#     if not messages:
#         return {"error": f"No messages found in #{channel}"}
#     if message_index >= len(messages):
#         message_index = 0
#     parent   = messages[message_index]
#     # Use thread_ts if message is already in a thread, else use its own ts
#     thread_ts = parent.get("thread_ts") or parent.get("ts")
#     resolved  = _resolve_mentions(client, text)
#     resp      = client.chat_postMessage(channel=ch_id, thread_ts=thread_ts, text=resolved)
#     return {
#         "replied":       True,
#         "channel":       channel,
#         "thread_ts":     thread_ts,
#         "parent_text":   parent.get("text", "")[:100],
#         "message_ts":    resp["ts"],
#         "text":          resolved,
#     }
 
 
# @mcp.tool()
# def slack_edit_message(channel: str, message_ts: str, new_text: str) -> dict:
#     """
#     Edit a previously sent message.
#     message_ts: timestamp of the message to edit.
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.chat_update(channel=ch_id, ts=message_ts, text=new_text)
#     return {"edited": True, "channel": channel, "message_ts": message_ts, "new_text": new_text}
 
 
# @mcp.tool()
# def slack_delete_message(channel: str, message_ts: str) -> dict:
#     """Delete a message by its timestamp."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.chat_delete(channel=ch_id, ts=message_ts)
#     return {"deleted": True, "channel": channel, "message_ts": message_ts}
 
 
# @mcp.tool()
# def slack_add_reaction(channel: str, message_ts: str, emoji: str) -> dict:
#     """
#     Add an emoji reaction to a message.
#     emoji: emoji name without colons e.g. 'thumbsup', 'fire', 'white_check_mark'
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.reactions_add(channel=ch_id, timestamp=message_ts, name=emoji)
#     return {"reacted": True, "emoji": emoji, "message_ts": message_ts}
 
 
# @mcp.tool()
# def slack_remove_reaction(channel: str, message_ts: str, emoji: str) -> dict:
#     """Remove an emoji reaction from a message."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.reactions_remove(channel=ch_id, timestamp=message_ts, name=emoji)
#     return {"removed": True, "emoji": emoji, "message_ts": message_ts}
 
 
# # ── READING MESSAGES ──────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_get_messages(channel: str, limit: int = 20) -> list:
#     """
#     Get recent messages from a channel.
#     Returns messages with timestamp (ts), user, text, and reply count.
#     The ts field is used as thread_ts when replying in a thread.
#     Bot auto-joins the channel if not already a member.
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     # Auto-join public channel so bot can read it
#     try:
#         client.conversations_join(channel=ch_id)
#     except Exception:
#         pass  # already a member or private channel — ignore
#     resp = client.conversations_history(channel=ch_id, limit=limit)
#     return [
#         {
#             "ts":        m.get("ts", ""),
#             "user":      m.get("user", m.get("bot_id", "unknown")),
#             "text":      m.get("text", ""),
#             "reply_count": m.get("reply_count", 0),
#             "thread_ts": m.get("thread_ts", m.get("ts", "")),
#             "reactions": [
#                 {"emoji": r["name"], "count": r["count"]}
#                 for r in m.get("reactions", [])
#             ],
#         }
#         for m in resp.get("messages", [])
#     ]
 
 
# @mcp.tool()
# def slack_get_thread_replies(channel: str, thread_ts: str) -> list:
#     """Get all replies in a message thread."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.conversations_replies(channel=ch_id, ts=thread_ts)
#     return [
#         {
#             "ts":   m.get("ts", ""),
#             "user": m.get("user", ""),
#             "text": m.get("text", ""),
#         }
#         for m in resp.get("messages", [])
#     ]
 
 
# @mcp.tool()
# def slack_search_messages(query: str, count: int = 10) -> list:
#     """
#     Search for messages across all channels.
#     query: search terms e.g. 'budget report' or 'from:@john meeting'
#     Note: requires user token scope, may not work with bot-only tokens.
#     """
#     client = get_slack()
#     resp   = client.search_messages(query=query, count=count)
#     matches = resp.get("messages", {}).get("matches", [])
#     return [
#         {
#             "channel":  m.get("channel", {}).get("name", ""),
#             "user":     m.get("username", ""),
#             "text":     m.get("text", ""),
#             "ts":       m.get("ts", ""),
#             "permalink": m.get("permalink", ""),
#         }
#         for m in matches
#     ]
 
 
# # ── CHANNELS ──────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_list_channels(include_private: bool = False) -> list:
#     """
#     List all channels in the workspace.
#     include_private: if True, also lists private channels the bot is a member of.
#     """
#     client = get_slack()
#     types  = "public_channel,private_channel" if include_private else "public_channel"
#     resp   = client.conversations_list(limit=200, types=types)
#     return [
#         {
#             "id":          ch["id"],
#             "name":        ch["name"],
#             "is_private":  ch.get("is_private", False),
#             "is_archived": ch.get("is_archived", False),
#             "members":     ch.get("num_members", 0),
#             "topic":       ch.get("topic", {}).get("value", ""),
#             "purpose":     ch.get("purpose", {}).get("value", ""),
#         }
#         for ch in resp.get("channels", [])
#     ]
 
 
# @mcp.tool()
# def slack_create_channel(name: str, is_private: bool = False) -> dict:
#     """
#     Create a new Slack channel.
#     name: lowercase, no spaces e.g. 'project-alpha'
#     is_private: if True, creates a private channel.
#     """
#     client = get_slack()
#     resp   = client.conversations_create(
#         name=name.lower().replace(" ", "-"),
#         is_private=is_private,
#     )
#     ch = resp["channel"]
#     return {
#         "created":    True,
#         "channel_id": ch["id"],
#         "name":       ch["name"],
#         "is_private": ch.get("is_private", False),
#     }
 
 
# @mcp.tool()
# def slack_archive_channel(channel: str) -> dict:
#     """Archive a channel (makes it read-only and hidden from sidebar)."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_archive(channel=ch_id)
#     return {"archived": True, "channel": channel}
 
 
# @mcp.tool()
# def slack_unarchive_channel(channel: str) -> dict:
#     """Unarchive a previously archived channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_unarchive(channel=ch_id)
#     return {"unarchived": True, "channel": channel}
 
 
# @mcp.tool()
# def slack_set_channel_topic(channel: str, topic: str) -> dict:
#     """Set the topic of a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_setTopic(channel=ch_id, topic=topic)
#     return {"updated": True, "channel": channel, "topic": topic}
 
 
# @mcp.tool()
# def slack_set_channel_purpose(channel: str, purpose: str) -> dict:
#     """Set the purpose/description of a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_setPurpose(channel=ch_id, purpose=purpose)
#     return {"updated": True, "channel": channel, "purpose": purpose}
 
 
# @mcp.tool()
# def slack_get_channel_info(channel: str) -> dict:
#     """Get detailed info about a channel including members, topic, and purpose."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.conversations_info(channel=ch_id)
#     ch     = resp["channel"]
#     return {
#         "id":          ch["id"],
#         "name":        ch["name"],
#         "is_private":  ch.get("is_private", False),
#         "is_archived": ch.get("is_archived", False),
#         "members":     ch.get("num_members", 0),
#         "topic":       ch.get("topic", {}).get("value", ""),
#         "purpose":     ch.get("purpose", {}).get("value", ""),
#         "created":     ch.get("created", ""),
#     }
 
 
# @mcp.tool()
# def slack_join_channel(channel: str) -> dict:
#     """Make the bot join a public channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_join(channel=ch_id)
#     return {"joined": True, "channel": channel}
 
 
# @mcp.tool()
# def slack_leave_channel(channel: str) -> dict:
#     """Make the bot leave a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.conversations_leave(channel=ch_id)
#     return {"left": True, "channel": channel}
 
 
# # ── MEMBERS ───────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_invite_to_channel(channel: str, users: list) -> dict:
#     """
#     Invite one or more users to a channel.
#     users: list of emails, display names, or user IDs.
#     """
#     client   = get_slack()
#     ch_id    = _channel_id(client, channel)
#     user_ids = [_user_id(client, u) for u in users]
#     client.conversations_invite(channel=ch_id, users=user_ids)
#     return {"invited": True, "channel": channel, "users": users}
 
 
# @mcp.tool()
# def slack_kick_from_channel(channel: str, user: str) -> dict:
#     """Remove a user from a channel."""
#     client  = get_slack()
#     ch_id   = _channel_id(client, channel)
#     user_id = _user_id(client, user)
#     client.conversations_kick(channel=ch_id, user=user_id)
#     return {"removed": True, "channel": channel, "user": user}
 
 
# @mcp.tool()
# def slack_list_channel_members(channel: str) -> list:
#     """List all members of a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.conversations_members(channel=ch_id)
#     members = []
#     for uid in resp.get("members", []):
#         try:
#             info = client.users_info(user=uid)
#             u    = info["user"]
#             members.append({
#                 "user_id":      uid,
#                 "name":         u.get("name", ""),
#                 "display_name": u.get("profile", {}).get("display_name", ""),
#                 "real_name":    u.get("real_name", ""),
#                 "email":        u.get("profile", {}).get("email", ""),
#                 "is_bot":       u.get("is_bot", False),
#             })
#         except Exception:
#             members.append({"user_id": uid})
#     return members
 
 
# # ── USERS ─────────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_list_users() -> list:
#     """List all users in the workspace."""
#     client = get_slack()
#     resp   = client.users_list()
#     return [
#         {
#             "user_id":      u["id"],
#             "name":         u.get("name", ""),
#             "display_name": u.get("profile", {}).get("display_name", ""),
#             "real_name":    u.get("real_name", ""),
#             "email":        u.get("profile", {}).get("email", ""),
#             "is_bot":       u.get("is_bot", False),
#             "is_admin":     u.get("is_admin", False),
#             "timezone":     u.get("tz", ""),
#             "status":       u.get("profile", {}).get("status_text", ""),
#         }
#         for u in resp.get("members", [])
#         if not u.get("deleted", False)
#     ]
 
 
# @mcp.tool()
# def slack_get_user_info(user: str) -> dict:
#     """
#     Get detailed info about a user.
#     user: email, display name, or user ID.
#     """
#     client  = get_slack()
#     user_id = _user_id(client, user)
#     resp    = client.users_info(user=user_id)
#     u       = resp["user"]
#     return {
#         "user_id":      u["id"],
#         "name":         u.get("name", ""),
#         "display_name": u.get("profile", {}).get("display_name", ""),
#         "real_name":    u.get("real_name", ""),
#         "email":        u.get("profile", {}).get("email", ""),
#         "phone":        u.get("profile", {}).get("phone", ""),
#         "title":        u.get("profile", {}).get("title", ""),
#         "timezone":     u.get("tz", ""),
#         "is_admin":     u.get("is_admin", False),
#         "is_bot":       u.get("is_bot", False),
#         "status":       u.get("profile", {}).get("status_text", ""),
#         "status_emoji": u.get("profile", {}).get("status_emoji", ""),
#         "dnd_enabled":  False,
#     }
 
 
# @mcp.tool()
# def slack_get_user_dnd(user: str) -> dict:
#     """Check if a user has Do Not Disturb enabled."""
#     client  = get_slack()
#     user_id = _user_id(client, user)
#     resp    = client.dnd_info(user=user_id)
#     return {
#         "user":        user,
#         "dnd_enabled": resp.get("dnd_enabled", False),
#         "next_dnd_start": resp.get("next_dnd_start_ts", ""),
#         "next_dnd_end":   resp.get("next_dnd_end_ts", ""),
#         "snooze_enabled": resp.get("snooze_enabled", False),
#     }
 
 
# # ── FILES ─────────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_upload_file(
#     channel: str,
#     file_path: str,
#     title: str = "",
#     message: str = "",
# ) -> dict:
#     """
#     Upload a file to a Slack channel.
#     file_path: local path to the file e.g. 'C:\\reports\\q3.pdf'
#     """
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     with open(file_path, "rb") as f:
#         resp = client.files_upload_v2(
#             channel=ch_id,
#             file=f,
#             filename=os.path.basename(file_path),
#             title=title or os.path.basename(file_path),
#             initial_comment=message,
#         )
#     return {
#         "uploaded":  True,
#         "channel":   channel,
#         "file_id":   resp.get("file", {}).get("id", ""),
#         "file_name": os.path.basename(file_path),
#         "title":     title,
#     }
 
 
# @mcp.tool()
# def slack_list_files(channel: str = None, count: int = 20) -> list:
#     """
#     List files shared in the workspace or in a specific channel.
#     channel: optional — filter by channel name or ID.
#     """
#     client = get_slack()
#     kwargs = {"count": count}
#     if channel:
#         kwargs["channel"] = _channel_id(client, channel)
#     resp = client.files_list(**kwargs)
#     return [
#         {
#             "file_id":   f["id"],
#             "name":      f.get("name", ""),
#             "title":     f.get("title", ""),
#             "filetype":  f.get("filetype", ""),
#             "size":      f.get("size", 0),
#             "user":      f.get("username", ""),
#             "created":   f.get("created", ""),
#             "url":       f.get("permalink", ""),
#         }
#         for f in resp.get("files", [])
#     ]
 
 
# @mcp.tool()
# def slack_delete_file(file_id: str) -> dict:
#     """Delete a file from Slack by its file ID."""
#     get_slack().files_delete(file=file_id)
#     return {"deleted": True, "file_id": file_id}
 
 
# # ── PINS & BOOKMARKS ──────────────────────────────────────────────────────────
 
# @mcp.tool()
# def slack_pin_message(channel: str, message_ts: str) -> dict:
#     """Pin a message in a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.pins_add(channel=ch_id, timestamp=message_ts)
#     return {"pinned": True, "channel": channel, "message_ts": message_ts}
 
 
# @mcp.tool()
# def slack_unpin_message(channel: str, message_ts: str) -> dict:
#     """Unpin a message from a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.pins_remove(channel=ch_id, timestamp=message_ts)
#     return {"unpinned": True, "channel": channel, "message_ts": message_ts}
 
 
# @mcp.tool()
# def slack_list_pins(channel: str) -> list:
#     """List all pinned messages in a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.pins_list(channel=ch_id)
#     return [
#         {
#             "ts":   item.get("message", {}).get("ts", ""),
#             "user": item.get("message", {}).get("user", ""),
#             "text": item.get("message", {}).get("text", ""),
#         }
#         for item in resp.get("items", [])
#     ]
 
 
# @mcp.tool()
# def slack_add_bookmark(
#     channel: str,
#     title: str,
#     url: str,
#     emoji: str = "",
# ) -> dict:
#     """Add a bookmark to a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.bookmarks_add(
#         channel_id=ch_id,
#         title=title,
#         type="link",
#         link=url,
#         emoji=emoji or None,
#     )
#     return {
#         "added":       True,
#         "channel":     channel,
#         "bookmark_id": resp.get("bookmark", {}).get("id", ""),
#         "title":       title,
#         "url":         url,
#     }
 
 
# @mcp.tool()
# def slack_list_bookmarks(channel: str) -> list:
#     """List all bookmarks in a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     resp   = client.bookmarks_list(channel_id=ch_id)
#     return [
#         {
#             "bookmark_id": b["id"],
#             "title":       b.get("title", ""),
#             "url":         b.get("link", ""),
#             "emoji":       b.get("emoji", ""),
#         }
#         for b in resp.get("bookmarks", [])
#     ]
 
 
# @mcp.tool()
# def slack_remove_bookmark(channel: str, bookmark_id: str) -> dict:
#     """Remove a bookmark from a channel."""
#     client = get_slack()
#     ch_id  = _channel_id(client, channel)
#     client.bookmarks_remove(channel_id=ch_id, bookmark_id=bookmark_id)
#     return {"removed": True, "channel": channel, "bookmark_id": bookmark_id}



# # ══════════════════════════════════════════════════════════════════════════════
 
# # ══════════════════════════════════════════════════════════════════════════════
# # INTERNET BROWSING — Tavily
# # ══════════════════════════════════════════════════════════════════════════════
# # Setup:
# #   1. pip install tavily-python
# #   2. Get API key from https://app.tavily.com
# #   3. Add to .env: TAVILY_API_KEY=tvly-...
# # ══════════════════════════════════════════════════════════════════════════════
 
# def get_tavily():
#     """Return a Tavily client using the API key from .env."""
#     try:
#         from dotenv import load_dotenv
#         load_dotenv()
#     except ImportError:
#         pass
#     from tavily import TavilyClient
#     key = os.environ.get("TAVILY_API_KEY", "")
#     if not key:
#         raise ValueError(
#             "TAVILY_API_KEY not set. "
#             "Get your key at https://app.tavily.com and add it to .env"
#         )
#     return TavilyClient(api_key=key)
 
 
# # ── WEB SEARCH ────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def web_search(query: str, max_results: int = 5, include_answer: bool = True) -> dict:
#     """
#     Search the web for any topic or question.
#     Returns an AI-generated answer plus source links with content snippets.
#     query: what to search e.g. 'best Python frameworks 2025'
#     max_results: number of sources to return (1-10)
#     include_answer: if True, returns a direct AI answer on top of sources
#     """
#     client = get_tavily()
#     resp   = client.search(
#         query=query,
#         max_results=max_results,
#         include_answer=include_answer,
#         include_raw_content=False,
#     )
#     return {
#         "query":        query,
#         "answer":       resp.get("answer", ""),
#         "sources": [
#             {
#                 "title":   r.get("title", ""),
#                 "url":     r.get("url", ""),
#                 "snippet": r.get("content", ""),
#                 "score":   round(r.get("score", 0), 3),
#             }
#             for r in resp.get("results", [])
#         ],
#         "result_count": len(resp.get("results", [])),
#     }
 
 
# @mcp.tool()
# def web_search_detailed(query: str, max_results: int = 5) -> dict:
#     """
#     Deep web search that returns full page content from each result (not just snippets).
#     Best for research tasks where you need complete information from sources.
#     query: e.g. 'how to structure a SaaS pricing page'
#     """
#     client = get_tavily()
#     resp   = client.search(
#         query=query,
#         max_results=max_results,
#         include_answer=True,
#         include_raw_content=True,
#         search_depth="advanced",
#     )
#     return {
#         "query":  query,
#         "answer": resp.get("answer", ""),
#         "sources": [
#             {
#                 "title":        r.get("title", ""),
#                 "url":          r.get("url", ""),
#                 "snippet":      r.get("content", ""),
#                 "full_content": (r.get("raw_content") or "")[:3000],
#                 "score":        round(r.get("score", 0), 3),
#             }
#             for r in resp.get("results", [])
#         ],
#         "result_count": len(resp.get("results", [])),
#     }
 
 
# # ── NEWS SEARCH ───────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def web_search_news(query: str, max_results: int = 5, days: int = 7) -> dict:
#     """
#     Search for recent news articles on a topic.
#     query: topic to search e.g. 'AI startups Pakistan'
#     max_results: number of articles to return
#     days: only return news from the last N days (default 7)
#     """
#     client = get_tavily()
#     resp   = client.search(
#         query=query,
#         max_results=max_results,
#         include_answer=True,
#         topic="news",
#         days=days,
#     )
#     return {
#         "query":         query,
#         "answer":        resp.get("answer", ""),
#         "articles": [
#             {
#                 "title":     r.get("title", ""),
#                 "url":       r.get("url", ""),
#                 "summary":   r.get("content", ""),
#                 "published": r.get("published_date", ""),
#                 "score":     round(r.get("score", 0), 3),
#             }
#             for r in resp.get("results", [])
#         ],
#         "article_count": len(resp.get("results", [])),
#         "days_searched": days,
#     }
 
 
# # ── EXTRACT URL CONTENT ───────────────────────────────────────────────────────
 
# @mcp.tool()
# def web_extract_url(url: str) -> dict:
#     """
#     Extract the full readable content from a specific URL.
#     Useful for reading articles, blog posts, documentation, or any webpage.
#     url: full URL e.g. 'https://example.com/article'
#     """
#     client  = get_tavily()
#     resp    = client.extract(urls=[url])
#     results = resp.get("results", [])
#     if not results:
#         failed = resp.get("failed_results", [])
#         return {
#             "url":     url,
#             "success": False,
#             "error":   failed[0].get("error", "No content returned") if failed else "Unknown error",
#         }
#     r       = results[0]
#     content = r.get("raw_content", "")
#     return {
#         "url":            url,
#         "success":        True,
#         "title":          r.get("title", ""),
#         "content":        content[:8000],
#         "content_length": len(content),
#         "truncated":      len(content) > 8000,
#     }
 
 
# @mcp.tool()
# def web_extract_multiple_urls(urls: list) -> list:
#     """
#     Extract readable content from multiple URLs at once (max 5).
#     urls: list of full URLs e.g. ['https://site1.com', 'https://site2.com']
#     """
#     client      = get_tavily()
#     urls        = urls[:5]
#     resp        = client.extract(urls=urls)
#     success_map = {r["url"]: r for r in resp.get("results", [])}
#     failed_map  = {r["url"]: r for r in resp.get("failed_results", [])}
#     output      = []
#     for url in urls:
#         if url in success_map:
#             r       = success_map[url]
#             content = r.get("raw_content", "")
#             output.append({
#                 "url":       url,
#                 "success":   True,
#                 "title":     r.get("title", ""),
#                 "content":   content[:5000],
#                 "truncated": len(content) > 5000,
#             })
#         else:
#             output.append({
#                 "url":     url,
#                 "success": False,
#                 "error":   failed_map.get(url, {}).get("error", "Failed to extract"),
#             })
#     return output
 
 
# # ── RESEARCH ──────────────────────────────────────────────────────────────────
 
# @mcp.tool()
# def web_research_topic(topic: str, max_sources: int = 5) -> dict:
#     """
#     Research a topic in depth — searches the web, reads top sources,
#     and returns a comprehensive summary with citations.
#     Best for: market research, competitor analysis, learning about a subject.
#     topic: e.g. 'SaaS pricing strategies for startups 2025'
#     max_sources: how many sources to pull from (3-7 recommended)
#     """
#     client = get_tavily()
#     resp   = client.search(
#         query=topic,
#         max_results=max_sources,
#         include_answer=True,
#         include_raw_content=True,
#         search_depth="advanced",
#     )
#     sources      = []
#     full_content = ""
#     for i, r in enumerate(resp.get("results", []), 1):
#         content = (r.get("raw_content") or r.get("content", ""))[:2000]
#         full_content += f"\n\nSource {i} — {r.get('title', '')}:\n{content}"
#         sources.append({
#             "index":   i,
#             "title":   r.get("title", ""),
#             "url":     r.get("url", ""),
#             "snippet": r.get("content", ""),
#         })
#     return {
#         "topic":        topic,
#         "summary":      resp.get("answer", ""),
#         "sources":      sources,
#         "source_count": len(sources),
#         "full_content": full_content.strip(),
#     }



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
# DROPBOX
# ══════════════════════════════════════════════════════════════════════════════
# Setup:
#   pip install dropbox
#   .env: DROPBOX_ACCESS_TOKEN=sl.your-token-here
# ══════════════════════════════════════════════════════════════════════════════

def get_dropbox():
    """
    Return a Dropbox client.
    Supports both:
      - Long-lived token (DROPBOX_ACCESS_TOKEN) — generated token from app console
      - Offline refresh token (DROPBOX_REFRESH_TOKEN + DROPBOX_APP_KEY + DROPBOX_APP_SECRET)
    Prefer refresh token approach for production — never expires.
    """
    # Reload .env from file system in case it wasn't loaded at startup
    try:
        from dotenv import load_dotenv, find_dotenv
        env_file = find_dotenv(usecwd=True)
        if env_file:
            load_dotenv(env_file, override=True)
    except ImportError:
        pass

    import dropbox

    refresh_token = os.environ.get("DROPBOX_REFRESH_TOKEN", "")
    app_key       = os.environ.get("DROPBOX_APP_KEY", "")
    app_secret    = os.environ.get("DROPBOX_APP_SECRET", "")
    access_token  = os.environ.get("DROPBOX_ACCESS_TOKEN", "")

    if not access_token and not refresh_token:
        raise ValueError(
            f"DROPBOX_ACCESS_TOKEN not found in environment. "
            f"env file found: {find_dotenv(usecwd=True) or 'NOT FOUND'}. "
            f"Make sure .env is in your project folder with: DROPBOX_ACCESS_TOKEN=sl.u...."
        )

    if refresh_token and app_key and app_secret:
        return dropbox.Dropbox(
            oauth2_refresh_token=refresh_token,
            app_key=app_key,
            app_secret=app_secret,
        )
    elif access_token:
        return dropbox.Dropbox(access_token)
    else:
        raise ValueError("No valid Dropbox credentials found in .env")


def _dbx_path(path: str) -> str:
    """Normalize path — Dropbox requires leading slash, root is empty string."""
    if path in ("", "/", "root"):
        return ""
    return "/" + path.lstrip("/")


def _fmt_entry(entry) -> dict:
    """Format a Dropbox metadata entry into a clean dict."""
    import dropbox
    base = {
        "name":          entry.name,
        "path":          entry.path_display,
        "type":          "folder" if isinstance(entry, dropbox.files.FolderMetadata) else "file",
    }
    if isinstance(entry, dropbox.files.FileMetadata):
        base["size_kb"]   = round(entry.size / 1024, 1)
        base["modified"]  = str(entry.server_modified)
        base["rev"]       = entry.rev
        base["id"]        = entry.id
    return base


# ── AUTH HELPER ──────────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_refresh_auth() -> dict:
    """
    Generate a long-lived Dropbox refresh token that never expires.
    Run this once when your access token expires.
    Requires DROPBOX_APP_KEY and DROPBOX_APP_SECRET in .env.
    Follow the printed instructions to complete OAuth flow.
    """
    try:
        from dotenv import load_dotenv, find_dotenv
        load_dotenv(find_dotenv(usecwd=True), override=True)
    except ImportError:
        pass
    import dropbox
    from dropbox import DropboxOAuth2FlowNoRedirect

    app_key    = os.environ.get("DROPBOX_APP_KEY", "")
    app_secret = os.environ.get("DROPBOX_APP_SECRET", "")

    if not app_key or not app_secret:
        return {
            "error": (
                "DROPBOX_APP_KEY and DROPBOX_APP_SECRET not set in .env.\n"
                "Get them from https://www.dropbox.com/developers/apps → your app → Settings tab."
            )
        }

    auth_flow = DropboxOAuth2FlowNoRedirect(
        app_key,
        app_secret,
        token_access_type="offline",
    )
    auth_url = auth_flow.start()

    return {
        "action_required": True,
        "instructions": [
            f"1. Open this URL in your browser: {auth_url}",
            "2. Click 'Allow' to authorize",
            "3. Copy the authorization code shown",
            "4. Run dropbox_complete_auth with that code",
        ],
        "auth_url": auth_url,
        "next_step": "Call dropbox_complete_auth(auth_code='paste-code-here')",
    }


@mcp.tool()
def dropbox_complete_auth(auth_code: str) -> dict:
    """
    Complete Dropbox OAuth flow and save refresh token.
    auth_code: the code you got from the Dropbox authorization page.
    After this succeeds, add DROPBOX_REFRESH_TOKEN to your .env file.
    """
    try:
        from dotenv import load_dotenv, find_dotenv
        load_dotenv(find_dotenv(usecwd=True), override=True)
    except ImportError:
        pass
    from dropbox import DropboxOAuth2FlowNoRedirect

    app_key    = os.environ.get("DROPBOX_APP_KEY", "")
    app_secret = os.environ.get("DROPBOX_APP_SECRET", "")

    if not app_key or not app_secret:
        return {"error": "DROPBOX_APP_KEY and DROPBOX_APP_SECRET not set in .env"}

    auth_flow = DropboxOAuth2FlowNoRedirect(
        app_key,
        app_secret,
        token_access_type="offline",
    )
    try:
        oauth_result = auth_flow.finish(auth_code.strip())
    except Exception as e:
        return {"error": f"Auth failed: {e}"}

    return {
        "success":       True,
        "refresh_token": oauth_result.refresh_token,
        "account_id":    oauth_result.account_id,
        "instructions":  [
            "Add this to your .env file:",
            f"DROPBOX_REFRESH_TOKEN={oauth_result.refresh_token}",
            f"DROPBOX_APP_KEY={app_key}",
            f"DROPBOX_APP_SECRET={app_secret}",
            "Then restart client.py — your token will never expire again.",
        ],
    }


# ── ACCOUNT ───────────────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_get_account_info() -> dict:
    """Get Dropbox account info: name, email, storage usage."""
    dbx     = get_dropbox()
    account = dbx.users_get_current_account()
    usage   = dbx.users_get_space_usage()
    used    = usage.used
    alloc   = usage.allocation.get_individual().allocated if usage.allocation.is_individual() else 0
    return {
        "name":          account.name.display_name,
        "email":         account.email,
        "account_id":    account.account_id,
        "country":       account.country,
        "used_gb":       round(used / 1e9, 2),
        "allocated_gb":  round(alloc / 1e9, 2),
        "used_percent":  round(used / alloc * 100, 1) if alloc else 0,
    }


# ── LIST & SEARCH ─────────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_list_folder(
    folder_path: str = "",
    recursive: bool = False,
) -> list:
    """
    List files and folders in a Dropbox folder.
    folder_path: e.g. 'Documents/Reports' or '' for root
    recursive: if True, lists all files in all subfolders too
    """
    dbx    = get_dropbox()
    path   = _dbx_path(folder_path)
    result = dbx.files_list_folder(path, recursive=recursive)
    entries = list(result.entries)
    while result.has_more:
        result  = dbx.files_list_folder_continue(result.cursor)
        entries += result.entries
    return [_fmt_entry(e) for e in entries]


@mcp.tool()
def dropbox_search(
    query: str,
    folder_path: str = "",
    max_results: int = 20,
) -> list:
    """
    Search for files and folders by name or content.
    query: search term e.g. 'budget report'
    folder_path: limit search to a specific folder (optional)
    """
    import dropbox as dbx_mod
    dbx    = get_dropbox()
    opts   = dbx_mod.files.SearchOptions(
        path=_dbx_path(folder_path) or None,
        max_results=max_results,
    )
    result = dbx.files_search_v2(query, options=opts)
    return [
        {
            "name":     m.metadata.get_metadata().name,
            "path":     m.metadata.get_metadata().path_display,
            "type":     "file" if hasattr(m.metadata.get_metadata(), "size") else "folder",
        }
        for m in result.matches
    ]


@mcp.tool()
def dropbox_get_file_info(file_path: str) -> dict:
    """Get metadata for a specific file or folder."""
    dbx    = get_dropbox()
    meta   = dbx.files_get_metadata(_dbx_path(file_path))
    return _fmt_entry(meta)


# ── UPLOAD & DOWNLOAD ─────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_upload_file(
    local_path: str,
    dropbox_path: str,
    overwrite: bool = True,
) -> dict:
    """
    Upload a local file to Dropbox.
    local_path: path to file on your computer e.g. 'C:\\reports\\q3.pdf'
    dropbox_path: destination in Dropbox e.g. 'Reports/q3.pdf'
    overwrite: if True, replaces existing file with same name
    """
    import dropbox as dbx_mod
    dbx  = get_dropbox()
    mode = dbx_mod.files.WriteMode.overwrite if overwrite else dbx_mod.files.WriteMode.add
    with open(local_path, "rb") as f:
        data = f.read()
    meta = dbx.files_upload(data, _dbx_path(dropbox_path), mode=mode)
    return {
        "uploaded":  True,
        "name":      meta.name,
        "path":      meta.path_display,
        "size_kb":   round(meta.size / 1024, 1),
        "modified":  str(meta.server_modified),
    }


@mcp.tool()
def dropbox_upload_large_file(
    local_path: str,
    dropbox_path: str,
    overwrite: bool = True,
) -> dict:
    """
    Upload a large file to Dropbox using chunked upload session (for files > 150MB).
    local_path: path to file on your computer
    dropbox_path: destination in Dropbox
    """
    import dropbox as dbx_mod
    dbx        = get_dropbox()
    chunk_size = 150 * 1024 * 1024  # 150MB chunks
    mode       = dbx_mod.files.WriteMode.overwrite if overwrite else dbx_mod.files.WriteMode.add
    file_size  = os.path.getsize(local_path)

    with open(local_path, "rb") as f:
        if file_size <= chunk_size:
            meta = dbx.files_upload(f.read(), _dbx_path(dropbox_path), mode=mode)
            return {"uploaded": True, "path": meta.path_display, "size_kb": round(meta.size / 1024, 1)}

        # Start upload session
        session = dbx.files_upload_session_start(f.read(chunk_size))
        cursor  = dbx_mod.files.UploadSessionCursor(
            session_id=session.session_id,
            offset=f.tell(),
        )
        commit = dbx_mod.files.CommitInfo(path=_dbx_path(dropbox_path), mode=mode)

        while f.tell() < file_size:
            remaining = file_size - f.tell()
            if remaining <= chunk_size:
                meta = dbx.files_upload_session_finish(f.read(remaining), cursor, commit)
            else:
                dbx.files_upload_session_append_v2(f.read(chunk_size), cursor)
                cursor.offset = f.tell()

    return {
        "uploaded": True,
        "path":     meta.path_display,
        "size_mb":  round(file_size / 1e6, 1),
    }


@mcp.tool()
def dropbox_download_file(
    dropbox_path: str,
    local_path: str,
) -> dict:
    """
    Download a file from Dropbox to your local machine.
    dropbox_path: path in Dropbox e.g. 'Reports/q3.pdf'
    local_path: where to save it e.g. 'C:\\Downloads\\q3.pdf'
    """
    dbx = get_dropbox()
    os.makedirs(os.path.dirname(os.path.abspath(local_path)), exist_ok=True)
    meta, response = dbx.files_download(_dbx_path(dropbox_path))
    with open(local_path, "wb") as f:
        f.write(response.content)
    return {
        "downloaded": True,
        "name":       meta.name,
        "saved_to":   local_path,
        "size_kb":    round(meta.size / 1024, 1),
    }


# ── MANAGE FILES & FOLDERS ────────────────────────────────────────────────────

@mcp.tool()
def dropbox_create_folder(folder_path: str) -> dict:
    """Create a new folder in Dropbox."""
    dbx  = get_dropbox()
    meta = dbx.files_create_folder_v2(_dbx_path(folder_path))
    return {
        "created": True,
        "path":    meta.metadata.path_display,
        "name":    meta.metadata.name,
    }


@mcp.tool()
def dropbox_delete(path: str) -> dict:
    """
    Delete a file or folder from Dropbox (moves to trash).
    path: e.g. 'Reports/old_file.pdf' or 'OldFolder'
    """
    dbx  = get_dropbox()
    meta = dbx.files_delete_v2(_dbx_path(path))
    return {
        "deleted": True,
        "path":    meta.metadata.path_display,
        "name":    meta.metadata.name,
    }


@mcp.tool()
def dropbox_move(
    from_path: str,
    to_path: str,
    overwrite: bool = False,
) -> dict:
    """
    Move a file or folder to a new location in Dropbox.
    from_path: current path e.g. 'Documents/file.pdf'
    to_path: new path e.g. 'Archive/file.pdf'
    """
    dbx  = get_dropbox()
    meta = dbx.files_move_v2(
        _dbx_path(from_path),
        _dbx_path(to_path),
        allow_overwrite=overwrite,
    )
    return {
        "moved":     True,
        "from":      from_path,
        "to":        meta.metadata.path_display,
        "name":      meta.metadata.name,
    }


@mcp.tool()
def dropbox_copy(
    from_path: str,
    to_path: str,
    overwrite: bool = False,
) -> dict:
    """
    Copy a file or folder to a new location in Dropbox.
    from_path: source path e.g. 'Templates/report.docx'
    to_path: destination path e.g. 'Reports/q3_report.docx'
    """
    dbx  = get_dropbox()
    meta = dbx.files_copy_v2(
        _dbx_path(from_path),
        _dbx_path(to_path),
        allow_overwrite=overwrite,
    )
    return {
        "copied": True,
        "from":   from_path,
        "to":     meta.metadata.path_display,
        "name":   meta.metadata.name,
    }


@mcp.tool()
def dropbox_rename(path: str, new_name: str) -> dict:
    """
    Rename a file or folder in Dropbox.
    path: current path e.g. 'Reports/old_name.pdf'
    new_name: just the new filename e.g. 'new_name.pdf'
    """
    dbx      = get_dropbox()
    p        = _dbx_path(path)
    parent   = "/".join(p.split("/")[:-1]) or ""
    new_path = f"{parent}/{new_name}" if parent else f"/{new_name}"
    meta     = dbx.files_move_v2(p, new_path)
    return {
        "renamed":   True,
        "old_path":  path,
        "new_path":  meta.metadata.path_display,
        "new_name":  meta.metadata.name,
    }


# ── SHARING ───────────────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_create_shared_link(
    path: str,
    allow_download: bool = True,
) -> dict:
    """
    Create a public shareable link for a file or folder.
    path: e.g. 'Reports/q3.pdf'
    allow_download: if True, the link allows downloading the file
    """
    import dropbox as dbx_mod
    dbx = get_dropbox()
    try:
        result = dbx.sharing_create_shared_link_with_settings(
            _dbx_path(path),
            settings=dbx_mod.sharing.SharedLinkSettings(
                requested_visibility=dbx_mod.sharing.RequestedVisibility.public,
                allow_download=allow_download,
            )
        )
    except dbx_mod.exceptions.ApiError as e:
        # Link already exists — retrieve it
        if "shared_link_already_exists" in str(e):
            links  = dbx.sharing_list_shared_links(path=_dbx_path(path))
            result = links.links[0]
        else:
            raise
    return {
        "path":       path,
        "shared_url": result.url,
        "link_type":  "public",
    }


@mcp.tool()
def dropbox_list_shared_links(path: str = "") -> list:
    """List all shared links for a specific path or the whole account."""
    dbx    = get_dropbox()
    result = dbx.sharing_list_shared_links(
        path=_dbx_path(path) if path else None
    )
    return [
        {
            "name":       l.name,
            "path":       getattr(l, "path_lower", ""),
            "shared_url": l.url,
        }
        for l in result.links
    ]


@mcp.tool()
def dropbox_revoke_shared_link(shared_url: str) -> dict:
    """Revoke (delete) a shared link so it no longer works."""
    get_dropbox().sharing_revoke_shared_link(shared_url)
    return {"revoked": True, "url": shared_url}


@mcp.tool()
def dropbox_share_folder(
    folder_path: str,
    emails: list,
    access_level: str = "viewer",
) -> dict:
    """
    Share a Dropbox folder with specific people via email.
    folder_path: e.g. 'Projects/Alpha'
    emails: list of emails e.g. ['ali@gmail.com', 'sara@gmail.com']
    access_level: 'viewer' (read only) or 'editor' (can edit)
    """
    import dropbox as dbx_mod
    dbx  = get_dropbox()
    perm = (
        dbx_mod.sharing.AccessLevel.editor
        if access_level == "editor"
        else dbx_mod.sharing.AccessLevel.viewer
    )
    members = [
        dbx_mod.sharing.AddMember(
            member=dbx_mod.sharing.MemberSelector.email(email),
            access_level=perm,
        )
        for email in emails
    ]
    # First share the folder, then add members
    try:
        shared = dbx.sharing_share_folder(_dbx_path(folder_path))
        import time
        # Poll until folder is shared
        for _ in range(10):
            if hasattr(shared, "sharing_info"):
                break
            time.sleep(2)
            job = dbx.sharing_check_share_job_status(shared.get_async_job_id())
            if job.is_complete():
                shared = job.get_complete()
                break
        shared_folder_id = shared.shared_folder_id
    except Exception:
        # Already shared — get existing
        meta             = dbx.sharing_get_folder_metadata(_dbx_path(folder_path))
        shared_folder_id = meta.shared_folder_id

    dbx.sharing_add_folder_member(shared_folder_id, members)
    return {
        "shared":           True,
        "folder":           folder_path,
        "invited":          emails,
        "access_level":     access_level,
        "shared_folder_id": shared_folder_id,
    }


# ── FILE REQUESTS ─────────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_create_file_request(
    title: str,
    destination_folder: str,
    deadline: str = None,
) -> dict:
    """
    Create a Dropbox file request — a link you share with others so they
    can upload files directly to your Dropbox without needing an account.
    title: name of the request e.g. 'Q3 Reports Submission'
    destination_folder: where uploads go e.g. 'Submissions/Q3'
    deadline: optional ISO date e.g. '2025-12-31'
    """
    import dropbox as dbx_mod
    dbx = get_dropbox()

    deadline_obj = None
    if deadline:
        from datetime import datetime
        deadline_obj = dbx_mod.file_requests.FileRequestDeadline(
            deadline=datetime.strptime(deadline, "%Y-%m-%d")
        )

    result = dbx.file_requests_create(
        title=title,
        destination=_dbx_path(destination_folder),
        deadline=deadline_obj,
    )
    return {
        "created":     True,
        "request_id":  result.id,
        "title":       result.title,
        "url":         result.url,
        "destination": destination_folder,
        "deadline":    deadline or "none",
    }


@mcp.tool()
def dropbox_list_file_requests() -> list:
    """List all active file requests in your Dropbox."""
    dbx    = get_dropbox()
    result = dbx.file_requests_list_v2()
    return [
        {
            "request_id":  r.id,
            "title":       r.title,
            "url":         r.url,
            "destination": r.destination,
            "is_open":     r.is_open,
            "file_count":  r.file_count,
        }
        for r in result.file_requests
    ]


@mcp.tool()
def dropbox_delete_file_request(request_id: str) -> dict:
    """Delete a file request by its ID."""
    get_dropbox().file_requests_delete([request_id])
    return {"deleted": True, "request_id": request_id}


# ── RESTORE & HISTORY ─────────────────────────────────────────────────────────

@mcp.tool()
def dropbox_list_file_versions(file_path: str, max_results: int = 10) -> list:
    """
    List previous versions of a file (Dropbox keeps version history).
    file_path: e.g. 'Reports/budget.xlsx'
    """
    dbx    = get_dropbox()
    result = dbx.files_list_revisions(_dbx_path(file_path), limit=max_results)
    return [
        {
            "rev":      r.rev,
            "modified": str(r.server_modified),
            "size_kb":  round(r.size / 1024, 1),
        }
        for r in result.entries
    ]


@mcp.tool()
def dropbox_restore_file_version(file_path: str, rev: str) -> dict:
    """
    Restore a file to a previous version.
    file_path: e.g. 'Reports/budget.xlsx'
    rev: revision ID from dropbox_list_file_versions
    """
    dbx  = get_dropbox()
    meta = dbx.files_restore(_dbx_path(file_path), rev)
    return {
        "restored": True,
        "path":     meta.path_display,
        "rev":      meta.rev,
        "modified": str(meta.server_modified),
    }
# ══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run(transport="stdio")