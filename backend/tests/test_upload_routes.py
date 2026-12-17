import pytest
import io
import routes.upload_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_upload_avatar(client, alice):
    assert routes.upload_routes.upload_avatar is not None
    data = {
        "file": (io.BytesIO(b"dummy content"), "avatar.png")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    res_data = resp.get_json()
    assert res_data["message"] == "Avatar uploaded"
    assert "url" in res_data

def test_serve_upload(client, alice):
    assert routes.upload_routes.serve_upload is not None
    data = {
        "file": (io.BytesIO(b"hello world"), "test_file.txt")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    url = resp.get_json()["url"]

    resp_serve = client.get(url)
    assert resp_serve.status_code == 200
    assert resp_serve.data == b"hello world"
    assert "text/plain" in resp_serve.content_type
