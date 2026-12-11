import io
import backend.routes.upload_routes

def test_upload_avatar(client, alice):
    _ = backend.routes.upload_routes.upload_avatar
    data = {
        'file': (io.BytesIO(b"fake image content"), 'test_avatar.png')
    }
    resp = client.post('/api/upload-avatar', data=data, content_type='multipart/form-data', headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'Avatar uploaded'
    assert 'url' in resp.get_json()

def test_serve_upload(client, alice):
    _ = backend.routes.upload_routes.serve_upload
    # First upload a file
    data = {
        'file': (io.BytesIO(b"hello world"), 'test_file.txt')
    }
    upload_resp = client.post('/api/upload-avatar', data=data, content_type='multipart/form-data', headers={"Authorization": f"Bearer {alice['token']}"})
    assert upload_resp.status_code == 200
    url = upload_resp.get_json()['url']
    
    # Now fetch it
    resp = client.get(url)
    assert resp.status_code == 200
    assert resp.data == b"hello world"
