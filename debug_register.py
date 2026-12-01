from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

db = SessionLocal()
try:
    print("Attempting to hash password...")
    hashed = get_password_hash("supersecretpassword123")
    print(f"Hash successful: {hashed[:10]}...")
    
    print("Attempting to create user object...")
    new_user = User(email="debug@example.com", hashed_password=hashed)
    
    print("Attempting to save to database...")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    print(f"Success! User ID: {new_user.id}")
    
except Exception as e:
    print(f"\n--- ERROR CAUGHT ---")
    import traceback
    traceback.print_exc()
finally:
    db.close()
