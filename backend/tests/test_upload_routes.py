import io
import pytest
from routes import upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_upload_and_serve_avatar(client, alice):
    data = {
        'file': (io.BytesIO(b"fake image content"), 'test_avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    url = resp.get_json()["url"]
    assert url == "/uploads/test_avatar.png"

    # Now serve the uploaded file
    resp_serve = client.get(url)
    assert resp_serve.status_code == 200
    assert resp_serve.data == b"fake image content"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/non_existent_file.png")
    assert resp.status_code == 404
