import io
from routes.upload_routes import upload_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    data = {
        'file': (io.BytesIO(b"fake image data"), 'test_avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    res_json = resp.get_json()
    assert res_json["message"] == "Avatar uploaded"
    assert res_json["url"] == "/uploads/test_avatar.png"

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_serve_upload_success(client, alice):
    # First upload a file
    data = {
        'file': (io.BytesIO(b"my unique file content"), 'serve_test.png')
    }
    client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    
    # Now serve it
    resp = client.get("/uploads/serve_test.png")
    assert resp.status_code == 200
    assert resp.data == b"my unique file content"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file_12345.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
