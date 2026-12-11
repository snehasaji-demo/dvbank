import jwt
from auth import token_required, cookie_auth
from models import User

def test_token_required_missing(app):
    @token_required
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Token is missing'}

def test_token_required_invalid(app):
    @token_required
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={"Authorization": "Bearer invalid-token"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Invalid token'}

def test_token_required_user_not_found(app):
    @token_required
    def dummy_route(current_user):
        return "success"

    token = jwt.encode({"user_id": 99999}, "secret", algorithm="HS256")
    with app.test_request_context(headers={"Authorization": f"Bearer {token}"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Invalid token'}

def test_token_required_success(app, alice):
    @token_required
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    token = alice["token"]
    with app.test_request_context(headers={"Authorization": f"Bearer {token}"}):
        res = dummy_route()
        assert res == "success: alice_t"

def test_token_required_no_bearer(app, alice):
    @token_required
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    token = alice["token"]
    with app.test_request_context(headers={"Authorization": token}):
        res = dummy_route()
        assert res == "success: alice_t"

def test_cookie_auth_missing(app):
    @cookie_auth
    def dummy_route(current_user):
        return "success"

    with app.test_request_context():
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Not authenticated'}

def test_cookie_auth_invalid(app):
    @cookie_auth
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={"Cookie": "session_token=invalid-token"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Invalid session'}

def test_cookie_auth_user_not_found(app):
    @cookie_auth
    def dummy_route(current_user):
        return "success"

    token = jwt.encode({"user_id": 99999}, "secret", algorithm="HS256")
    with app.test_request_context(headers={"Cookie": f"session_token={token}"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert resp.get_json() == {'error': 'Invalid session'}

def test_cookie_auth_success(app, alice):
    @cookie_auth
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    token = alice["token"]
    with app.test_request_context(headers={"Cookie": f"session_token={token}"}):
        res = dummy_route()
        assert res == "success: alice_t"

def test_token_required_none_algorithm(app, alice):
    @token_required
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    from models import User
    with app.app_context():
        user = User.query.filter_by(username="alice_t").first()
        user_id = user.id

    token = jwt.encode({"user_id": user_id}, "", algorithm="none")
    with app.test_request_context(headers={"Authorization": f"Bearer {token}"}):
        res = dummy_route()
        assert res == "success: alice_t"
