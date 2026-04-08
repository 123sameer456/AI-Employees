# linkedin_carousel.py
import json
import os
import time
import requests as _requests

# Your existing constants
LINKEDIN_TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens", "linkedin_token.json")
LINKEDIN_V2         = "https://api.linkedin.com/v2"
LINKEDIN_USERINFO   = "https://api.linkedin.com/v2/userinfo"
LINKEDIN_UGC        = "https://api.linkedin.com/v2/ugcPosts"

# Additional endpoints for Documents & Posts API (REST style)
LINKEDIN_REST       = "https://api.linkedin.com/rest"
LINKEDIN_DOCUMENTS  = f"{LINKEDIN_REST}/documents"
LINKEDIN_POSTS      = f"{LINKEDIN_REST}/posts"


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


def _li_headers(content_type: str = "application/json") -> dict:
    """Get headers with optional content-type override (for binary uploads)."""
    headers = {
        "Authorization": f"Bearer {_get_linkedin_token()}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": "202402",  # Explicit API versioning
    }
    if content_type:
        headers["Content-Type"] = content_type
    return headers


def _li_person_urn() -> str:
    """Get the current user's LinkedIn person URN."""
    resp = _requests.get(LINKEDIN_USERINFO, headers=_li_headers())
    resp.raise_for_status()
    sub = resp.json().get("sub", "")
    return f"urn:li:person:{sub}"


def _register_document(file_path: str, owner_urn: str) -> dict:
    """
    Step 1: Register PDF with LinkedIn Documents API.
    Returns upload_url, document_urn, and any required upload headers.
    """
    file_size = os.path.getsize(file_path)
    file_name = os.path.basename(file_path)
    
    payload = {
        "owner": owner_urn,
        "title": file_name,
        "file": file_name,
        "fileSize": file_size,
        "supportedUploadMechanism": ["SYNCHRONOUS_UPLOAD"],
        "documentType": {"documentType": "PDF"}
    }
    
    resp = _requests.post(
        LINKEDIN_DOCUMENTS,
        headers=_li_headers(),
        json=payload
    )
    resp.raise_for_status()
    data = resp.json()
    
    return {
        "upload_url": data["value"]["uploadUrl"],
        "document_urn": data["value"]["document"],
        "upload_headers": data["value"].get("uploadHeaders", {})
    }


def _upload_pdf_binary(upload_url: str, file_path: str, upload_headers: dict) -> None:
    """
    Step 2: Upload PDF binary to pre-signed URL.
    Note: Do NOT include Authorization header - URL is pre-signed.
    """
    # Merge provided headers with required content-type
    headers = {
        "Content-Type": "application/octet-stream",
        **upload_headers
    }
    
    with open(file_path, "rb") as f:
        file_data = f.read()
    
    # Remove Authorization if accidentally included (pre-signed URLs don't need it)
    headers.pop("Authorization", None)
    
    resp = _requests.put(
        upload_url,
        headers=headers,
        data=file_data,
        timeout=300  # 5 min for large files
    )
    resp.raise_for_status()


def _publish_carousel_post(document_urn: str, author_urn: str, caption: str, visibility: str = "PUBLIC") -> dict:
    """
    Step 3: Create and publish the carousel post.
    """
    payload = {
        "author": author_urn,
        "commentary": caption,
        "visibility": visibility,
        "content": {
            "document": {
                "source": document_urn,
                "title": "Carousel Document"
            }
        },
        "lifecycleState": "PUBLISHED",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": []
        }
    }
    
    resp = _requests.post(
        LINKEDIN_POSTS,
        headers=_li_headers(),
        json=payload
    )
    resp.raise_for_status()
    return resp.json()


def post_linkedin_carousel(pdf_path: str, caption: str, visibility: str = "PUBLIC") -> dict:
    """
    🎠 Complete workflow: Post a carousel (document share) to LinkedIn profile.
    
    Args:
        pdf_path: Path to your carousel PDF (max 100MB, recommended 1080x1080 or 1080x1350)
        caption: Text content of your post
        visibility: 'PUBLIC', 'CONNECTIONS', or 'PRIVATE'
    
    Returns:
        API response dict containing post URN and metadata
    
    Raises:
        FileNotFoundError: If PDF or token file missing
        ValueError: If token expired or invalid PDF
        requests.HTTPError: For API errors (check response text for details)
    """
    # Validate PDF exists and is reasonable size
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError("Carousel requires a PDF file")
    
    file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
    if file_size_mb > 100:
        raise ValueError(f"PDF too large: {file_size_mb:.1f}MB (max 100MB)")
    
    print(f"🔐 Loading token & getting person URN...")
    owner_urn = _li_person_urn()
    print(f"✅ Person URN: {owner_urn}")
    
    print(f"📄 Registering document: {os.path.basename(pdf_path)} ({file_size_mb:.1f}MB)")
    doc_info = _register_document(pdf_path, owner_urn)
    print(f"✅ Document registered: {doc_info['document_urn']}")
    
    print(f"📤 Uploading PDF binary...")
    _upload_pdf_binary(
        doc_info["upload_url"],
        pdf_path,
        doc_info.get("upload_headers", {})
    )
    print("✅ PDF uploaded successfully")
    
    print(f"🚀 Publishing carousel post...")
    result = _publish_carousel_post(
        document_urn=doc_info["document_urn"],
        author_urn=owner_urn,
        caption=caption,
        visibility=visibility
    )
    print(f"✅ Post published! URN: {result.get('id')}")
    
    return result



# test_carousel.py
import os
import sys

if __name__ == "__main__":
    # Ensure token path matches your setup
    TOKEN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens")
    if not os.path.exists(os.path.join(TOKEN_DIR, "linkedin_token.json")):
        print("❌ Token file missing. Run your auth flow first.")
        sys.exit(1)
    
    # Test config
    PDF_FILE = "guide.pdf"  # ← Replace with your test PDF
    CAPTION = "Testing carousel via API! 🎯 Each slide = one PDF page. #LinkedInAPI #Python"
    
    try:
        response = post_linkedin_carousel(
            pdf_path=PDF_FILE,
            caption=CAPTION,
            visibility="PUBLIC"  # or "CONNECTIONS"
        )
        print("\n🎉 SUCCESS!")
        print(f"Post URN: {response.get('id')}")
        print(f"Full response: {json.dumps(response, indent=2)}")
        
    except FileNotFoundError as e:
        print(f"❌ File error: {e}")
    except ValueError as e:
        print(f"❌ Validation error: {e}")
    except _requests.HTTPError as e:
        print(f"❌ API HTTP Error: {e}")
        print(f"Response body: {e.response.text}")
    except Exception as e:
        print(f"❌ Unexpected error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()