"""GrowthOS 后端总入口：只负责创建应用、建表、挂载各模块路由。"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import Base, engine
from modules.learning import models as learning_models  # noqa: F401  导入后 Base 才认识这些表
from modules.learning.router import router as learning_router
from modules.learning.service import seed_sample_courses

MEDIA_DIR = Path(__file__).resolve().parent / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # 启动时：建表（已存在则跳过）+ 塞示例数据
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_sample_courses(session)
    yield


app = FastAPI(title="GrowthOS API", lifespan=lifespan)

# 允许本地 Next.js 前端（3000 端口）跨域请求本后端
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(learning_router)

# 挂载本地视频目录：浏览器访问 /media/intro.mp4 即可播放并支持拖进度条
app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")
