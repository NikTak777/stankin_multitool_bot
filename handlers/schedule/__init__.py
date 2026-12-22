from aiogram import Router

from .personal import profile_router

schedule_router = Router()

schedule_router.router_includes(
    profile_router,
)