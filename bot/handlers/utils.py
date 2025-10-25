import re
from datetime import datetime, timedelta
from aiogram import types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from bot_tokens import get_token, init_pool, pool
from keyboards.menu import main_menu
from api import list_tasks
import aiogram.exceptions
from config import FRONTEND_URL

# ----------------------------
# Получение токена пользователя
# ----------------------------
async def require_token(obj: types.Message | types.CallbackQuery) -> str | None:
    """Возвращает токен пользователя. Если токена нет — уведомляет пользователя."""
    if pool is None:
        await init_pool()

    user_id = obj.from_user.id
    token = await get_token(user_id)
    if not token:
        msg = obj.message if isinstance(obj, types.CallbackQuery) else obj
        await msg.answer("Сначала авторизуйтесь через /start")
        return None
    return token

# ----------------------------
# Категории задач
# ----------------------------
async def get_all_categories(tasks: list[dict]) -> list[str]:
    """Возвращает уникальные категории из списка задач."""
    return list({t.get("category") for t in tasks if t.get("category")})

# ----------------------------
# Форматирование задач
# ----------------------------
def format_task_list(tasks: list[dict]) -> str:
    return "\n".join(
        [f"• [{t['id']}] {t['title']} ({t.get('status', 'todo')})" for t in tasks]
    )

def format_task_preview(data: dict) -> str:
    return (
        f"🆕 Подтвердите создание задачи:\n\n"
        f"📌 Заголовок: {data.get('title')}\n"
        f"📝 Описание: {data.get('description')}\n"
        f"⚙️ Статус: {data.get('status') or '—'}\n"
        f"🏷 Категория: {data.get('category') or '—'}\n"
        f"⏰ Дедлайн: {data.get('deadline') or '—'}"
    )

# ----------------------------
# Главное меню
# ----------------------------
async def show_main_menu(obj: types.Message | types.CallbackQuery):
    """Показываем главное меню бота безопасно для Message и CallbackQuery."""
    if isinstance(obj, types.Message):
        await obj.answer("Главное меню:", reply_markup=main_menu())
    elif isinstance(obj, types.CallbackQuery):
        await obj.message.edit_text("Главное меню:", reply_markup=main_menu())
        await obj.answer()

# ----------------------------
# Inline-кнопки задач
# ----------------------------
async def show_tasks_inline(callback: types.CallbackQuery, tasks: list[dict] | None = None):
    """Показываем список задач с inline-кнопками. Если tasks не переданы — подгружаем сами."""
    if tasks is None:
        token = await require_token(callback)
        if not token:
            return
        user_id = callback.from_user.id
        tasks = await list_tasks(user_id, token)

    if not tasks:
        new_text = "У вас пока нет задач."
        if callback.message.text != new_text or callback.message.reply_markup is not None:
            await callback.message.edit_text(new_text, reply_markup=None)
        await callback.answer()
        return

    kb_buttons = [
        [InlineKeyboardButton(
            text=f"{t['title']}" + (f" 📅 {t['deadline']}" if t.get('deadline') else ""),
            callback_data=f"task:{t['id']}"
        )] for t in tasks
    ]
    kb_buttons.append([InlineKeyboardButton(text="⬅️ Главное меню", callback_data="menu:main")])
    kb = InlineKeyboardMarkup(inline_keyboard=kb_buttons)

    new_text = "📋 Выберите задачу:"
    if callback.message.text != new_text or callback.message.reply_markup != kb:
        await callback.message.edit_text(new_text, reply_markup=kb)
    await callback.answer()

# ----------------------------
# Безопасное редактирование сообщения
# ----------------------------
async def safe_edit(callback: types.CallbackQuery, text: str, kb: InlineKeyboardMarkup | None = None):
    """Редактирует сообщение только если есть изменения."""
    try:
        if callback.message.text != text or callback.message.reply_markup != kb:
            await callback.message.edit_text(text, reply_markup=kb)
    except aiogram.exceptions.TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
    await callback.answer()

# ----------------------------
# Эмодзи для статусов
# ----------------------------
def emoji_status(status: str) -> str:
    return {"todo": "📝", "in_progress": "⏳", "done": "✅"}.get(status, "")

