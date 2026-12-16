import io
from routes.upload_routes import upload_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    file_data = b"fake image content"
    data = {
        'file': (io.BytesIO(file_data), 'test_avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    json_data = resp.get_json()
    assert json_data["message"] == "Avatar uploaded"
    assert json_data["url"] == "/uploads/test_avatar.png"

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
    file_data = b"another fake image content"
    data = {
        'file': (io.BytesIO(file_data), 'serve_test.png')
    }
    upload_resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert upload_resp.status_code == 200
    url = upload_resp.get_json()["url"]
    
    # Now serve it
    resp = client.get(url)
    assert resp.status_code == 200
    assert resp.data == file_data
    assert resp.content_type == "image/png"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file.png")
    assert resp.status_code == 404
    assert "Not found" in resp.get_json()["error"]
