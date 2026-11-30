import io
import os

def test_upload_and_serve_avatar(client, alice):
    filename = "test_avatar_pytest.png"
    data = {
        'file': (io.BytesIO(b"fake image data"), filename)
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type='multipart/form-data',
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    url = resp.get_json()["url"]
    assert url == f"/uploads/{filename}"
    
    # Now serve it
    serve_resp = client.get(url)
    assert serve_resp.status_code == 200
    assert serve_resp.data == b"fake image data"
    assert serve_resp.content_type == "image/png"
    
    # Clean up
    from backend.routes.upload_routes import UPLOAD_DIR
    full_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(full_path):
        os.remove(full_path)

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 400
    assert "No file provided" in resp.get_json()["error"]

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file_12345.png")
    assert resp.status_code == 404
    assert "Not found" in resp.get_json()["error"]
