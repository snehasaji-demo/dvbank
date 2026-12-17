import io
import os
from routes.upload_routes import upload_bp, UPLOAD_DIR

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    filename = "test_avatar_123.png"
    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        
    data = {
        'file': (io.BytesIO(b"fake image content"), filename)
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Avatar uploaded"
    assert resp.get_json()["url"] == f"/uploads/{filename}"
    
    # Now test serving it
    resp2 = client.get(f"/uploads/{filename}")
    assert resp2.status_code == 200
    assert resp2.data == b"fake image content"
    assert resp2.content_type == "image/png"
    
    # Clean up
    if os.path.exists(filepath):
        os.remove(filepath)

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file_xyz.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
