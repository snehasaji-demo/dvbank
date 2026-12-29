import io
from routes import upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar(client, alice):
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
    res_data = resp.get_json()
    assert "Avatar uploaded" in res_data["message"]
    assert res_data["url"] == "/uploads/test_avatar.png"

def test_serve_upload(client, alice):
    # Upload first
    data = {
        'file': (io.BytesIO(b"fake image content"), 'test_avatar.png')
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
    assert resp.data == b"fake image content"
    assert resp.content_type == "image/png"
