import pytest
from app import create_app, db
from app.config import Config
from app.models.user import User

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

def test_landing_page(client):
    res = client.get('/')
    assert res.status_code == 200
    assert b"SmartFit AI" in res.data

def test_register_route(client):
    res = client.post('/register', data={
        'name': 'Bob Smith',
        'email': 'bob@example.com',
        'password': 'password123',
        'age': '28',
        'gender': 'Male',
        'height': '180',
        'weight': '85',
        'goal': 'Weight Loss'
    }, follow_redirects=True)
    
    assert res.status_code == 200
    assert b"Registration successful" in res.data

def test_login_route_failure(client):
    res = client.post('/login', data={
        'email': 'nonexistent@example.com',
        'password': 'wrong'
    }, follow_redirects=True)
    
    assert res.status_code == 200
    assert b"Login unsuccessful" in res.data

def test_dashboard_redirect_unauthorized(client):
    # Try accessing dashboard without logging in
    res = client.get('/dashboard')
    assert res.status_code == 302
    assert 'login' in res.location

def test_dashboard_authenticated(client):
    # Register and login
    client.post('/register', data={
        'name': 'Bob Smith',
        'email': 'bob@example.com',
        'password': 'password123',
        'age': '28',
        'gender': 'Male',
        'height': '180',
        'weight': '85',
        'goal': 'Weight Loss'
    })
    client.post('/login', data={
        'email': 'bob@example.com',
        'password': 'password123'
    })
    res = client.get('/dashboard')
    assert res.status_code == 200
    assert b"Recommended Nutrition Plan" in res.data
    assert b"Recommended Exercise Regimen" in res.data

def test_prediction_flow(client):
    client.post('/register', data={
        'name': 'Bob Smith',
        'email': 'bob@example.com',
        'password': 'password123',
        'age': '28',
        'gender': 'Male',
        'height': '180',
        'weight': '85',
        'goal': 'Weight Loss'
    })
    client.post('/login', data={
        'email': 'bob@example.com',
        'password': 'password123'
    })
    
    # Predict form GET
    res = client.get('/predict')
    assert res.status_code == 200
    
    # Predict form POST
    res = client.post('/predict', data={
        'exercise_type': 'Running',
        'duration': '30',
        'heart_rate': '150',
        'body_temp': '38.0',
        'steps': '5000',
        'distance': '4.5'
    })
    assert res.status_code == 200
    assert b"AI Predicted Calorie Expenditure" in res.data
    assert b"Add Another Exercise" in res.data
    assert b"Download Full Report" in res.data

