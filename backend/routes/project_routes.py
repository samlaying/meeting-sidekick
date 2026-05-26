from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from core.container import get_container

router = APIRouter(prefix="/api/project", tags=["project"])


class ProjectContextRequest(BaseModel):
    context: str


class ProjectContextResponse(BaseModel):
    context: str
    status: str = "ok"


# 内存中存储项目上下文（重启后丢失，如需持久化可存数据库）
_project_context: str = ""


@router.get("/context", response_model=ProjectContextResponse)
async def get_project_context():
    """获取当前项目上下文"""
    return ProjectContextResponse(context=_project_context)


@router.put("/context", response_model=ProjectContextResponse)
async def set_project_context(request: ProjectContextRequest):
    """设置项目上下文（注入到 AI 系统提示词中）"""
    global _project_context
    _project_context = request.context

    # 同步到分析器
    container = get_container()
    analyzer = container.get("analyzer")
    if analyzer:
        analyzer.set_project_context(request.context)

    return ProjectContextResponse(context=_project_context, status="updated")


@router.delete("/context")
async def clear_project_context():
    """清除项目上下文"""
    global _project_context
    _project_context = ""

    container = get_container()
    analyzer = container.get("analyzer")
    if analyzer:
        analyzer.set_project_context("")

    return {"status": "cleared"}
