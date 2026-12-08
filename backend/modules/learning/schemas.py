"""Learning 模块的接口契约（Pydantic）：规定请求体和响应体的形状。"""

from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    title: str = Field(min_length=1)


class CourseOut(BaseModel):
    id: int
    title: str


class LessonCreate(BaseModel):
    title: str = Field(min_length=1)
    video_key: str = Field(min_length=1)


class LessonOut(BaseModel):
    id: int
    title: str
    position: int


class LessonDetailOut(LessonOut):
    video_url: str


class CourseDetailOut(BaseModel):
    id: int
    title: str
    lessons: list[LessonDetailOut]
    completed_lessons: int
    total_lessons: int
