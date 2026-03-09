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
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run(transport="stdio")