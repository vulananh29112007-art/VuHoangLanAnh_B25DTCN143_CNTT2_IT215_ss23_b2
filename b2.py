from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

# 1. CẤU HÌNH CORS

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 2. DỮ LIỆU GIẢ

TOKENS = {
    "admin-token": {
        "username": "admin01",
        "role": "admin",
        "is_active": True,
    },
    "user-token": {
        "username": "student01",
        "role": "user",
        "is_active": True,
    },
    "locked-token": {
        "username": "locked01",
        "role": "user",
        "is_active": False,
    },
}


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# 3. AUTHENTICATION

def get_current_user(
    token: str = Depends(oauth2_scheme)
):
    user = TOKENS.get(token)

    # Token không tồn tại
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    # Tài khoản bị khóa
    if not user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="User is inactive",
        )

    return user


# 4. AUTHORIZATION

def require_admin(
    current_user: dict = Depends(get_current_user)
):
    # Chỉ admin được phép
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin permission required",
        )

    return current_user


# 5. API PUBLIC

@app.get("/health")
def health_check():
    return {
        "status": "UP"
    }


# 6. API CẦN ĐĂNG NHẬP

@app.get("/courses")
def get_courses(
    current_user: dict = Depends(get_current_user)
):
    return {
        "items": [
            {
                "id": 1,
                "name": "FastAPI Basic"
            },
            {
                "id": 2,
                "name": "FastAPI Security"
            }
        ]
    }


# 7. API CHỈ ADMIN

@app.delete("/admin/courses/{course_id}")
def delete_course(
    course_id: int,
    current_user: dict = Depends(require_admin),
):
    return {
        "message": f"Course {course_id} has been deleted",
        "deleted_by": current_user["username"],
    }