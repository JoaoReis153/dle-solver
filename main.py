import sys
from datetime import datetime, timedelta

from getSolution import get_solution
from url_registry import get_selected_entries
from utils import (
    format_last_updated,
    getFileFromLink,
    newDriver,
    read_last_updated,
)


def _human_age(delta):
    total_seconds = int(delta.total_seconds())
    if total_seconds < 60:
        return f"{total_seconds}s ago"
    if total_seconds < 3600:
        return f"{total_seconds // 60}m ago"
    if total_seconds < 86400:
        return f"{total_seconds // 3600}h ago"
    return f"{total_seconds // 86400}d ago"


def _prompt_run_load(message):
    print(f"    {message}")
    while True:
        try:
            answer = input("    Run load now? [y/N] (N = run as is): ").strip().lower()
        except EOFError:
            print()
            return False

        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False

        print("    Please answer 'y' or 'n'.")


def _load_database(url, file_path):
    print("    Running load...")
    from getNames import write_database

    write_database(url)

    last_updated = read_last_updated(file_path)
    if last_updated is None:
        print("    Load finished, but the date in the file is still invalid. Running as is.")
        return None

    age = datetime.now() - last_updated
    print(f"    Database last updated: {format_last_updated(last_updated)} ({_human_age(age)})")
    return last_updated


def _print_database_status(url_id, url):
    file_path = getFileFromLink(url)

    if not file_path.exists():
        print(f"[{url_id}] {url}")
        print(f"    Database file missing: {file_path.name}")
        print("    Run ./load.sh to create or update this database file.")
        return False

    print(f"[{url_id}] {url}")

    last_updated = read_last_updated(file_path)
    if last_updated is None:
        if not _prompt_run_load(f"Database last updated date in {file_path.name} is invalid."):
            print("    Running as is.")
            return True

        _load_database(url, file_path)
        return True

    age = datetime.now() - last_updated
    print(f"    Database last updated: {format_last_updated(last_updated)} ({_human_age(age)})")

    if age > timedelta(days=14):
        message = (
            "Database has not been updated in over 2 weeks. "
            "There may have been new champions released."
        )
        if _prompt_run_load(message):
            _load_database(url, file_path)
        else:
            print("    Running as is.")

    return True


def run(selected_ids=None):
    selected_entries = get_selected_entries(selected_ids or [])

    if not selected_entries:
        print("No valid URL IDs were provided. Nothing to run.")
        return

    print(f"Running {len(selected_entries)} URL(s)...")

    for url_id, url in selected_entries:
        if not _print_database_status(url_id, url):
            continue

        options, driver, wait = newDriver(url, headless=False)
        get_solution(options, driver, wait, url)
        driver.quit()


run(sys.argv[1:])