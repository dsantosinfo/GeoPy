from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.controllers import view_controller, empresa_controller, admin_controller
from app.models.empresa import init_db
from app.config.settings import STATIC_DIR

app = FastAPI(title="GeoPy - Diretório de Empresas")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(view_controller.router)
app.include_router(empresa_controller.router)
app.include_router(admin_controller.router)

init_db()
