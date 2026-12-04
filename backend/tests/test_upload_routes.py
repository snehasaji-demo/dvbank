import io
from routes import upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar(client, alice):
    data = {
        "file": (io.BytesIO(b"fake image content"), "test_avatar.png")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"]),
    )
    assert resp.status_code == 200
    assert "Avatar uploaded" in resp.get_json()["message"]
    assert "/uploads/test_avatar.png" in resp.get_json()["url"]

def test_serve_upload(client, alice):
    data = {
        "file": (io.BytesIO(b"fake image content"), "test_avatar.png")
    }
    client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"]),
    )
    resp = client.get("/uploads/test_avatar.png")
    assert resp.status_code == 200
    assert resp.data == b"fake image content"
