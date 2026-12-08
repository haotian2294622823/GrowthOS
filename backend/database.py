"""公共数据库底座：所有业务模块共用同一个 engine、Base 和会话。"""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

# 用当前文件所在目录定位数据库，不管从哪个目录启动 uvicorn，都读写同一个 growthos.db
BACKEND_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{(BACKEND_DIR / 'growthos.db').as_posix()}"

# check_same_thread=False：FastAPI 用多线程处理请求，SQLite 默认不允许跨线程用连接
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


class Base(DeclarativeBase):
    """所有模型的基类，SQLAlchemy 靠它收集表结构。"""


def get_session():
    """每个请求开一个数据库会话，请求结束自动关闭。"""
    with Session(engine) as session:
        yield session
