# Initializes the user table with an admin user
from database import SessionLocal
from models import User
from sqlalchemy.exc import SQLAlchemyError
from utils.auth import get_password_hash

def init():
    db = SessionLocal()
    try:
        count_admin = db.query(User).filter(User.role == "Admin").count()
        if count_admin == 0:
            hashed_password = get_password_hash("SecurePass123!")
            db_user = User(
                first_name="John",
                last_name="Doe",
                email="john.doe@example.com",
                password_hash=hashed_password,
                role="Admin"
            )

            db.add(db_user)
            db.commit()
            print("Data initialise in User Table")
        else:
            print("Data already exists")
    except SQLAlchemyError as e:
        return {
            "message":f"Sql error: {str(e)}"
        }
    except Exception as e:
        db.rollback()
        print("Error inserting models: ", str(e))
    finally:
        db.close()