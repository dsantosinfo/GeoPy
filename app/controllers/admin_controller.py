from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.config.settings import ADMIN_USERNAME, ADMIN_PASSWORD, TEMPLATES_DIR
from app.models import empresa as EmpresaModel
from typing import Optional
import secrets

router = APIRouter()
security = HTTPBasic()
templates = Jinja2Templates(directory=TEMPLATES_DIR)


def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
    valid_user = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    valid_pass = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)
    if not (valid_user and valid_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@router.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request, username: str = Depends(verify_admin)):
    return templates.TemplateResponse("admin.html", {"request": request})


@router.post("/admin/empresas")
async def create_empresa(
    nome: str = Form(),
    endereco: str = Form(),
    latitude: float = Form(),
    longitude: float = Form(),
    telefone: str = Form(),
    categoria: str = Form(),
    username: str = Depends(verify_admin)
):
    empresa_id = EmpresaModel.create(nome, endereco, latitude, longitude, telefone, categoria)
    return JSONResponse(content={"id": empresa_id, "message": "Empresa criada"})


@router.put("/admin/empresas/{empresa_id}")
async def update_empresa(
    empresa_id: int,
    nome: str = Form(),
    endereco: str = Form(),
    latitude: float = Form(),
    longitude: float = Form(),
    telefone: str = Form(),
    categoria: str = Form(),
    username: str = Depends(verify_admin)
):
    EmpresaModel.update(empresa_id, nome, endereco, latitude, longitude, telefone, categoria)
    return JSONResponse(content={"message": "Empresa atualizada"})


@router.delete("/admin/empresas/{empresa_id}")
async def delete_empresa(empresa_id: int, username: str = Depends(verify_admin)):
    EmpresaModel.delete(empresa_id)
    return JSONResponse(content={"message": "Empresa deletada"})
