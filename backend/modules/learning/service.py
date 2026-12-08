"""Learning 模块的业务逻辑：只和数据库打交道，不关心 HTTP。

其他模块（以后的时间轴、AI 助手等）可以直接 import 这里的函数复用。
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from modules.learning.models import Course, Lesson


def list_courses(session: Session) -> list[Course]:
    return list(session.scalars(select(Course)).all())


def create_course(session: Session, title: str) -> Course:
    course = Course(title=title)
    session.add(course)
    session.commit()
    session.refresh(course)  # 拿到数据库分配的 id
    return course


def seed_sample_courses(session: Session) -> None:
    """首次启动塞两门示例课（并给第一门课挂一节样片），方便打开就能看到数据。"""
    if session.scalar(select(Course).limit(1)) is None:
        first_course = Course(title="GrowthOS 开发记录")
        second_course = Course(title="数据库入门")
        session.add_all([first_course, second_course])
        session.flush()  # 先拿到 first_course.id，再挂课时
        session.add(
            Lesson(
                course_id=first_course.id,
                title="第 1 节：样片播放测试",
                position=1,
                video_key="intro.mp4",
            )
        )
        session.commit()

def create_lesson(
    session: Session,
    course_id: int,
    title: str,
    video_key: str,
) -> Lesson | None:
    """给指定课程添加一节课时；课程不存在时返回 None。"""
    course = session.get(Course, course_id)
    if course is None:
        return None

    max_pos = session.scalar(
        select(func.max(Lesson.position)).where(Lesson.course_id == course_id)
    )
    next_position = (max_pos or 0) + 1

    lesson = Lesson(
        course_id=course_id,
        title=title,
        position=next_position,
        video_key=video_key,
    )
    session.add(lesson)
    session.commit()
    session.refresh(lesson)
    return lesson


def get_course_with_lessons(
    session: Session,
    course_id: int,
) -> tuple[Course, list[Lesson]] | None:
    """查询指定课程及其按 position 升序排列的课时列表；课程不存在返回 None。"""
    course = session.get(Course, course_id)
    if course is None:
        return None

    lessons = list(
        session.scalars(
            select(Lesson)
            .where(Lesson.course_id == course_id)
            .order_by(Lesson.position)
        ).all()
    )
    return course, lessons
