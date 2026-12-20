
import threading
import time

from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from qa.runner import PROJECT_ROOT, run_tests


# Wait for editing and repeated save events to settle.
DEBOUNCE_SECONDS = 1.5

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "htmlcov",
    "node_modules",
    "staticfiles",
    "media",
}

IGNORED_PATHS = {
    PROJECT_ROOT / "qa" / "reports",
}


class PythonChangeHandler(FileSystemEventHandler):

    def __init__(self):
        self.timer = None
        self.lock = threading.Lock()

    def is_relevant(self, file_path):
        path = Path(file_path).resolve()

        if path.suffix.lower() != ".py":
            return False

        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            return False

        if any(path == ignored or ignored in path.parents
               for ignored in IGNORED_PATHS):
            return False

        return path == PROJECT_ROOT or PROJECT_ROOT in path.parents

    def schedule_test_run(self, file_path):
        if not self.is_relevant(file_path):
            return

        relative_path = Path(file_path).resolve().relative_to(PROJECT_ROOT)

        print(f"\n[CHANGE DETECTED] {relative_path}")

        with self.lock:
            if self.timer is not None:
                self.timer.cancel()

            self.timer = threading.Timer(
                DEBOUNCE_SECONDS,
                self.execute_tests,
            )

            self.timer.daemon = True
            self.timer.start()

    def execute_tests(self):
        print("\n[WATCHER] Changes settled. Starting QA tests...")
        run_tests()

    def on_created(self, event):
        if not event.is_directory:
            self.schedule_test_run(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self.schedule_test_run(event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self.schedule_test_run(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self.schedule_test_run(event.src_path)
            self.schedule_test_run(event.dest_path)


def start_watcher():
    event_handler = PythonChangeHandler()
    observer = Observer()

    observer.schedule(
        event_handler,
        str(PROJECT_ROOT),
        recursive=True,
    )

    observer.start()

    print("\n========================================")
    print("       PORTFLOW AUTOMATED QA WATCHER")
    print("========================================")
    print("Monitoring:", PROJECT_ROOT)
    print("File types: Python (.py)")
    print("Debounce:", DEBOUNCE_SECONDS, "seconds")
    print("Press CTRL+C to stop.")
    print("========================================\n")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping PortFlow QA Watcher...")

    finally:
        with event_handler.lock:
            if event_handler.timer is not None:
                event_handler.timer.cancel()

        observer.stop()
        observer.join()

        print("QA Watcher stopped.")


if __name__ == "__main__":
    start_watcher()
