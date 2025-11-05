from django.core.management.base import BaseCommand, CommandParser

from api.models import Repository
from api.utils.index_repo import index_repository


class Command(BaseCommand):
    help = "Index repository code and docs into embeddings store"

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("repo_id", type=int)
        parser.add_argument("path", type=str)

    def handle(self, *args, **options):
        repo_id = options["repo_id"]
        path = options["path"]
        repo = Repository.objects.get(id=repo_id)
        count = index_repository(repo, path)
        self.stdout.write(self.style.SUCCESS(f"Indexed {count} chunks for repository {repo_id}"))





