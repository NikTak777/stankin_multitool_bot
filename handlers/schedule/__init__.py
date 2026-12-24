from aiogram import Router

from .custom_date import custom_date_router
from .friend import friend_router
from .group import group_router
from .navigation import navigation_router
from .personal import personal_router
from .professor import professor_router

schedule_router = Router()

schedule_router.include_routers(
    custom_date_router,
    friend_router,
    group_router,
    navigation_router,
    personal_router,
    professor_router
)