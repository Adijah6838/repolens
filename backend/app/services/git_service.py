"""Service for interacting with Git repositories.

This module handles cloning and pulling from Git repositories into the
local workspace directory defined in settings.
"""

import shutil
from pathlib import Path

from git import Repo, GitCommandError

from app.core.config import settings


def clone_or_pull_repository(repo_url: str, repo_name: str) -> Path:
    """Clone a repository if it doesn't exist, or pull latest changes if it does.
    
    Args:
        repo_url: The remote Git URL.
        repo_name: The name of the repository (used for local folder name).
        
    Returns:
        The local Path where the repository is stored.
        
    Raises:
        GitCommandError: If the clone or pull fails.
    """
    # Sanitize the name to prevent directory traversal
    safe_name = "".join(c for c in repo_name if c.isalnum() or c in ("-", "_"))
    local_path = settings.WORKSPACE_DIR / safe_name

    if local_path.exists():
        # Repository already exists, attempt to pull
        try:
            repo = Repo(local_path)
            origin = repo.remotes.origin
            origin.pull()
            return local_path
        except GitCommandError as e:
            raise GitCommandError(f"Failed to pull updates: {e}", e.status)
    else:
        # Repository doesn't exist, clone it
        try:
            local_path.mkdir(parents=True, exist_ok=True)
            Repo.clone_from(repo_url, local_path)
            return local_path
        except Exception as e:
            # Clean up on failure
            if local_path.exists():
                shutil.rmtree(local_path)
            raise ValueError(f"Failed to clone repository: {e}")
