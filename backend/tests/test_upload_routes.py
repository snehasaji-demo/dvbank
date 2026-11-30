import io
import routes.upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_success(client, alice):
    data = {
        "file": (io.BytesIO(b"fake_image_data"), "test_avatar.png")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    json_data = resp.get_json()
    assert json_data["message"] == "Avatar uploaded"
    assert "url" in json_data
    assert json_data["url"] == "/uploads/test_avatar.png"

def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_serve_upload_success(client, alice):
    # First upload a file
    data = {
        "file": (io.BytesIO(b"hello world"), "hello.txt")
    }
    client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    
    # Now serve it
    resp = client.get("/uploads/hello.txt")
    assert resp.status_code == 200
    assert resp.data == b"hello world"
    assert resp.content_type == "text/plain"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/non_existent_file.xyz")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
