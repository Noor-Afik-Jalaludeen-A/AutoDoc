import os
from pathlib import Path
from typing import Tuple

from git import Repo


def clone_or_update_repo(repo_url: str, user_id: int) -> Tuple[str, str]:
    base_dir = Path.home() / ".autodoc" / "repos" / str(user_id)
    base_dir.mkdir(parents=True, exist_ok=True)
    repo_name = repo_url.rsplit("/", 1)[-1].replace(".git", "")
    local_path = base_dir / repo_name

    if local_path.exists() and (local_path / ".git").exists():
        repo = Repo(str(local_path))
        repo.remotes.origin.fetch()
        repo.git.checkout("-f")
        repo.remotes.origin.pull()
    else:
        repo = Repo.clone_from(repo_url, str(local_path))

    commit_sha = repo.head.commit.hexsha
    return str(local_path), commit_sha





