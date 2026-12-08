
from fastapi import FastAPI

from app.config import settings
from app.routes.health import router as health_router
from app.routes.auth.register import router as register_router
from app.routes.leads.routes import router as leads_router
from app.routes.conversations import router as conversations_router
from app.routes.automations import router as automations_router
from app.routes.follow_ups import router as follow_ups_router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.include_router(health_router)
app.include_router(register_router, prefix="/auth")
app.include_router(leads_router)
app.include_router(conversations_router)
app.include_router(automations_router)
app.include_router(follow_ups_router)


@app.get("/")
def root():
    return {"message": "AI Customer Recovery API"}
