import time
from pathlib import Path

from django.core.management.base import BaseCommand, CommandParser
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from api.models import Repository
from api.utils.parse_repo import extract_symbols
from api.utils.summarize import generate_readme
from api.models import Documentation


class RepoChangeHandler(FileSystemEventHandler):
    def __init__(self, repo_path: Path, repository_id: int) -> None:
        super().__init__()
        self.repo_path = repo_path
        self.repository_id = repository_id

    def on_any_event(self, event):  # type: ignore[no-redef]
        symbols = extract_symbols(str(self.repo_path))
        md, summary = generate_readme(symbols)
        last_doc = Documentation.objects.filter(repository_id=self.repository_id).order_by("-version").first()
        next_version = (last_doc.version + 1) if last_doc else 1
        Documentation.objects.create(
            repository_id=self.repository_id,
            commit_sha="local",
            readme_markdown=md,
            summary_json=summary,
            version=next_version,
        )


class Command(BaseCommand):
    help = "Watch a repository path and auto-regenerate documentation on changes"

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("repo_id", type=int, help="Repository ID to watch")
        parser.add_argument("path", type=str, help="Local repository path to watch")

    def handle(self, *args, **options):
        repo_id = options["repo_id"]
        path = Path(options["path"]).resolve()
        if not path.exists():
            self.stderr.write("Provided path does not exist")
            return

        event_handler = RepoChangeHandler(path, repo_id)
        observer = Observer()
        observer.schedule(event_handler, str(path), recursive=True)
        observer.start()
        self.stdout.write(f"Watching {path} for changes...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()





