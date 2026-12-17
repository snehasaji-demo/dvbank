from routes.upload_routes import upload_bp
import io

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar_no_file(client, alice):
    resp = client.post("/api/upload-avatar", data={}, headers=_h(alice["token"]))
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"

def test_upload_avatar_success_and_serve(client, alice):
    file_content = b"fake image content"
    data = {
        "file": (io.BytesIO(file_content), "avatar_test.png")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    resp_data = resp.get_json()
    assert resp_data["message"] == "Avatar uploaded"
    assert "url" in resp_data
    url = resp_data["url"]

    # Now serve the uploaded file
    resp_serve = client.get(url)
    assert resp_serve.status_code == 200
    assert resp_serve.data == file_content
    assert resp_serve.content_type == "image/png"

def test_serve_upload_not_found(client):
    resp = client.get("/uploads/non_existent_file_12345.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
