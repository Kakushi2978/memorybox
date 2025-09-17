import pytest
from app import app, db, Entry, User
from flask import url_for
from werkzeug.security import generate_password_hash

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Create a test user
            user = User(email='test@example.com', password=generate_password_hash('password'))
            db.session.add(user)
            db.session.commit()
        yield client
        with app.app_context():
            db.drop_all()

def login(client):
    return client.post('/login', data=dict(
        email='test@example.com',
        password='password'  # Assuming password check is mocked or bypassed for test
    ), follow_redirects=True)

def test_memorybox_add_entry(client):
    login(client)
    response = client.post('/memorybox', data={
        'action': 'add',
        'title': 'Test Entry',
        'content': 'This is a test content',
        'category': 'Test'
    }, follow_redirects=True)
    assert b'Entry added successfully' in response.data
    assert b'Test Entry' in response.data

def test_memorybox_edit_entry(client):
    login(client)
    # Add entry first
    client.post('/memorybox', data={
        'action': 'add',
        'title': 'Entry to Edit',
        'content': 'Original content',
        'category': 'Edit'
    }, follow_redirects=True)
    entry = Entry.query.filter_by(title='Entry to Edit').first()
    response = client.post('/memorybox', data={
        'action': 'edit',
        'entry_id': entry.id,
        'title': 'Edited Entry',
        'content': 'Edited content',
        'category': 'Edited'
    }, follow_redirects=True)
    assert b'Entry updated successfully' in response.data
    assert b'Edited Entry' in response.data

def test_memorybox_delete_entry(client):
    login(client)
    # Add entry first
    client.post('/memorybox', data={
        'action': 'add',
        'title': 'Entry to Delete',
        'content': 'Content to delete',
        'category': 'Delete'
    }, follow_redirects=True)
    entry = Entry.query.filter_by(title='Entry to Delete').first()
    response = client.post('/memorybox', data={
        'action': 'delete',
        'entry_id': entry.id
    }, follow_redirects=True)
    assert b'Entry deleted successfully' in response.data
    assert b'Entry to Delete' not in response.data

def test_memorybox_access_requires_login(client):
    response = client.get('/memorybox', follow_redirects=True)
    assert b'Login' in response.data

def test_settings_get_requires_login(client):
    response = client.get('/memorybox/settings', follow_redirects=True)
    assert b'Login' in response.data

def test_settings_get_current_settings(client):
    login(client)
    response = client.get('/memorybox/settings')
    assert response.status_code == 200
    data = response.get_json()
    assert 'display_name' in data
    assert 'email' in data
    assert 'theme' in data
    assert 'email_notifications' in data
    assert 'backup_reminders' in data
    assert 'profile_private' in data
    assert data['email'] == 'test@example.com'
    assert data['theme'] == 'light'
    assert data['email_notifications'] is True
    assert data['backup_reminders'] is True
    assert data['profile_private'] is False

def test_settings_update_valid_data(client):
    login(client)
    response = client.post('/memorybox/settings', json={
        'display_name': 'Test User',
        'email': 'newemail@example.com',
        'theme': 'dark',
        'email_notifications': False,
        'backup_reminders': False,
        'profile_private': True
    })
    assert response.status_code == 200
    data = response.get_json()
    assert 'message' in data
    assert 'Settings updated successfully' in data['message']

    # Verify changes in DB
    user = User.query.filter_by(email='newemail@example.com').first()
    assert user.display_name == 'Test User'
    assert user.theme == 'dark'
    assert user.email_notifications is False
    assert user.backup_reminders is False
    assert user.profile_private is True

def test_settings_update_password_valid(client):
    login(client)
    response = client.post('/memorybox/settings', json={
        'password': 'newpassword123',
        'confirm_password': 'newpassword123'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert 'message' in data

    # Verify password change
    user = User.query.filter_by(email='test@example.com').first()
    from werkzeug.security import check_password_hash
    assert check_password_hash(user.password, 'newpassword123')

def test_settings_update_invalid_password_mismatch(client):
    login(client)
    response = client.post('/memorybox/settings', json={
        'password': 'newpassword123',
        'confirm_password': 'differentpassword'
    })
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Passwords do not match' in data['error']

def test_settings_update_invalid_password_weak(client):
    login(client)
    response = client.post('/memorybox/settings', json={
        'password': '123',
        'confirm_password': '123'
    })
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Password must be at least 8 characters long' in data['error']

def test_settings_update_invalid_email_duplicate(client):
    # Create another user
    with app.app_context():
        user2 = User(email='existing@example.com', password=generate_password_hash('password'))
        db.session.add(user2)
        db.session.commit()

    login(client)
    response = client.post('/memorybox/settings', json={
        'email': 'existing@example.com'
    })
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Email already in use' in data['error']
