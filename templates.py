from pathlib import Path

WORKSPACE_DIRS: dict[str, str] = {
    "apps": "apps",
    "bots": "bots",
    "scripts": "scripts",
    "www": "www",
    "algo": "алгоритмы",
    "practice": "practical assignment",
}

IGNORED_DIRS: set[str] = {
    ".git",
    "node_modules",
    ".dart_tool",
    "build",
    "dist",
    ".vite",
    "__pycache__",
    ".venv",
    "venv",
    ".idea",
    ".vscode",
}

STACK_META: dict[str, dict[str, str]] = {
    "python": {
        "title": "Python",
        "default_type": "scripts",
        "setup": "py -m venv .venv && .\\.venv\\Scripts\\pip install -r requirements.txt",
        "run": "py -m src.main",
    },
    "bot": {
        "title": "Python Telegram Bot (aiogram 3)",
        "default_type": "bots",
        "setup": "py -m venv .venv && .\\.venv\\Scripts\\pip install -r requirements.txt",
        "run": "py -m src.main",
    },
    "flask": {
        "title": "Flask (Python)",
        "default_type": "apps",
        "setup": "py -m venv .venv && .\\.venv\\Scripts\\pip install -r requirements.txt",
        "run": "py -m src.app",
    },
    "django": {
        "title": "Django (Python)",
        "default_type": "apps",
        "setup": "py -m venv .venv && .\\.venv\\Scripts\\pip install -r requirements.txt",
        "run": "py manage.py runserver",
    },
    "react": {
        "title": "React + Vite + TypeScript",
        "default_type": "www",
        "setup": "npm install",
        "run": "npm run dev",
    },
    "flutter": {
        "title": "Flutter / Dart",
        "default_type": "apps",
        "setup": "flutter pub get",
        "run": "flutter run",
    },
    "cpp": {
        "title": "C++17 (CMake / MinGW-w64 g++)",
        "default_type": "algo",
        "setup": 'cmake -S . -B build -G "MinGW Makefiles"',
        "run": "cmake --build build && .\\build\\app.exe",
    },
}

