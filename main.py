from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import List

app = FastAPI(title="Hệ thống Đăng ký Học viên")

# Giả lập cơ sở dữ liệu học viên hiện tại trong hệ thống (Mock Data)
# Dùng để kiểm tra bẫy email đã tồn tại
students_db = [
    {
        "full_name": "Tran Van B",
        "email": "existing@gmail.com",
        "age": 22,
        "course": "python",
        "phone": "0123456789"
    }
]

class StudentCreate(BaseModel):
    # Quy tắc 1 & Bẫy 1: full_name bắt buộc (không để default), độ dài >= 3 ký tự
    full_name: str = Field(..., min_length=3, description="Họ tên không được trống và ít nhất 3 ký tự")
    
    # Quy tắc 2 & Bẫy 2: email bắt buộc và tự động kiểm tra đúng định dạng qua EmailStr
    email: EmailStr = Field(..., description="Email học viên phải đúng định dạng")
    
    age: int = Field(..., ge=0, description="Tuổi học viên không được là số âm")
    course: str = Field(..., description="Khóa học đăng ký")
    phone: str = Field(..., description="Số điện thoại liên hệ")


@app.post("/students", status_code=status.HTTP_201_CREATED)
def register_student(student_data: StudentCreate):
    """
    API tiếp nhận request body, kiểm tra trùng lặp email và thêm mới học viên.
    """
    
    # Lấy email từ data mà client gửi lên (lúc này dữ liệu đã được Pydantic tự động validate xong cấu trúc)
    input_email = student_data.email
    
    # Bẫy 3: Kiểm tra nghiệp vụ - Email đã tồn tại trong hệ thống hay chưa
    for student in students_db:
        if student["email"] == input_email:
            # Nếu trùng, lập tức ném ra lỗi HTTP 400 Bad Request kèm thông điệp yêu cầu
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã tồn tại trong hệ thống"
            )
            
    # Nếu vượt qua tất cả các tầng validate, tiến hành chuyển đổi dữ liệu thành dict và lưu vào database
    new_student = student_data.model_dump()
    students_db.append(new_student)
    
    # Trả về kết quả thành công và thông tin học viên mới tạo
    return {
        "message": "Đăng ký học viên thành công",
        "student": new_student
    }