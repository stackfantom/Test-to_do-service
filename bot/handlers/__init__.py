from aiogram import Router
from .start import router as start_router
from .create_task import router as create_task_router
from .show_tasks import router as show_task_router
from .delete_task import router as delete_task_router
from .menu_callbacks import router as menu_callback_router
from .edit_task import router as edit_task_router
from .sort_tasks import router as sort_task_router
from .quick_task import router as quick_task_router
from .quick_command import router as quick_command_router

# ----------------------------
# Главный роутер
# ----------------------------
router = Router()

# Подключаем роутеры по логическому порядку
router.include_router(start_router)          # старт бота
router.include_router(menu_callback_router) # меню
router.include_router(create_task_router)   # создание задачи
router.include_router(edit_task_router)     # редактирование
router.include_router(sort_task_router)     # сортировка
router.include_router(show_task_router)     # показ списка задач
router.include_router(delete_task_router)   # удаление задач
router.include_router(quick_command_router) # быстрые команды
router.include_router(quick_task_router)    # быстрые задачи
