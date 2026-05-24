from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models import empresa as EmpresaModel
from typing import Optional

router = APIRouter()


@router.get("/empresas")
async def get_empresas(lat: Optional[float] = None, lng: Optional[float] = None, categoria: Optional[str] = None):
    return JSONResponse(content=EmpresaModel.get_all(lat, lng, categoria))


@router.get("/categorias")
async def get_categorias():
    return JSONResponse(content=EmpresaModel.get_categories())
