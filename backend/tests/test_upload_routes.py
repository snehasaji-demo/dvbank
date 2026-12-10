import io
from backend.routes import upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar(client, alice):
    data = {
        'file': (io.BytesIO(b"fake image content"), 'test_avatar.png')
    }
    resp = client.post("/api/upload-avatar", data=data, content_type='multipart/form-data', headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert "Avatar uploaded" in resp.get_json()["message"]
    assert resp.get_json()["url"] == "/uploads/test_avatar.png"

def test_serve_upload(client, alice):
    data = {
        'file': (io.BytesIO(b"hello world"), 'test_serve.txt')
    }
    client.post("/api/upload-avatar", data=data, content_type='multipart/form-data', headers=_h(alice["token"]))
    
    resp = client.get("/uploads/test_serve.txt")
    assert resp.status_code == 200
    assert resp.data == b"hello world"
