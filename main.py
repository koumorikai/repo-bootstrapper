import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from github_api import create_github_repo
from templates import STACK_META, TEMPLATES, WORKSPACE_DIRS, write_project_files

BASE_WORKSPACE = Path(r"D:\projects")


def run_cmd(args: list[str] | str, cwd: Path, use_shell: bool = False, env: dict[str, str] | None = None) -> None:
    subprocess.run(args, cwd=cwd, check=True, shell=use_shell, env=env)


def run_git(args: list[str], cwd: Path) -> None:
    run_cmd(["git", *args], cwd=cwd, use_shell=False)


def sanitize_dart_package_name(name: str) -> str:
    """Приводит имя проекта к валидному snake_case для Flutter."""
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", name.lower())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"app_{cleaned}" if cleaned else "flutter_app"
    return cleaned


def _move_contents(src_dir: Path, dst_dir: Path) -> None:
    for item in src_dir.iterdir():
        target = dst_dir / item.name
        if target.exists():
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
        shutil.move(str(item), str(target))


def scaffold_stack(project_dir: Path, name: str, stack: str) -> None:
    """Запускает штатные CLI-команды создания проекта для React и Flutter."""
    if stack not in {"react", "flutter"}:
        return

    env = os.environ.copy()
    env["NPM_CONFIG_YES"] = "true"
    env["CI"] = "true"

    with tempfile.TemporaryDirectory(dir=project_dir.parent) as tmp_str:
        tmp_root = Path(tmp_str)

        if stack == "react":
            npm_bin = shutil.which("npm.cmd") or shutil.which("npm")
            if not npm_bin:
                raise FileNotFoundError("Не найден npm в PATH.")
            pkg_folder = "vite-project"
            cmd = (
                f'"{npm_bin}" create --yes vite@latest {pkg_folder} '
                f"-- --template react-ts --no-interactive"
            )
            subprocess.run(
                cmd,
                cwd=tmp_root,
                check=True,
                shell=True,
                env=env,
                input="\n\n\n",
                text=True,
            )
            _move_contents(tmp_root / pkg_folder, project_dir)

        elif stack == "flutter":
            flutter_bin = shutil.which("flutter.bat") or shutil.which("flutter")
            if not flutter_bin:
                raise FileNotFoundError("Не найден flutter в PATH.")
            pkg_name = sanitize_dart_package_name(name)
            cmd = f'"{flutter_bin}" create --org com.koumorikai --project-name {pkg_name} {pkg_name}'
            run_cmd(cmd, cwd=tmp_root, use_shell=True, env=env)
            _move_contents(tmp_root / pkg_name, project_dir)


def resolve_target_dir(name: str, stack: str, folder_type: str | None) -> Path:
    """Определяет папку внутри D:\\projects строго по структуре пользователя."""
    if folder_type:
        return BASE_WORKSPACE / WORKSPACE_DIRS[folder_type] / name

    default_key = STACK_META[stack]["default_type"]
    default_folder = WORKSPACE_DIRS[default_key]
    print(f"Куда положить проект '{name}'?")
    print(f"  [Enter] -> D:\\projects\\{default_folder}\\{name} (по умолчанию для {stack})")
    for key, folder in WORKSPACE_DIRS.items():
        print(f"  {key:<8} -> D:\\projects\\{folder}\\{name}")

    choice = input("Выбор раздела: ").strip().lower()
    if not choice:
        return BASE_WORKSPACE / default_folder / name
    if choice in WORKSPACE_DIRS:
        return BASE_WORKSPACE / WORKSPACE_DIRS[choice] / name
    raise ValueError(f"Неизвестный раздел '{choice}'. Доступно: {', '.join(WORKSPACE_DIRS)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gh-init",
        description="Создание проекта в структуре D:\\projects и синхронизация с GitHub (koumorikai)",
        epilog=(
            "Примеры:\n"
            '  gh-init tg-alert bot -d "Бот уведомлений"\n'
            '  gh-init api-service flask -t apps -d "Бэкенд на Flask"\n'
            '  gh-init web-portal django -t apps -d "Проект на Django"\n'
            '  gh-init promo-site react -t www --public -d "Новый сайт"\n'
            '  gh-init lab-3 cpp -t practice -d "Лабораторная №3"\n'
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("name", help="Имя репозитория и папки проекта")
    parser.add_argument(
        "stack",
        nargs="?",
        default="python",
        choices=list(TEMPLATES.keys()),
        help="Стек проекта (python, bot, flask, django, react, flutter, cpp)",
    )
    parser.add_argument(
        "-t",
        "--type",
        dest="folder_type",
        choices=list(WORKSPACE_DIRS.keys()),
        help="Папка назначения: apps | bots | scripts | www | algo | practice",
    )
    parser.add_argument("--public", action="store_true", help="Сделать репозиторий публичным (по умолчанию приватный)")
    parser.add_argument("-d", "--desc", default="", help="Описание проекта для GitHub и README.md")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError(
            "Не найден GITHUB_TOKEN в переменных среды.\n"
            'Выполни в PowerShell: setx GITHUB_TOKEN "ghp_твой_токен" и перезапусти терминал.'
        )

    project_dir = resolve_target_dir(name=args.name, stack=args.stack, folder_type=args.folder_type)

    if project_dir.exists():
        raise FileExistsError(f"Папка уже существует: {project_dir}")

    print(f"\n[1/4] Генерирую проект ({args.stack}) в {project_dir}...")
    project_dir.mkdir(parents=True)
    scaffold_stack(project_dir=project_dir, name=args.name, stack=args.stack)
    write_project_files(project_dir=project_dir, name=args.name, stack=args.stack, description=args.desc)

    print(f"[2/4] Создаю {'публичный' if args.public else 'приватный'} репозиторий на GitHub...")
    clone_url = create_github_repo(
        name=args.name,
        token=token,
        private=not args.public,
        description=args.desc,
    )

    print("[3/4] Инициализирую Git и делаю первый коммит...")
    run_git(["init", "-b", "main"], cwd=project_dir)
    run_git(["add", "."], cwd=project_dir)
    run_git(["commit", "-m", "chore: initial project structure and README"], cwd=project_dir)
    run_git(["remote", "add", "origin", clone_url], cwd=project_dir)

    print("[4/4] Отправляю в origin/main...")
    run_git(["push", "-u", "origin", "main"], cwd=project_dir)

    meta = STACK_META[args.stack]
    print("\nГотово!")
    print(f"  Папка:       {project_dir}")
    print(f"  Репозиторий: {clone_url.removesuffix('.git')}")
    print("\nЧто дальше:")
    print(f'  cd "{project_dir}"')
    print(f"  {meta['setup']}")
    print(f"  {meta['run']}")
    print("  code .")


if __name__ == "__main__":
    main()