import httpx
from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings

router = APIRouter(prefix="/api/v1/health", tags=["health"])


@router.get("")
async def health(settings: Settings = Depends(get_settings)) -> dict:
    ollama_available = False
    ollama_url = settings.ollama_local_base_url.rstrip("/") + "/api/tags"
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(ollama_url)
            ollama_available = response.status_code == 200
    except httpx.HTTPError:
        ollama_available = False
    return {
        "status": "ok",
        "ollama_available": ollama_available,
        "ollama_local_model": settings.ollama_local_model,
        "ollama_cloud_configured": bool(settings.ollama_api_key),
    }
