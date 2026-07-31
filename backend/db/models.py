from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey
from sqlalchemy.sql import func
from backend.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=True)
    email = Column(String(100), unique=True, nullable=True)
    department = Column(String(100), nullable=True)
    avatar = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    create_time = Column(DateTime, server_default=func.now())
    last_login = Column(DateTime, nullable=True)


class QueryLog(Base):
    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    timestamp = Column(DateTime, server_default=func.now(), index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    confidence = Column(Float, default=0)
    status = Column(String(20), default="success")
    user_agent = Column(String(500), nullable=True)
    client_ip = Column(String(50), nullable=True)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size = Column(Integer, default=0)
    upload_time = Column(DateTime, server_default=func.now())
    status = Column(String(20), default="uploading")
    is_indexed = Column(Boolean, default=False)
    chunk_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    create_time = Column(DateTime, server_default=func.now())
    last_login = Column(DateTime, nullable=True)


class HotTopic(Base):
    __tablename__ = "hot_topics"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(255), nullable=False)
    click_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)


class SystemConfig(Base):
    __tablename__ = "system_configs"

    id = Column(Integer, primary_key=True, index=True)
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(Text, nullable=True)
    description = Column(String(500), nullable=True)
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class QueryFeedback(Base):
    __tablename__ = "query_feedback"

    id = Column(Integer, primary_key=True, index=True)
    query_log_id = Column(Integer, ForeignKey("query_logs.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rating = Column(String(10), nullable=False)
    comment = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class QueryFavorite(Base):
    __tablename__ = "query_favorites"

    id = Column(Integer, primary_key=True, index=True)
    query_log_id = Column(Integer, ForeignKey("query_logs.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    create_time = Column(DateTime, server_default=func.now())


class RagEvalQuestion(Base):
    __tablename__ = "rag_eval_questions"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    expected_sources = Column(Text, nullable=True)
    category = Column(String(50), nullable=True)
    difficulty = Column(String(20), default="medium")
    create_time = Column(DateTime, server_default=func.now())


class RagEvalRun(Base):
    __tablename__ = "rag_eval_runs"

    id = Column(Integer, primary_key=True, index=True)
    eval_id = Column(Integer, ForeignKey("rag_eval_questions.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    hit_sources = Column(Text, nullable=True)
    hit_rate = Column(Float, default=0)
    duration_ms = Column(Integer, default=0)
    prompt_version = Column(String(50), nullable=True)
    reranker_enabled = Column(Boolean, default=False)
    create_time = Column(DateTime, server_default=func.now())