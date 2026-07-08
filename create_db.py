from app import create_app, db

app = create_app()

with app.app_context():
    print("Initializing Database tables...")
    db.create_all()
    print("Database tables initialized successfully in instance/calorie_app.db!")
