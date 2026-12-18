import pytest
import jwt
from models import db, User
from auth import token_required, cookie_auth

def test_token_required_missing_token(app):
    @token_required
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert b"Token is missing" in resp.data

def test_token_required_invalid_token(app):
    @token_required
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={"Authorization": "Bearer invalid_token"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert b"Invalid token" in resp.data

def test_token_required_valid_token(app):
    @token_required
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    with app.app_context():
        user = User.query.filter_by(username="alice_t").first()
        if not user:
            user = User(username="alice_t", email="alice_t@bank.com")
            user.set_password("testpass")
            db.session.add(user)
            db.session.commit()
        
        token = jwt.encode({"user_id": user.id}, 'secret', algorithm='HS256')

    with app.test_request_context(headers={"Authorization": f"Bearer {token}"}):
        result = dummy_route()
        assert result == f"success: {user.username}"

def test_cookie_auth_missing_cookie(app):
    @cookie_auth
    def dummy_route(current_user):
        return "success"

    with app.test_request_context():
        resp, status_code = dummy_route()
        assert status_code == 401
        assert b"Not authenticated" in resp.data

def test_cookie_auth_invalid_cookie(app):
    @cookie_auth
    def dummy_route(current_user):
        return "success"

    with app.test_request_context(headers={"Cookie": "session_token=invalid"}):
        resp, status_code = dummy_route()
        assert status_code == 401
        assert b"Invalid session" in resp.data

def test_cookie_auth_valid_cookie(app):
    @cookie_auth
    def dummy_route(current_user):
        return f"success: {current_user.username}"

    with app.app_context():
        user = User.query.filter_by(username="alice_t").first()
        if not user:
            user = User(username="alice_t", email="alice_t@bank.com")
            user.set_password("testpass")
            db.session.add(user)
            db.session.commit()
        
        token = jwt.encode({"user_id": user.id}, 'secret', algorithm='HS256')

    with app.test_request_context(headers={"Cookie": f"session_token={token}"}):
        result = dummy_route()
        assert result == f"success: {user.username}"
