import os
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Request, Depends, Header, Query
from fastapi import UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from backend.core.rag_engine import RAGEngine
from backend.services.knowledge_service import KnowledgeService
from backend.config.settings import settings
from backend.db.database import get_db
from backend.db.models import QueryLog
from backend.db.repository import QueryLogRepository, UserRepository, FeedbackRepository, FavoriteRepository
from backend.schemas.schemas import (
    QueryRequest, QueryResponse, HotTopicsResponse,
    KnowledgeOverviewResponse, HealthResponse, ApiDocsResponse,
    UserRegisterRequest, UserLoginRequest, UserAuthResponse,
    UserInfoResponse, UserProfileUpdateRequest,
    FeedbackRequest, FeedbackResponse, FeedbackStatsResponse
)
from backend.core.auth import generate_token, verify_token, hash_password, verify_password

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["用户接口"])

rag_engine = None
knowledge_service = None


def init_rag_engine(engine: RAGEngine):
    global rag_engine, knowledge_service
    rag_engine = engine
    knowledge_service = KnowledgeService(engine)


async def get_current_user(authorization: str = Header("")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未授权访问，请先登录")

    token = authorization.split(" ")[1]
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token无效或已过期，请重新登录")

    if payload.get("type") != "user":
        raise HTTPException(status_code=401, detail="无效的用户令牌")

    return payload


@router.post("/auth/register", response_model=UserAuthResponse)
async def register(body: UserRegisterRequest, db: AsyncSession = Depends(get_db)):
    username = body.username.strip()

    existing = await UserRepository.get_by_username(db, username)
    if existing:
        raise HTTPException(status_code=400, detail="用户名已被注册")

    if body.email:
        existing_email = await UserRepository.get_by_email(db, body.email)
        if existing_email:
            raise HTTPException(status_code=400, detail="邮箱已被注册")

    pw_hash = hash_password(body.password)
    user = await UserRepository.create(
        db=db,
        username=username,
        password_hash=pw_hash,
        display_name=body.display_name,
        email=body.email,
        department=body.department
    )

    if not user:
        raise HTTPException(status_code=500, detail="用户创建失败")

    token = generate_token(
        {"user_id": user.id, "username": user.username, "type": "user"},
        expires_hours=settings.USER_TOKEN_EXPIRE
    )

    return UserAuthResponse(
        status="success",
        token=token,
        message="注册成功",
        user_info=UserInfoResponse.model_validate(user)
    )


@router.post("/auth/login", response_model=UserAuthResponse)
async def login(body: UserLoginRequest, db: AsyncSession = Depends(get_db)):
    username = body.username.strip()

    user = await UserRepository.get_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")

    await UserRepository.update_last_login(db, user.id)

    token = generate_token(
        {"user_id": user.id, "username": user.username, "type": "user"},
        expires_hours=settings.USER_TOKEN_EXPIRE
    )

    return UserAuthResponse(
        status="success",
        token=token,
        message="登录成功",
        user_info=UserInfoResponse.model_validate(user)
    )


@router.get("/auth/me", response_model=UserInfoResponse)
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user = await UserRepository.get_by_id(db, current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserInfoResponse.model_validate(user)


@router.put("/auth/me", response_model=UserInfoResponse)
async def update_me(
    body: UserProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current_user["user_id"]
    await UserRepository.update_profile(
        db, user_id,
        display_name=body.display_name,
        email=body.email,
        department=body.department,
        avatar=body.avatar
    )
    user = await UserRepository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserInfoResponse.model_validate(user)


@router.post("/query", response_model=QueryResponse)
async def query(
    request: Request,
    body: QueryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        question = body.question.strip()
        if not question:
            return JSONResponse(
                status_code=400,
                content={
                    "answer": "请输入有效的问题",
                    "sources": [],
                    "confidence": 0,
                    "status": "failed",
                    "used_chunks": [],
                    "retrieved_chunks": []
                }
            )

        result = knowledge_service.query(question)

        client_ip = request.client.host if request.client else None
        user_id = current_user.get("user_id") if current_user else None
        query_log_id = await knowledge_service.log_query(
            question, result, db=db,
            client_ip=client_ip, user_id=user_id
        )

        if query_log_id is not None:
            result["query_log_id"] = query_log_id

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/query-history")
async def get_query_history(
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await QueryLogRepository.get_list_by_user(
            db, current_user["user_id"], page=page, page_size=page_size
        )
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        logger.error(f"Query history error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    body: FeedbackRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query_log = await QueryLogRepository.get_by_id(db, body.query_log_id)
    if not query_log:
        raise HTTPException(status_code=404, detail="查询记录不存在")

    fb = await FeedbackRepository.upsert(
        db=db,
        query_log_id=body.query_log_id,
        user_id=current_user["user_id"],
        rating=body.rating,
        comment=body.comment
    )
    if not fb:
        raise HTTPException(status_code=500, detail="反馈提交失败")
    return FeedbackResponse.model_validate(fb)


@router.get("/feedback", response_model=FeedbackStatsResponse)
async def get_feedback_stats(
    query_log_id: int = Query(..., ge=1),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query_log = await QueryLogRepository.get_by_id(db, query_log_id)
    if not query_log:
        raise HTTPException(status_code=404, detail="查询记录不存在")

    stats = await FeedbackRepository.get_stats(db, query_log_id)
    user_fb = await FeedbackRepository.get_by_query_and_user(
        db, query_log_id, current_user["user_id"]
    )
    return FeedbackStatsResponse(
        query_log_id=query_log_id,
        up_count=stats.get("up", 0),
        down_count=stats.get("down", 0),
        user_rating=user_fb.rating if user_fb else None
    )


@router.delete("/feedback")
async def delete_feedback(
    query_log_id: int = Query(..., ge=1),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    success = await FeedbackRepository.delete(
        db, query_log_id=query_log_id, user_id=current_user["user_id"]
    )
    if success:
        return {"status": "success", "message": "反馈已删除"}
    raise HTTPException(status_code=404, detail="反馈记录不存在")


@router.get("/hot_topics", response_model=HotTopicsResponse)
async def hot_topics(limit: int = 6, db: AsyncSession = Depends(get_db)):
    try:
        # 优先从数据库获取按点击量排序的热门话题
        from backend.db.models import HotTopic
        from sqlalchemy import select
        
        result = await db.execute(
            select(HotTopic.topic)
            .where(HotTopic.is_active == True)
            .order_by(HotTopic.click_count.desc(), HotTopic.sort_order.asc())
            .limit(limit)
        )
        db_topics = [row[0] for row in result.fetchall()]
        
        if db_topics:
            return {"hot_topics": db_topics}
        
        # 数据库无数据时，使用RAG引擎的默认话题
        topics = rag_engine.get_hot_topics(limit=limit)
        return {"hot_topics": topics}
    except Exception as e:
        logger.error(f"Hot topics error: {e}")
        # 出错时回退到RAG引擎
        try:
            topics = rag_engine.get_hot_topics(limit=limit)
            return {"hot_topics": topics}
        except:
            return {"hot_topics": []}


@router.get("/knowledge/overview", response_model=KnowledgeOverviewResponse)
async def knowledge_overview():
    try:
        overview = rag_engine.get_knowledge_overview()
        return overview
    except Exception as e:
        logger.error(f"Knowledge overview error: {e}")
        return KnowledgeOverviewResponse()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        mode="user",
        port=settings.USER_PORT
    )


@router.get("/download/pdf/{filename}")
async def download_pdf(filename: str):
    try:
        if not filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="只允许下载PDF文件")

        file_path = os.path.join(settings.KNOWLEDGE_BASE_DIR, filename)

        if not os.path.abspath(file_path).startswith(os.path.abspath(settings.KNOWLEDGE_BASE_DIR)):
            raise HTTPException(status_code=400, detail="文件路径不安全")

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/pdf"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/docs", response_model=ApiDocsResponse)
async def api_docs():
    return ApiDocsResponse(
        version=settings.APP_VERSION,
        mode="user",
        endpoints={
            "/api/v1/auth/register": {"method": "POST", "description": "用户注册"},
            "/api/v1/auth/login": {"method": "POST", "description": "用户登录"},
            "/api/v1/auth/me": {"method": "GET", "description": "获取当前用户信息"},
            "/api/v1/query": {
                "method": "POST",
                "description": "用户查询接口",
                "request": {"question": "string (必填)"},
                "response": {
                    "answer": "string",
                    "sources": "array",
                    "confidence": "int",
                    "related_questions": "array",
                    "status": "string"
                }
            },
            "/api/v1/query-history": {"method": "GET", "description": "我的查询历史"},
            "/api/v1/feedback": {"method": "POST/GET/DELETE", "description": "用户反馈(👍/👎)"},
            "/api/v1/hot_topics": {"method": "GET", "description": "热门问题"},
            "/api/v1/knowledge/overview": {"method": "GET", "description": "知识库概览"},
            "/api/v1/health": {"method": "GET", "description": "健康检查"}
        }
    )


@router.post("/favorites")
async def toggle_favorite(
    body: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query_log_id = body.get("query_log_id")
    if not query_log_id:
        raise HTTPException(status_code=400, detail="缺少query_log_id")

    query_log = await QueryLogRepository.get_by_id(db, query_log_id)
    if not query_log:
        raise HTTPException(status_code=404, detail="查询记录不存在")

    is_fav = await FavoriteRepository.is_favorited(db, current_user["user_id"], query_log_id)
    if is_fav:
        await FavoriteRepository.remove(db, current_user["user_id"], query_log_id)
        return {"status": "success", "favorited": False, "message": "已取消收藏"}
    else:
        fav = await FavoriteRepository.add(db, current_user["user_id"], query_log_id)
        if not fav:
            raise HTTPException(status_code=500, detail="收藏失败")
        return {"status": "success", "favorited": True, "message": "已收藏"}


@router.get("/favorites")
async def get_favorites(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await FavoriteRepository.get_user_favorites(db, current_user["user_id"], page, page_size)
    items = []
    for fav in result["items"]:
        ql = await QueryLogRepository.get_by_id(db, fav.query_log_id)
        if ql:
            items.append({
                "id": fav.id,
                "query_log_id": fav.query_log_id,
                "question": ql.question,
                "answer": ql.answer,
                "confidence": ql.confidence,
                "favorite_time": fav.create_time.isoformat() if fav.create_time else None
            })
    return {"status": "success", "data": {"total": result["total"], "items": items}}


@router.get("/favorites/check")
async def check_favorite(
    query_log_id: int = Query(..., ge=1),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    is_fav = await FavoriteRepository.is_favorited(db, current_user["user_id"], query_log_id)
    return {"status": "success", "favorited": is_fav}


@router.post("/auth/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
        raise HTTPException(status_code=400, detail="只支持图片格式")

    avatar_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(avatar_dir, exist_ok=True)

    ext = os.path.splitext(file.filename)[1]
    avatar_filename = f"avatar_{current_user['user_id']}_{int(datetime.now().timestamp())}{ext}"
    avatar_path = os.path.join(avatar_dir, avatar_filename)

    content = await file.read()
    with open(avatar_path, "wb") as f:
        f.write(content)

    avatar_url = f"/uploads/avatars/{avatar_filename}"

    await UserRepository.update_avatar(db, current_user["user_id"], avatar_url)

    return {"status": "success", "avatar": avatar_url}


user_router = APIRouter()


@user_router.get("/health")
async def user_health():
    return {"status": "ok", "version": settings.APP_VERSION}


@user_router.get("/")
async def serve_index():
    index_path = os.path.join(settings.FRONTEND_DIST_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(content={"error": "前端资源未编译"}, status_code=503)


@user_router.get("/{full_path:path}")
async def serve_spa(full_path: str):
    file_path = os.path.join(settings.FRONTEND_DIST_DIR, full_path)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
    index_path = os.path.join(settings.FRONTEND_DIST_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(content={"error": "前端资源未编译"}, status_code=503)