TEMPLATES: dict[str, dict[str, str]] = {
    "python": {
        ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.env\nservice_account.json\ndist/\nbuild/\n",
        "requirements.txt": "python-dotenv>=1.0.0\nrequests>=2.31.0\n",
        ".env.example": "APP_ENV=dev\nAPI_KEY=\n",
        "src/__init__.py": "",
        "src/config.py": (
            "from dataclasses import dataclass\n"
            "import os\n"
            "from dotenv import load_dotenv\n\n"
            "load_dotenv()\n\n\n"
            "@dataclass(frozen=True)\n"
            "class Settings:\n"
            '    app_env: str = os.getenv("APP_ENV", "dev")\n'
            '    api_key: str = os.getenv("API_KEY", "")\n\n\n'
            "settings = Settings()\n"
        ),
        "src/services/__init__.py": "",
        "src/utils/__init__.py": "",
        "src/main.py": (
            "from src.config import settings\n\n\n"
            "# Главная точка входа скрипта\n"
            "def main() -> None:\n"
            '    print(f"Project started (env={settings.app_env})")\n\n\n'
            'if __name__ == "__main__":\n'
            "    main()\n"
        ),
        "tests/__init__.py": "",
    },
    "bot": {
        ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.env\n",
        "requirements.txt": "aiogram>=3.13.0\npython-dotenv>=1.0.0\n",
        ".env.example": "BOT_TOKEN=\nADMIN_CHAT_ID=\n",
        "src/__init__.py": "",
        "src/config.py": (
            "from dataclasses import dataclass\n"
            "import os\n"
            "from dotenv import load_dotenv\n\n"
            "load_dotenv()\n\n\n"
            "@dataclass(frozen=True)\n"
            "class BotConfig:\n"
            "    token: str\n"
            "    admin_chat_id: int | None\n\n\n"
            "# Загрузка и валидация конфигурации из переменных окружения\n"
            "def load_config() -> BotConfig:\n"
            '    token = os.environ["BOT_TOKEN"]\n'
            '    raw_admin = os.getenv("ADMIN_CHAT_ID", "").strip()\n'
            "    admin_id = int(raw_admin) if raw_admin else None\n"
            "    return BotConfig(token=token, admin_chat_id=admin_id)\n"
        ),
        "src/handlers/__init__.py": "",
        "src/handlers/start.py": (
            "from aiogram import Router\n"
            "from aiogram.filters import CommandStart\n"
            "from aiogram.types import Message\n"
            "from src.keyboards.inline import main_menu_kb\n\n"
            "router = Router(name=__name__)\n\n\n"
            "@router.message(CommandStart())\n"
            "async def cmd_start(message: Message) -> None:\n"
            '    await message.answer("Бот запущен и готов к работе.", reply_markup=main_menu_kb())\n'
        ),
        "src/keyboards/__init__.py": "",
        "src/keyboards/inline.py": (
            "from aiogram.types import InlineKeyboardMarkup\n"
            "from aiogram.utils.keyboard import InlineKeyboardBuilder\n\n\n"
            "# Базовая инлайн-клавиатура главного меню\n"
            "def main_menu_kb() -> InlineKeyboardMarkup:\n"
            "    builder = InlineKeyboardBuilder()\n"
            '    builder.button(text="Статус", callback_data="status")\n'
            "    builder.adjust(1)\n"
            "    return builder.as_markup()\n"
        ),
        "src/middlewares/__init__.py": "",
        "src/services/__init__.py": "",
        "src/main.py": (
            "import asyncio\n"
            "import logging\n"
            "from aiogram import Bot, Dispatcher\n"
            "from src.config import load_config\n"
            "from src.handlers.start import router as start_router\n\n\n"
            "# Инициализация диспетчера и запуск поллинга с уведомлением админа при сбое\n"
            "async def main() -> None:\n"
            "    config = load_config()\n"
            "    bot = Bot(token=config.token)\n"
            "    dp = Dispatcher()\n"
            "    dp.include_router(start_router)\n\n"
            "    try:\n"
            "        await dp.start_polling(bot)\n"
            "    except Exception as err:\n"
            "        if config.admin_chat_id:\n"
            "            await bot.send_message(\n"
            "                config.admin_chat_id,\n"
            '                f"[CRITICAL] Bot stopped: {err}",\n'
            "                disable_notification=True,\n"
            "            )\n"
            "        raise\n\n\n"
            'if __name__ == "__main__":\n'
            "    logging.basicConfig(level=logging.ERROR)\n"
            "    asyncio.run(main())\n"
        ),
    },
    "flask": {
        ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.env\ninstance/\n*.sqlite3\n",
        "requirements.txt": "flask>=3.0.0\npython-dotenv>=1.0.0\n",
        ".env.example": "FLASK_ENV=development\nFLASK_DEBUG=1\nSECRET_KEY=change-me\nPORT=5000\n",
        "src/__init__.py": "",
        "src/config.py": (
            "from dataclasses import dataclass\n"
            "import os\n"
            "from dotenv import load_dotenv\n\n"
            "load_dotenv()\n\n\n"
            "@dataclass(frozen=True)\n"
            "class FlaskConfig:\n"
            '    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key")\n'
            '    debug: bool = os.getenv("FLASK_DEBUG", "0") == "1"\n'
            '    port: int = int(os.getenv("PORT", "5000"))\n\n\n'
            "config = FlaskConfig()\n"
        ),
        "src/routes/__init__.py": "",
        "src/routes/health.py": (
            "from flask import Blueprint, jsonify\n\n"
            'health_bp = Blueprint("health", __name__)\n\n\n'
            "# Проверка доступности сервиса\n"
            '@health_bp.get("/health")\n'
            "def healthcheck():\n"
            '    return jsonify({"status": "ok"})\n'
        ),
        "src/services/__init__.py": "",
        "src/app.py": (
            "from flask import Flask\n"
            "from src.config import config\n"
            "from src.routes.health import health_bp\n\n\n"
            "# Фабрика приложения Flask\n"
            "def create_app() -> Flask:\n"
            "    app = Flask(__name__)\n"
            '    app.config["SECRET_KEY"] = config.secret_key\n'
            "    app.register_blueprint(health_bp)\n"
            "    return app\n\n\n"
            'if __name__ == "__main__":\n'
            "    flask_app = create_app()\n"
            '    flask_app.run(host="0.0.0.0", port=config.port, debug=config.debug)\n'
        ),
        "tests/__init__.py": "",
    },
    "django": {
        ".gitignore": (
            "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.env\n"
            "db.sqlite3\nmedia/\nstaticfiles/\n*.log\n"
        ),
        "requirements.txt": "django>=5.0\npython-dotenv>=1.0.0\n",
        ".env.example": "DEBUG=True\nSECRET_KEY=django-insecure-change-me\nALLOWED_HOSTS=127.0.0.1,localhost\n",
        "manage.py": (
            "import os\n"
            "import sys\n\n\n"
            "# Точка управления проектом Django\n"
            "def main() -> None:\n"
            '    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")\n'
            "    from django.core.management import execute_from_command_line\n"
            "    execute_from_command_line(sys.argv)\n\n\n"
            'if __name__ == "__main__":\n'
            "    main()\n"
        ),
        "core/__init__.py": "",
        "core/settings.py": (
            "import os\n"
            "from pathlib import Path\n"
            "from dotenv import load_dotenv\n\n"
            "load_dotenv()\n\n"
            "BASE_DIR = Path(__file__).resolve().parent.parent\n"
            'SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-dev-key")\n'
            'DEBUG = os.getenv("DEBUG", "True").lower() == "true"\n'
            'ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]\n\n'
            "INSTALLED_APPS = [\n"
            '    "django.contrib.admin",\n'
            '    "django.contrib.auth",\n'
            '    "django.contrib.contenttypes",\n'
            '    "django.contrib.sessions",\n'
            '    "django.contrib.messages",\n'
            '    "django.contrib.staticfiles",\n'
            '    "api",\n'
            "]\n\n"
            "MIDDLEWARE = [\n"
            '    "django.middleware.security.SecurityMiddleware",\n'
            '    "django.contrib.sessions.middleware.SessionMiddleware",\n'
            '    "django.middleware.common.CommonMiddleware",\n'
            '    "django.middleware.csrf.CsrfViewMiddleware",\n'
            '    "django.contrib.auth.middleware.AuthenticationMiddleware",\n'
            '    "django.contrib.messages.middleware.MessageMiddleware",\n'
            '    "django.middleware.clickjacking.XFrameOptionsMiddleware",\n'
            "]\n\n"
            'ROOT_URLCONF = "core.urls"\n\n'
            "TEMPLATES = [\n"
            "    {\n"
            '        "BACKEND": "django.template.backends.django.DjangoTemplates",\n'
            '        "DIRS": [],\n'
            '        "APP_DIRS": True,\n'
            '        "OPTIONS": {\n'
            '            "context_processors": [\n'
            '                "django.template.context_processors.debug",\n'
            '                "django.template.context_processors.request",\n'
            '                "django.contrib.auth.context_processors.auth",\n'
            '                "django.contrib.messages.context_processors.messages",\n'
            "            ],\n"
            "        },\n"
            "    },\n"
            "]\n\n"
            'WSGI_APPLICATION = "core.wsgi.application"\n\n'
            "DATABASES = {\n"
            '    "default": {\n'
            '        "ENGINE": "django.db.backends.sqlite3",\n'
            '        "NAME": BASE_DIR / "db.sqlite3",\n'
            "    }\n"
            "}\n\n"
            'LANGUAGE_CODE = "ru-ru"\n'
            'TIME_ZONE = "UTC"\n'
            "USE_I18N = True\n"
            "USE_TZ = True\n"
            'STATIC_URL = "static/"\n'
            'DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"\n'
        ),
        "core/urls.py": (
            "from django.contrib import admin\n"
            "from django.urls import include, path\n\n"
            "urlpatterns = [\n"
            '    path("admin/", admin.site.urls),\n'
            '    path("api/", include("api.urls")),\n'
            "]\n"
        ),
        "core/wsgi.py": (
            "import os\n"
            "from django.core.wsgi import get_wsgi_application\n\n"
            'os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")\n'
            "application = get_wsgi_application()\n"
        ),
        "api/__init__.py": "",
        "api/models.py": (
            "from django.db import models\n\n"
            "# Базовая модель примера\n"
            "class Item(models.Model):\n"
            "    title = models.CharField(max_length=120)\n"
            "    created_at = models.DateTimeField(auto_now_add=True)\n"
        ),
        "api/views.py": (
            "from django.http import JsonResponse\n\n"
            "# Эндпоинт проверки состояния API\n"
            "def ping(request):\n"
            '    return JsonResponse({"status": "ok"})\n'
        ),
        "api/urls.py": (
            "from django.urls import path\n"
            "from api.views import ping\n\n"
            'urlpatterns = [path("ping/", ping)]\n'
        ),
    },
    "react": {
        ".env.example": "VITE_API_URL=http://localhost:8000\n",
    },
    "flutter": {
        ".env.example": "API_URL=https://api.example.com\n",
    },
    "cpp": {
        ".gitignore": "build/\n*.o\n*.obj\n*.exe\n*.out\n",
        "CMakeLists.txt": (
            "cmake_minimum_required(VERSION 3.16)\n"
            "project(app LANGUAGES CXX)\n\n"
            "set(CMAKE_CXX_STANDARD 17)\n"
            "set(CMAKE_CXX_STANDARD_REQUIRED ON)\n\n"
            "add_executable(app\n"
            "    src/main.cpp\n"
            "    src/app.cpp\n"
            ")\n\n"
            "target_include_directories(app PRIVATE include)\n"
        ),
        "include/app.hpp": (
            "#pragma once\n\n"
            "#include <string>\n\n"
            "// Базовая точка входа прикладной логики\n"
            "void run_app(const std::string& label);\n"
        ),
        "src/app.cpp": (
            '#include "app.hpp"\n'
            "#include <iostream>\n\n"
            "void run_app(const std::string& label) {\n"
            '    std::cout << "[" << label << "] Project ready." << std::endl;\n'
            "}\n"
        ),
        "src/main.cpp": (
            '#include "app.hpp"\n\n'
            "int main() {\n"
            '    run_app("APP");\n'
            "    return 0;\n"
            "}\n"
        ),
    },
}


