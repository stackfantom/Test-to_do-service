# Todo Service - Система управления задачами

Многофункциональное приложение для управления задачами с веб-интерфейсом, Telegram ботом и REST API. Проект построен на микросервисной архитектуре с использованием Docker.

## 🏗️ Архитектура

Проект состоит из трёх основных компонентов:

- **Frontend** - React приложение с TypeScript и Tailwind CSS
- **Backend** - FastAPI REST API с PostgreSQL
- **Bot** - Telegram бот на aiogram

## 🚀 Быстрый старт

### Требования

- Docker и Docker Compose
- Git

### Установка и запуск

1. Клонируйте репозиторий:
```bash
git clone https://github.com/stackfantom/Test-to_do-service.git
cd todo-service
```

2. Создайте файл конфигурации:
```bash
cp .env.example .env
```

3. Отредактируйте `.env` файл, указав ваши настройки:
   - `TELEGRAM_BOT_TOKEN` - токен вашего Telegram бота
   - `BOT_USERNAME` - имя вашего бота в Telegram
   - `SECRET_KEY` и `FERNET_KEY` - ключи для шифрования

4. Запустите все сервисы:
```bash
docker-compose up --build
```

Приложение будет доступно по адресам:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API документация: http://localhost:8000/docs

## 📁 Структура проекта

```
todo-service/
├── frontend/              # React приложение
│   ├── src/
│   │   ├── components/    # UI компоненты
│   │   ├── pages/         # Страницы приложения
│   │   ├── hooks/         # Custom React hooks
│   │   ├── api/           # API клиенты
│   │   └── utils/         # Утилиты
│   ├── package.json
│   └── Dockerfile
├── backend/               # FastAPI приложение
│   ├── app/
│   │   ├── models.py      # SQLAlchemy модели
│   │   ├── schemas.py     # Pydantic схемы
│   │   ├── crud.py        # CRUD операции
│   │   ├── auth.py        # Аутентификация
│   │   ├── tasks.py       # Управление задачами
│   │   └── ...
│   ├── requirements.txt
│   └── Dockerfile
├── bot/                   # Telegram бот
│   ├── handlers/          # Обработчики команд
│   ├── keyboards/         # Клавиатуры бота
│   ├── main.py           # Основной файл бота
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml     # Docker конфигурация
└── .env.example          # Пример конфигурации
```

## 🔧 Основные функции

### Веб-интерфейс
- **Аутентификация** - регистрация и вход пользователей
- **Управление задачами** - создание, редактирование, удаление задач
- **Статусы задач** - todo, in_progress, done
- **Категории** - организация задач по категориям
- **Дедлайны** - установка сроков выполнения
- **Настройки** - персонализация интерфейса

### Telegram бот
- **Быстрое создание задач** - через команды бота
- **Просмотр задач** - список текущих задач
- **Изменение статусов** - отметка о выполнении
- **Интеграция с аккаунтом** - привязка к веб-аккаунту
- **Сортировка и фильтрация** - удобный поиск задач

### REST API
- **Аутентификация** - JWT токены, временные и постоянные токены
- **CRUD операции** - полный набор операций с задачами
- **Pull endpoint** - для интеграции с Telegram ботом
- **Настройки пользователя** - управление предпочтениями

## 🛠️ Технологический стек

### Frontend
- **React 19** - UI фреймворк
- **TypeScript** - типизация
- **Tailwind CSS** - стилизация
- **React Router** - маршрутизация
- **TanStack Query** - управление состоянием и кэширование
- **Axios** - HTTP клиент

### Backend
- **FastAPI** - веб-фреймворк
- **PostgreSQL** - база данных
- **SQLAlchemy** - ORM
- **Pydantic** - валидация данных
- **Passlib** - хеширование паролей
- **Cryptography** - шифрование токенов

### Bot
- **aiogram** - Telegram бот фреймворк
- **AsyncPG** - асинхронный драйвер PostgreSQL
- **HTTPX** - асинхронные HTTP запросы
- **Loguru** - логирование

## 🔐 Безопасность

- Хеширование паролей с использованием bcrypt
- Шифрование токенов с помощью Fernet
- CORS настройки для защиты от CSRF
- Middleware для проверки безопасности
- Временные и постоянные токены аутентификации


## 🤝 Разработка

### Локальная разработка

Для разработки каждого компонента отдельно:

1. **Frontend:**
```bash
cd frontend
npm install
npm run dev
```

2. **Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

3. **Bot:**
```bash
cd bot
pip install -r requirements.txt
python main.py
```

### Переменные окружения

Основные переменные окружения:

- `DATABASE_URL` - строка подключения к PostgreSQL
- `SECRET_KEY` - секретный ключ для JWT
- `TELEGRAM_BOT_TOKEN` - токен Telegram бота
- `BACKEND_URL` - URL backend API
- `FRONT_URL` - URL frontend приложения

## 🐳 Docker

Проект полностью контейнеризирован. Все сервисы описаны в `docker-compose.yml`:

- **db** - PostgreSQL 15
- **backend** - FastAPI приложение
- **bot** - Telegram бот
- **frontend** - React приложение (Nginx)

## 📝 Лицензия

Проект распространяется под лицензией MIT.