# ----------------------------
# Inline-клавиатуры сортировки
# ----------------------------
def status_sort_kb(selected: list[str]) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(
            text=f"{emoji_status(s)} {s} {'✅' if s in selected else ''}".strip(),
            callback_data=f"set:status:{s}"
        )] for s in ["todo", "in_progress", "done"]
    ]
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:sort")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def deadline_sort_kb(selected: str) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(
            text=f"Ближайшие задачи {'✅' if selected=='nearest' else ''}",
            callback_data="set:deadline:nearest"
        )],
        [InlineKeyboardButton(
            text=f"Выбрать дату {'✅' if selected=='custom' else ''}",
            callback_data="set:deadline:custom"
        )],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:sort")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def category_sort_kb(categories: list[str], selected: list[str]) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=f"{c} {'✅' if c in selected else ''}".strip(),
                              callback_data=f"set:category:{c}")]
        for c in categories
    ]
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:sort")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

async def deadline_sort_kb_multiple(tasks: list[dict], selected: list[str], back_callback: str) -> InlineKeyboardMarkup:
    """Создаёт InlineKeyboard для выбора дедлайнов с множественным выбором."""
    deadlines = sorted({
        f"{t['deadline'][8:10]}-{t['deadline'][5:7]}-{t['deadline'][:4]}"
        for t in tasks if t.get("deadline")
    })
    kb_buttons = [[InlineKeyboardButton(
        text=f"Ближайшие задачи {'✅' if 'nearest' in selected else ''}",
        callback_data="set:deadline:nearest"
    )]]
    kb_buttons += [[InlineKeyboardButton(text=f"{d} {'✅' if d in selected else ''}", callback_data=f"set:deadline:{d}")]
                   for d in deadlines]
    kb_buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=back_callback)])
    return InlineKeyboardMarkup(inline_keyboard=kb_buttons)

# ----------------------------
# Фильтрация задач по диапазону дат
# ----------------------------
async def filter_tasks_by_date(tasks: list[dict], date_from: datetime, date_to: datetime) -> list[dict]:
    filtered = []
    for t in tasks:
        dl = t.get("deadline")
        if not dl:
            continue
        try:
            dt = datetime.fromisoformat(dl)
            if date_from <= dt <= date_to:
                filtered.append(t)
        except ValueError:
            continue
    return filtered

# ----------------------------
# Парсер быстрого текста задачи
# ----------------------------
def parse_quick_task(text: str) -> tuple[str | None, str | None]:
    """Парсит текст: Создать задачу \"Название\" на сегодня/завтра/DD-MM[/YYYY]."""
    match = re.match(r'Создать задачу\s*"(.+?)"(?:\s*на\s*(.+))?', text, re.IGNORECASE)
    if not match:
        return None, None

    title = match.group(1).strip()
    deadline_text = match.group(2).strip().lower() if match.group(2) else None
    today = datetime.today()
    if not deadline_text:
        return title, None

    if deadline_text == "сегодня":
        deadline = today
    elif deadline_text == "завтра":
        deadline = today + timedelta(days=1)
    else:
        date_patterns = [r'^(\d{1,2})[.-](\d{1,2})[.-](\d{4})$', r'^(\d{1,2})[.-](\d{1,2})$']
        deadline = None
        for pat in date_patterns:
            m = re.match(pat, deadline_text)
            if m:
                day, month = int(m.group(1)), int(m.group(2))
                year = int(m.group(3)) if len(m.groups()) == 3 else today.year
                try:
                    candidate = datetime(year, month, day)
                    if candidate.date() < today.date():
                        return title, None
                    deadline = candidate
                    break
                except ValueError:
                    continue
        if not deadline:
            return title, None
    return title, deadline.strftime("%Y-%m-%d")

# ----------------------------
# Парсер дедлайна
# ----------------------------
def parse_deadline(text: str) -> datetime | str | None:
    text = text.strip().lower()
    today = datetime.today()

    if text in ["-", "нет", "без дедлайна"]:
        return None
    if text == "сегодня":
        return datetime(today.year, today.month, today.day, 23, 59, 59)
    if text == "завтра":
        tmr = today + timedelta(days=1)
        return datetime(tmr.year, tmr.month, tmr.day, 23, 59, 59)

    m = re.match(r"(\d{1,2})[.-](\d{1,2})(?:[.-](\d{4}))?", text)
    if not m:
        return "invalid"
    day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3)) if m.group(3) else today.year
    try:
        deadline = datetime(year, month, day, 23, 59, 59)
        if deadline.date() < today.date():
            return "past"
        return deadline
    except ValueError:
        return "invalid"

# ----------------------------
# Чистка сообщений
# ----------------------------
async def clean_messages(messages: list[Message]):
    """Удаляет список сообщений."""
    for msg in messages:
        try:
            await msg.delete()
        except Exception:
            pass
