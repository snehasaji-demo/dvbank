import io
from routes import upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    data = {
        'file': (io.BytesIO(b"dummy avatar content"), 'avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "Avatar uploaded" in resp.get_json()["message"]
    assert resp.get_json()["url"] == "/uploads/avatar.png"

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
    data = {
        'file': (io.BytesIO(b"hello world"), 'test_file.txt')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    url = resp.get_json()["url"]

    resp_serve = client.get(url)
    assert resp_serve.status_code == 200
    assert resp_serve.data == b"hello world"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file.txt")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
