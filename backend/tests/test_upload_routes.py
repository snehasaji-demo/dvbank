import io
from routes.upload_routes import upload_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    data = {
        'file': (io.BytesIO(b"dummy avatar content"), 'test_avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "Avatar uploaded" in resp.get_json()["message"]
    assert resp.get_json()["url"] == "/uploads/test_avatar.png"

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert "No file provided" in resp.get_json()["error"]

def test_serve_upload_success(client, alice):
    # First upload a file
    data = {
        'file': (io.BytesIO(b"dummy avatar content"), 'test_avatar.png')
    }
    client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    
    # Now serve it
    resp = client.get("/uploads/test_avatar.png")
    assert resp.status_code == 200
    assert resp.data == b"dummy avatar content"
    assert resp.content_type == "image/png"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file.png")
    assert resp.status_code == 404
    assert "Not found" in resp.get_json()["error"]
