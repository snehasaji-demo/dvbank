import os
import io

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_and_serve_avatar(client, alice):
    file_content = b"fake image data"
    data = {
        'file': (io.BytesIO(file_content), 'test_avatar.png')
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

    resp_get = client.get(url)
    assert resp_get.status_code == 200
    assert resp_get.data == file_content
    assert resp_get.content_type == "image/png"

    from backend.routes.upload_routes import UPLOAD_DIR
    file_path = os.path.join(UPLOAD_DIR, 'test_avatar.png')
    if os.path.exists(file_path):
        os.remove(file_path)

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type='multipart/form-data',
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/non_existent_file.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
