import pytest

def test_user_creation_and_login(client):
    # Create a user
    response = client.post('/users/new', json={'username': 'testuser', 'age': 25})
    assert response.status_code == 201
    assert response.get_json()['username'] == 'testuser'
    assert response.get_json()['credits'] == 0

    # Login
    response = client.post('/login', json={'username': 'testuser'})
    assert response.status_code == 200
    assert response.get_json()['username'] == 'testuser'

def test_reward_system(client):
    # Create user and login
    client.post('/users/new', json={'username': 'rewarduser', 'age': 30})
    client.post('/login', json={'username': 'rewarduser'})

    # Get reward
    response = client.post('/users/reward')
    assert response.status_code == 200
    assert response.get_json()['credits'] == 3

    # Get reward again
    response = client.post('/users/reward')
    assert response.status_code == 200
    assert response.get_json()['credits'] == 6

def test_posts_and_likes(client):
    # Create users
    client.post('/users/new', json={'username': 'user1', 'age': 20})
    client.post('/users/new', json={'username': 'user2', 'age': 22})

    # Login user1 to get their id (implicitly via username)
    resp = client.post('/login', json={'username': 'user1'})
    user1_id = 1 # In memory db, first user should be 1

    # Create a post
    response = client.post('/posts/new', json={'author': user1_id, 'body': 'Hello world'})
    assert response.status_code == 201
    post_id = response.get_json()['id']

    # Like post as user2
    client.post('/login', json={'username': 'user2'})
    response = client.get(f'/posts/posts/{post_id}/like')
    assert response.status_code == 200

    # Check likes count
    response = client.get(f'/posts/posts/{post_id}/likes')
    assert response.get_json()['likes'] == 1

    # Check has_liked
    response = client.get(f'/users/posts/{post_id}/hasliked')
    assert response.get_json() is True

    # Unlike post
    response = client.get(f'/posts/posts/{post_id}/unlike')
    assert response.status_code == 200

    # Check likes count again
    response = client.get(f'/posts/posts/{post_id}/likes')
    assert response.get_json()['likes'] == 0

def test_delete_post(client):
    client.post('/users/new', json={'username': 'user1', 'age': 20})
    resp = client.post('/posts/new', json={'author': 1, 'body': 'To be deleted'})
    post_id = resp.get_json()['id']

    response = client.delete(f'/posts/posts/{post_id}/delete')
    assert response.status_code == 204

    response = client.get(f'/posts/posts/{post_id}/likes')
    assert response.status_code == 404
