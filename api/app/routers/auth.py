from fastapi import APIRouter, Response

from ..dependencies import ADMIN_CACHE_CONTROL, AuthDep, AuthorizedKey, SettingsDep
from ..schemas import Login
from ..services.auth import TTL

router = APIRouter(prefix="/admin")


@router.post("/login")
def login(body: Login, response: Response, svc: AuthDep, settings: SettingsDep):
    token = svc.login(body.password)
    response.set_cookie(
        "admin_session",
        token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
        max_age=TTL,
    )
    response.headers["Cache-Control"] = ADMIN_CACHE_CONTROL
    return {"ok": True}


@router.post("/logout")
def logout(response: Response, key: AuthorizedKey, svc: AuthDep, settings: SettingsDep):
    svc.logout(key)
    response.delete_cookie(
        "admin_session", httponly=True, secure=settings.cookie_secure, samesite="strict"
    )
    return {"ok": True}
