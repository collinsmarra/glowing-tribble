import sqlalchemy as sqla
import sqlalchemy.orm as sqla_orm
from api.app import db


class Updateable:
    def update(self, data):
        for attr, value in data.items():
            setattr(self, attr, value)


class Users(db.Model):
    __tablename__ = 'users'
    id = sqla.Column(sqla.Integer, primary_key=True)
    username = sqla.Column(sqla.String, nullable=False, unique=True)
    age = sqla.Column(sqla.Integer, nullable=False)
    credits = sqla.Column(sqla.Integer, default=0, nullable=False)
    liked = sqla_orm.relationship(
        'PostLike',
        foreign_keys='PostLike.user_id',
        backref='username_backref', lazy='dynamic'
    )

    def __repr__(self):
        return f"<User {self.username}>"

    def like_post(self, post):
        if not self.has_liked_post(post):
            like = PostLike(user_id=self.id, post_id=post.id)
            db.session.add(like)

    def unlike_post(self, post):
        if self.has_liked_post(post):
            like = db.session.scalar(
                PostLike.select().filter_by(
                    user_id=self.id, post_id=post.id
                )
            )
            if like:
                db.session.delete(like)
                
    def has_liked_post(self, post):
        qry = sqla.select(sqla.func.count(PostLike.id)).where(
            PostLike.user_id == self.id,
            PostLike.post_id == post.id
        )
        vv = db.session.execute(qry)
        return vv.scalar() > 0

    def likes(self):
        """
            generate the posts that the user likes
        """
        return [pl.post for pl in self.liked]


class Posts(db.Model):
    __tablename__ = "posts"
    id = sqla.Column(sqla.Integer, primary_key=True)
    author = sqla.Column(sqla.Integer, sqla.ForeignKey(Users.id))
    body = sqla.Column(sqla.Text)
    likes = sqla_orm.relationship(
        'PostLike', backref='post', lazy='dynamic')

    def __repr__(self):
        return f"<Post {self.id} by User {self.author}>"


class PostLike(db.Model):

    __tablename__ = "post_like"
    id = sqla.Column(sqla.Integer, primary_key=True)
    user_id = sqla.Column(sqla.Integer, sqla.ForeignKey(Users.id))
    post_id = sqla.Column(sqla.Integer, sqla.ForeignKey(Posts.id))


db.create_all()
