import io
from routes import upload_routes

def test_upload_avatar_and_serve(client, alice):
    # 1. Upload avatar
    data = {
        'file': (io.BytesIO(b"dummy content"), 'test_avatar.png')
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Avatar uploaded"
    assert "test_avatar.png" in resp.get_json()["url"]

    # 2. Serve uploaded avatar
    resp_serve = client.get("/uploads/test_avatar.png")
    assert resp_serve.status_code == 200
    assert resp_serve.data == b"dummy content"
