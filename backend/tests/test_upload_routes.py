import io
import pytest
from backend.routes.upload_routes import upload_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_and_serve_avatar(client, alice):
    # 1. Upload avatar
    file_data = b"my_avatar_image_data"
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
    assert "url" in json_data
    assert json_data["url"] == "/uploads/test_avatar.png"

    # 2. Serve avatar
    serve_resp = client.get("/uploads/test_avatar.png")
    assert serve_resp.status_code == 200
    assert serve_resp.data == file_data
    assert serve_resp.content_type == "image/png"
