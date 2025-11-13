from app import db, User

def reset_database():
    print("🗑️  Dropping existing tables...")
    db.drop_all()

    print("🔄 Creating new tables...")
    db.create_all()

    print("👤 Creating admin user...")
    admin = User(username="admin", email="admin@travelguide.com")
    admin.set_password("admin123")  # ✅ this will now hash and save the password
    db.session.add(admin)
    db.session.commit()

    print("✅ Database structure created successfully!")
