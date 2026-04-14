from flask import Blueprint, request, session, abort
from api.models import Users
from api.app import db

auth = Blueprint('auth', __name__)


@auth.route("/login", methods=['POST'])
def login():
    data = request.get_json()
    if not data or 'username' not in data:
        abort(400, "Username is required")

    username = data['username']
    user = db.session.scalar(
        Users.select().filter_by(
            username=username))

    if not user:
        abort(404, "User not found")

    session['username'] = username
    return {"username": user.username, "age": user.age, "credits": user.credits}, 200


@auth.route("/logout", methods=["POST"])
def logout():
    username = session.get('username')
    if not username:
        abort(400, "Not logged in")
    session.pop('username', None)
    return "", 204
