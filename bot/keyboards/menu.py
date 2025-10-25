from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ----------------------------
# Главное меню
# ----------------------------
def main_menu() -> InlineKeyboardMarkup:
    """Главное меню бота."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Создать задачу", callback_data="menu:create")],
            [InlineKeyboardButton(text="📋 Список задач", callback_data="menu:list")],
            [InlineKeyboardButton(text="🔎 Сортировка задач", callback_data="menu:sort")],
        ]
    )

# ----------------------------
# Меню задач
# ----------------------------
def tasks_menu(tasks: list[dict]) -> InlineKeyboardMarkup:
    """
    Создаёт меню с задачами для выбора или удаления.
    Каждая кнопка — задача, callback_data содержит её ID.
    """
    buttons = [
        [InlineKeyboardButton(text=f"{t['title']} [{t['id']}]", callback_data=f"task:{t['id']}")]
        for t in tasks
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ----------------------------
# Меню сортировки
# ----------------------------
def sort_menu() -> InlineKeyboardMarkup:
    """Меню сортировки задач с кнопкой возврата в главное меню."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="По статусу", callback_data="sort:status")],
            [InlineKeyboardButton(text="По дедлайну", callback_data="sort:deadline")],
            [InlineKeyboardButton(text="По категории", callback_data="sort:category")],
            [InlineKeyboardButton(text="🔍 Применить фильтры", callback_data="sort:apply")],
            [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="menu:main")]
        ]
    )
