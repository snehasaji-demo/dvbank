import pytest
import io
from routes.upload_routes import upload_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar(client, alice):
    data = {
        'file': (io.BytesIO(b"dummy image content"), 'avatar.png')
    }
    resp = client.post("/api/upload-avatar", data=data, content_type='multipart/form-data', headers=_h(alice["token"]))
    assert resp.status_code == 200
    res_json = resp.get_json()
    assert res_json["message"] == "Avatar uploaded"
    assert "url" in res_json

def test_upload_avatar_no_file(client, alice):
    resp = client.post("/api/upload-avatar", data={}, content_type='multipart/form-data', headers=_h(alice["token"]))
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_serve_upload(client, alice):
    data = {
        'file': (io.BytesIO(b"dummy image content"), 'avatar.png')
    }
    upload_resp = client.post("/api/upload-avatar", data=data, content_type='multipart/form-data', headers=_h(alice["token"]))
    url = upload_resp.get_json()["url"]

    resp = client.get(url)
    assert resp.status_code == 200
    assert resp.data == b"dummy image content"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
