from aiogram import Router

from .user_group import user_group_router

group_router = Router()

group_router.include_routers(
    user_group_router
)
