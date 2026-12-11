import os
import sys
import ctypes
from pathlib import Path

HOME = Path(os.environ.get("USERPROFILE", str(Path.home())))
LOCAL = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local"))
WINDIR = Path(os.environ.get("WINDIR", r"C:\Windows"))

total = 0


def human(n):
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} ТБ"


def clean_dir(path, title):
    """Удаляет файлы внутри папки. Саму папку не трогает."""
    global total
    path = Path(path)
    if not path.exists():
        print(f"  [пропуск] {title}: папки нет")
        return
    freed = 0
    skipped = 0
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            f = Path(root) / name
            try:
                size = f.stat().st_size
                f.unlink()
                freed += size
            except Exception:
                skipped += 1
        for name in dirs:
            try:
                (Path(root) / name).rmdir()
            except Exception:
                pass
    total += freed
    extra = f", не удалось (занято): {skipped}" if skipped else ""
    print(f"  [ok] {title}: освобождено {human(freed)}{extra}")


def clean_thumbnails():
    global total
    folder = LOCAL / "Microsoft" / "Windows" / "Explorer"
    freed = 0
    if folder.exists():
        for f in folder.glob("thumbcache_*.db"):
            try:
                size = f.stat().st_size
                f.unlink()
                freed += size
            except Exception:
                pass
    total += freed
    print(f"  [ok] Миниатюры: освобождено {human(freed)}")


def empty_recycle_bin():
    try:
        # 1 = без вопроса, 2 = без окна прогресса, 4 = без звука
        res = ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 1 | 2 | 4)
        if res == 0:
            print("  [ok] Корзина очищена")
        else:
            print("  [ок] Корзина уже пуста или недоступна")
    except Exception as e:
        print(f"  [ошибка] Корзина: {e}")


def main():
    print("=" * 50)
    print("ОЧИСТКА WINDOWS")
    print("=" * 50)
    print("Совет: закройте браузеры перед очисткой.\n")

    print("Временные файлы:")
    clean_dir(os.environ.get("TEMP", LOCAL / "Temp"), "Temp пользователя")
    clean_dir(WINDIR / "Temp", "Windows\\Temp")

    print("\nКэш браузеров:")
    browsers = {
        "Chrome": LOCAL / "Google" / "Chrome" / "User Data" / "Default",
        "Edge": LOCAL / "Microsoft" / "Edge" / "User Data" / "Default",
        "Яндекс Браузер": LOCAL / "Yandex" / "YandexBrowser" / "User Data" / "Default",
    }
    for name, base in browsers.items():
        for sub in ("Cache", "Code Cache", "GPUCache"):
            clean_dir(base / sub, f"{name}: {sub}")

    print("\nМиниатюры:")
    clean_thumbnails()

    print("\nКорзина:")
    empty_recycle_bin()

    print("\nПапка Загрузки:")
    downloads = HOME / "Downloads"
    if downloads.exists():
        count = sum(len(files) for _, _, files in os.walk(downloads))
        print(f"  Файлов в Загрузках: {count}")
        answer = input("  Очистить Загрузки? Это НЕОБРАТИМО. Введите ДА: ").strip()
        if answer.upper() == "ДА":
            clean_dir(downloads, "Загрузки")
        else:
            print("  [пропуск] Загрузки не тронуты")
    else:
        print("  [пропуск] папки Downloads нет")

    print("\n" + "=" * 50)
    print(f"ИТОГО освобождено: {human(total)}")
    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nОШИБКА: {e}")
        sys.exit(1)