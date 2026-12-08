"""Learning 模块的 HTTP 路由：接请求 → 调 service → 返回响应。"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from modules.learning import service
from modules.learning.schemas import (
    CourseCreate,
    CourseDetailOut,
    CourseOut,
    LessonCreate,
    LessonDetailOut,
    LessonOut,
)

# prefix 统一加上 /api/courses，下面的路径只写剩下的部分
router = APIRouter(prefix="/api/courses", tags=["learning"])


@router.get("", response_model=list[CourseOut])
def list_courses(session: Session = Depends(get_session)):
    """读取课程列表，每项含 id 和 title。"""
    return service.list_courses(session)


@router.post("", status_code=201, response_model=CourseOut)
def create_course(payload: CourseCreate, session: Session = Depends(get_session)):
    """新建课程，返回 201 和新课程的 id、title。"""
    return service.create_course(session, payload.title)


@router.get("/{course_id}", response_model=CourseDetailOut)
def get_course_detail(course_id: int, session: Session = Depends(get_session)):
    """读取课程详情，含按顺序排列的课时数组、已完成数与总课时数。"""
    result = service.get_course_with_lessons(session, course_id)
    if result is None:
        raise HTTPException(status_code=404, detail="课程不存在")

    course, lessons = result
    lesson_items = [
        LessonDetailOut(
            id=lesson.id,
            title=lesson.title,
            position=lesson.position,
            video_url=f"/media/{lesson.video_key}",
        )
        for lesson in lessons
    ]
    return CourseDetailOut(
        id=course.id,
        title=course.title,
        lessons=lesson_items,
        completed_lessons=0,
        total_lessons=len(lesson_items),
    )


@router.post("/{course_id}/lessons", status_code=201, response_model=LessonOut)
def create_lesson(
    course_id: int,
    payload: LessonCreate,
    session: Session = Depends(get_session),
):
    """给指定课程添加课时，自动排在当前课程末尾。"""
    lesson = service.create_lesson(
        session, course_id, payload.title, payload.video_key
    )
    if lesson is None:
        raise HTTPException(status_code=404, detail="课程不存在")
    return lesson
