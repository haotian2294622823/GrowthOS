from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

app = FastAPI(title="GrowthOS Learning API")

# --- 数据库：SQLite。数据存在 backend/growthos.db 这个文件里 ---
DATABASE_URL = "sqlite:///./growthos.db"
# check_same_thread=False：FastAPI 用多线程处理请求，SQLite 默认不允许跨线程用连接
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


class Base(DeclarativeBase):
    """所有模型的基类，SQLAlchemy 靠它收集表结构。"""


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))


# 建表：文件不存在会自动创建；已存在则跳过
Base.metadata.create_all(engine)


# --- 请求体模型（Pydantic，管 API 的形状）---
class CourseCreate(BaseModel):
    title: str = Field(min_length=1)


# --- 每个请求开一个数据库会话 ---
def get_session():
    with Session(engine) as session:
        yield session


# --- 首次启动塞两门示例课，方便你打开文件就能看到数据 ---
def seed_sample_courses():
    with Session(engine) as session:
        if session.scalar(select(Course).limit(1)) is None:
            session.add_all(
                [
                    Course(title="GrowthOS 开发记录"),
                    Course(title="数据库入门"),
                ]
            )
            session.commit()


seed_sample_courses()


# --- 接口 ---
@app.get("/api/courses")
def list_courses(session: Session = Depends(get_session)):
    """读取课程列表，每项含 id 和 title。"""
    courses = session.scalars(select(Course)).all()
    return [{"id": c.id, "title": c.title} for c in courses]


@app.post("/api/courses", status_code=201)
def create_course(payload: CourseCreate, session: Session = Depends(get_session)):
    """新建课程，返回 201 和新课程的 id、title。"""
    course = Course(title=payload.title)
    session.add(course)
    session.commit()
    session.refresh(course)  # 拿到数据库分配的 id
    return {"id": course.id, "title": course.title}
