import pytest
from app import create_app, db
from app.config import Config
from app.models.user import User
from app.models.prediction import Prediction
from app.models.food_entry import FoodEntry

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()

def test_user_password_hashing(client):
    user = User(  # type: ignore[call-arg]
        name="Test User",
        email="test@example.com",
        age=25,
        gender="Male",
        height=175.0,
        weight=70.0,
        goal="Maintain Weight"
    )
    user.set_password("securepassword")

    assert user.password_hash != "securepassword"
    assert user.check_password("securepassword") is True
    assert user.check_password("wrongpassword") is False

def test_user_relations(client):
    user = User(  # type: ignore[call-arg]
        name="Test User",
        email="test@example.com",
        age=25,
        gender="Male",
        height=175.0,
        weight=70.0,
        goal="Maintain Weight"
    )
    user.set_password("password")
    db.session.add(user)
    db.session.commit()
    
    # Add food entry
    food = FoodEntry(  # type: ignore[call-arg]
        user_id=user.id,
        meal_type="Breakfast",
        food_name="Oatmeal",
        calories=150.0,
        quantity=1.5
    )
    db.session.add(food)

    # Add prediction
    pred = Prediction(  # type: ignore[call-arg]
        user_id=user.id,
        exercise_type="Running",
        duration=20.0,
        heart_rate=150.0,
        body_temp=38.0,
        predicted_calories=250.0
    )
    db.session.add(pred)
    db.session.commit()
    
    assert len(user.food_entries) == 1
    assert user.food_entries[0].food_name == "Oatmeal"
    assert len(user.predictions) == 1
    assert user.predictions[0].exercise_type == "Running"
