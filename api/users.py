from flask import Blueprint, current_app, request, session, abort, jsonify
from api.app import db
from api.models import Users, Posts

users = Blueprint('users', __name__)

@users.route("/new", methods=['POST'])
def new():
    data = request.get_json()
    username = data.get('username')
    age = data.get('age')
    if not username or not age:
        abort(400, "Username and age are required")
    user = Users(username=username, age=age)
    db.session.add(user)
    db.session.commit()
    user = db.session.scalar(
        Users.select().filter_by(username=username))
    return {"username": user.username, "age": user.age, "credits": user.credits}, 201

@users.route("/posts/<int:id>/hasliked", methods=['GET'])
def has_liked(id):
   username = session.get('username')
   if not username:
       abort(401, "Unauthorized")
   user = db.session.scalar(
       Users.select().filter_by(username=username))
   post = db.session.scalar(
       Posts.select().filter_by(id=id))
   if not post:
       abort(404, "Post not found")
   return jsonify(user.has_liked_post(post))

@users.route("/reward", methods=['POST'])
def reward():
    username = session.get('username')
    if not username:
        abort(401, "Unauthorized")
    user = db.session.scalar(
        Users.select().filter_by(username=username))
    if not user:
        abort(404, "User not found")
    user.credits += 3
    db.session.commit()
    return {"username": user.username, "credits": user.credits}, 200
