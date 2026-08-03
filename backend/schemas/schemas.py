from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="用户问题")


class SourceDocument(BaseModel):
    chunk_id: int
    source: str
    content: str
    page: Optional[int] = None
    similarity_score: float = 0.0
    full_path: Optional[str] = None


class RetrievedChunk(BaseModel):
    chunk_id: int
    similarity_score: float
    source: str


class QueryResponse(BaseModel):
    answer: str = ""
    sources: List[SourceDocument] = []
    confidence: int = 0
    status: str = "success"
    used_chunks: List[int] = []
    retrieved_chunks: List[RetrievedChunk] = []
    related_questions: List[str] = []
    query_log_id: Optional[int] = None


class QueryLogResponse(BaseModel):
    id: int
    timestamp: datetime
    question: str
    answer: str
    confidence: float
    status: str

    class Config:
        from_attributes = True


class HotTopicsResponse(BaseModel):
    hot_topics: List[str] = []


class KnowledgeOverviewResponse(BaseModel):
    total_chunks: int = 0
    total_documents: int = 0
    document_list: List[str] = []


class HealthResponse(BaseModel):
    status: str = "healthy"
    service: str = "NovaTech 智能知识助手"
    version: str = "4.0.0"
    mode: str = "user"
    port: int = 5000


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminLoginResponse(BaseModel):
    status: str = "success"
    token: str = ""
    message: str = ""
    user_info: Optional[dict] = None


class DashboardStats(BaseModel):
    total_queries: int = 0
    today_queries: int = 0
    total_documents: int = 0
    total_chunks: int = 0
    avg_confidence: float = 0.0
    helpful_count: int = 0
    useless_count: int = 0
    recent_queries: List[dict] = []
    docs_change: str = "+0"
    queries_change: str = "+0%"
    rate_change: str = "+0%"
    feedback_change: str = "+0%"
    active_users: int = 0


class DocumentUploadResponse(BaseModel):
    status: str = "success"
    message: str = ""
    filename: str = ""
    file_size: int = 0
    chunk_count: int = 0
    doc_status: str = "completed"


class DocumentListResponse(BaseModel):
    documents: List[dict] = []
    total: int = 0


class ApiDocsResponse(BaseModel):
    version: str
    mode: str
    endpoints: dict


class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=128, description="密码")
    display_name: Optional[str] = Field(None, max_length=100, description="显示昵称")
    email: Optional[str] = Field(None, max_length=100, description="邮箱")
    department: Optional[str] = Field(None, max_length=100, description="部门")


class UserLoginRequest(BaseModel):
    username: str = Field(..., min_length=1, description="用户名")
    password: str = Field(..., min_length=1, description="密码")


class UserInfoResponse(BaseModel):
    id: int
    username: str
    display_name: Optional[str] = None
    email: Optional[str] = None
    department: Optional[str] = None
    avatar: Optional[str] = None
    is_active: bool = True
    create_time: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserAuthResponse(BaseModel):
    status: str = "success"
    token: str = ""
    message: str = ""
    user_info: Optional[UserInfoResponse] = None


class UserProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = Field(None, max_length=100)
    email: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    avatar: Optional[str] = None


class FeedbackRequest(BaseModel):
    query_log_id: int = Field(..., ge=1, description="查询日志ID")
    rating: str = Field(..., pattern="^(up|down)$", description="评分: up=👍, down=👎")
    comment: Optional[str] = Field(None, max_length=1000, description="备注")


class FeedbackResponse(BaseModel):
    id: int
    query_log_id: int
    rating: str
    comment: Optional[str] = None
    create_time: Optional[datetime] = None
    update_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class FeedbackStatsResponse(BaseModel):
    query_log_id: int
    up_count: int = 0
    down_count: int = 0
    user_rating: Optional[str] = None


class EvalQuestionCreateRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    expected_sources: Optional[str] = Field(None, max_length=2000)
    category: Optional[str] = Field(None, max_length=50)
    difficulty: str = Field("medium", pattern="^(easy|medium|hard)$")


class EvalQuestionUpdateRequest(BaseModel):
    question: Optional[str] = Field(None, min_length=1, max_length=1000)
    expected_sources: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = Field(None, pattern="^(easy|medium|hard)$")


class EvalQuestionResponse(BaseModel):
    id: int
    question: str
    expected_sources: Optional[str] = None
    category: Optional[str] = None
    difficulty: str
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class EvalRunResponse(BaseModel):
    id: int
    eval_id: int
    question: str
    answer: Optional[str] = None
    hit_sources: Optional[str] = None
    hit_rate: float = 0
    duration_ms: int = 0
    prompt_version: Optional[str] = None
    reranker_enabled: bool = False
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class EvalRunResultResponse(BaseModel):
    question_id: int
    question: str
    answer: str
    hit_rate: float
    duration_ms: int
    hit_sources: list = []
    expected_sources: list = []


class EvalRunStatsResponse(BaseModel):
    total_runs: int = 0
    avg_hit_rate: float = 0
    avg_duration_ms: float = 0