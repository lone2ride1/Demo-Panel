from fastapi import APIRouter, Depends, HTTPException, status
from database import get_db
from schemas import LoginResponse, UserLogin, UserResponse, UserCreate
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from database import get_db
from models import User
from utils.auth import verify_password, create_access_token, get_password_hash
from dependencies import get_current_user

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.post(
        "/login", 
        summary="Admin Login",
        response_model=LoginResponse
)
async def admin_login(
    user_credentials: UserLogin, 
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == user_credentials.email).first()

    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise  HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    
    if user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="Access denied (not admin)")


    access_token = create_access_token(data={"sub": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.post(
        '/create-user',
        response_model=UserResponse,
        summary="Create new user (only by Admin)"
)
async def create_user(
    user_credentials: UserCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied (Admin only)"
        )

    existing_user = db.query(User).filter(User.email == user_credentials.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already registered"
        )
    
    hashed_password= get_password_hash(user_credentials.password)

    new_user = User(
        first_name = user_credentials.first_name,
        last_name= user_credentials.last_name,
        email=user_credentials.email,
        password_hash= hashed_password,
        role=user_credentials.role
    )
    try:
        db.add(new_user)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        print(f"Sql error: {str(e)}")
    except Exception as e:
        print("Error inserting models: ", str(e))


@router.get(
        "/all-users",
        response_model=list[UserResponse],
        summary="Get all registered users"
)
async def get_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied (Admin only)"
        )

    return db.query(User).all()