def generate_directory_tree(
    root: Path,
    max_depth: int = 3,
    prefix: str = "",
    depth: int = 0,
) -> list[str]:
    """Строит ASCII-дерево реальных файлов и папок в директории проекта."""
    if depth >= max_depth:
        return []

    entries = [
        p
        for p in sorted(root.iterdir(), key=lambda item: (not item.is_dir(), item.name.lower()))
        if not (p.is_dir() and p.name in IGNORED_DIRS)
    ]

    lines: list[str] = []
    total = len(entries)

    for idx, entry in enumerate(entries):
        is_last = idx == total - 1
        connector = "└── " if is_last else "├── "
        suffix = "/" if entry.is_dir() else ""
        lines.append(f"{prefix}{connector}{entry.name}{suffix}")

        if entry.is_dir():
            extension = "    " if is_last else "│   "
            lines.extend(
                generate_directory_tree(
                    root=entry,
                    max_depth=max_depth,
                    prefix=prefix + extension,
                    depth=depth + 1,
                )
            )

    return lines


def build_readme(project_dir: Path, name: str, stack: str, description: str) -> str:
    """Формирует README.md на основе фактической файловой структуры."""
    meta = STACK_META[stack]
    about = description.strip() or f"Проект `{name}` на базе **{meta['title']}**."
    tree_lines = "\n".join(generate_directory_tree(project_dir))

    return (
        f"# {name}\n\n"
        f"{about}\n\n"
        "---\n\n"
        "## Стек и структура\n\n"
        f"* **Стек:** {meta['title']}\n\n"
        "```text\n"
        f"{name}/\n"
        f"{tree_lines}\n"
        "```\n\n"
        "---\n\n"
        "## Быстрый старт\n\n"
        "1. Клонируй репозиторий и перейди в папку проекта:\n"
        "   ```powershell\n"
        f"   git clone [https://github.com/koumorikai/](https://github.com/koumorikai/){name}.git\n"
        f"   cd {name}\n"
        "   ```\n\n"
        "2. Установи зависимости / подготовь окружение:\n"
        "   ```powershell\n"
        f"   {meta['setup']}\n"
        "   ```\n\n"
        "3. Запусти проект:\n"
        "   ```powershell\n"
        f"   {meta['run']}\n"
        "   ```\n"
    )


def write_project_files(project_dir: Path, name: str, stack: str, description: str) -> None:
    """Записывает файлы пресета и генерирует README.md по реальному дереву."""
    if stack not in TEMPLATES:
        raise ValueError(f"Неизвестный стек '{stack}'. Доступно: {', '.join(TEMPLATES)}")

    for rel_path, content in TEMPLATES[stack].items():
        target = project_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    (project_dir / "README.md").write_text(
        build_readme(project_dir=project_dir, name=name, stack=stack, description=description),
        encoding="utf-8",
    )