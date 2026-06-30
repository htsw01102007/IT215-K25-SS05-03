from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Course Registration System")

# Hệ thống Cơ sở dữ liệu giả lập (Mock DB)
students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]
courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]
registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

# Định nghĩa Model tiếp nhận dữ liệu đầu vào từ Request Body
class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int

@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(reg: RegistrationCreate):
    # --- TRẠM 1: Kiểm tra student_id có tồn tại không ---
    student_exists = any(s["id"] == reg.student_id for s in students)
    if not student_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
        
    # --- TRẠM 2: Kiểm tra course_id có tồn tại không và lấy sức chứa (capacity) ---
    target_course = next((c for c in courses if c["id"] == reg.course_id), None)
    if not target_course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        
    # --- TRẠM 3: Kiểm tra bẫy đăng ký trùng ---
    for r in registrations:
        if r["student_id"] == reg.student_id and r["course_id"] == reg.course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Student already registered this course"
            )
            
    # --- TRẠM 4: Kiểm tra bẫy sĩ số khóa học đầy ---
    current_enrolled = sum(1 for r in registrations if r["course_id"] == reg.course_id)
    if current_enrolled >= target_course["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Course is full"
        )
        
    # HOÀN THÀNH: Nếu vượt qua tất cả các trạm kiểm tra
    new_reg = {
        "id": len(registrations) + 1,
        "student_id": reg.student_id,
        "course_id": reg.course_id
    }
    registrations.append(new_reg)
    
    return {
        "message": "Registration created successfully",
        "data": new_reg
    }