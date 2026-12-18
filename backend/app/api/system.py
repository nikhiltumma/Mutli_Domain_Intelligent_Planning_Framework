
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from ..health import get_readiness


router = APIRouter()


@router.get("/")
def root():
    return {"message": "AI Digital Twin API is running"}


@router.get("/health")
def health_check():
    return {"status": "healthy"}


@router.get("/ready")
def readiness_check():
    result = get_readiness()

    status_code = (
        200 if result["status"] == "ready" else 503
    )

    return JSONResponse(
        content=result,
        status_code=status_code
    )
