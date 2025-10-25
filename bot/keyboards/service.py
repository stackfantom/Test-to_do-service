from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ----------------------------
# Кнопки статуса задачи
# ----------------------------
def status_kb() -> InlineKeyboardMarkup:
    """Русифицированные кнопки статуса задачи."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📝 В работе", callback_data="status:todo"),
                InlineKeyboardButton(text="⚡ В процессе", callback_data="status:in_progress"),
                InlineKeyboardButton(text="✅ Завершено", callback_data="status:done")
            ]
        ]
    )

# ----------------------------
# Кнопки подтверждения
# ----------------------------
def confirm_kb(cancel_to_title: bool = False) -> InlineKeyboardMarkup:
    """Кнопки подтверждения с возможностью отмены."""
    buttons = [
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm:yes"),
        InlineKeyboardButton(text="✏️ Изменить", callback_data="confirm:no"),
        InlineKeyboardButton(text="❌ Отменить", callback_data="confirm:cancel"),
    ]
    return InlineKeyboardMarkup(inline_keyboard=[buttons])

# ----------------------------
# Кнопка отмены
# ----------------------------
def cancel_keyboard() -> InlineKeyboardMarkup:
    """Кнопка 'Отмена'."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Отмена ❌", callback_data="cancel_task")]
        ]
    )

# ----------------------------
# Кнопки для редактирования/создания полей задачи
# ----------------------------
def create_edit_field_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Заголовок", callback_data="create_edit:title")],
            [InlineKeyboardButton(text="💬 Описание", callback_data="create_edit:description")],
            [InlineKeyboardButton(text="📊 Статус", callback_data="create_edit:status")],
            [InlineKeyboardButton(text="🏷 Категория", callback_data="create_edit:category")],
            [InlineKeyboardButton(text="📅 Дедлайн", callback_data="create_edit:deadline")],
            [
                InlineKeyboardButton(text="✅ Подтвердить", callback_data="create_edit:confirm"),
                InlineKeyboardButton(text="🚫 Отменить", callback_data="create_edit:cancel")
            ]
        ]
    )

# ----------------------------
# Кнопка "Пропустить" для ReplyKeyboard
# ----------------------------
def skip_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Пропустить")]],
        resize_keyboard=True,
        one_time_keyboard=True
    )


# ----------------------------
# Inline клавиатура редактирования
# ----------------------------
def edit_task_kb(task_id: int) -> InlineKeyboardMarkup:
    """Главное меню редактирования задачи"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Заголовок", callback_data=f"edit_field:{task_id}:title")],
            [InlineKeyboardButton(text="✏️ Описание", callback_data=f"edit_field:{task_id}:description")],
            [InlineKeyboardButton(text="✏️ Статус", callback_data=f"edit_field:{task_id}:status")],
            [InlineKeyboardButton(text="✏️ Категория", callback_data=f"edit_field:{task_id}:category")],
            [InlineKeyboardButton(text="✏️ Дедлайн", callback_data=f"edit_field:{task_id}:deadline")],
            [InlineKeyboardButton(text="⬅️ Назад к задаче", callback_data=f"view_task:{task_id}")]
        ]
    )
