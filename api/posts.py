from flask import current_app, request, jsonify, Blueprint, session, abort
import sqlalchemy as sqla
from api.app import db
from api.models import Users, Posts

posts = Blueprint('posts', __name__)


@posts.route("/new", methods=["POST"])
def new():
    data = request.get_json()
    if not data or 'author' not in data or 'body' not in data:
        abort(400, "Author and body are required")
    post = Posts(author=data['author'], body=data['body'])
    db.session.add(post)
    db.session.commit()
    return jsonify({"id": post.id, "author": post.author, "body": post.body}), 201


@posts.route("/posts/<int:id>/delete", methods=["DELETE"])
def delete(id):
    post = db.session.scalar(
        Posts.select().filter_by(id=id))
    if not post:
        abort(404, "Post not found")
    db.session.delete(post)
    db.session.commit()
    return "", 204


@posts.route("/posts/<int:id>/like", methods=["GET"])
def like(id):
    username = session.get('username')
    if not username:
        abort(401, "Unauthorized")
    user = db.session.scalar(
        Users.select().filter_by(username = username))
    post = db.session.scalar(
        Posts.select().filter_by(id=id))
    if not post:
        abort(404, "Post not found")
    user.like_post(post)
    db.session.commit()
    return jsonify(f"<Post {post.id}>")


@posts.route("/posts/<int:id>/unlike", methods=["GET"])
def unlike(id):
    username = session.get('username')
    if not username:
        abort(401, "Unauthorized")
    user = db.session.scalar(
        Users.select().filter_by(username = username))
    post = db.session.scalar(
        Posts.select().filter_by(id=id))
    if not post:
        abort(404, "Post not found")
    user.unlike_post(post)
    db.session.commit()
    return jsonify(f"<Post {post.id}>")


@posts.route("/posts/<int:id>/likes", methods=["GET"])
def likes(id):
    post = db.session.scalar(
        Posts.select().filter_by(
            id = id))
    if not post:
        abort(404, "Post not found")
    data = {"likes": post.likes.count()}
    return  jsonify(data)
