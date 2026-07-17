"""
modules/git_status.py

Branch atual do repositório git em que você está trabalhando.
Por padrão olha o diretório atual (onde o main.py roda), mas dá pra
apontar pra um projeto específico via REPO_PATH.
"""

import subprocess

# Se quiser sempre monitorar um projeto fixo (em vez do diretório atual),
# troca aqui, ex: REPO_PATH = "/home/user/meus-projetos/site"
REPO_PATH = None


def get_git_branch(repo_path=REPO_PATH):
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=2,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def has_uncommitted_changes(repo_path=REPO_PATH):
    """Bônus: útil se quiser mostrar um indicador de 'mudanças não commitadas'."""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=2,
        )
        if result.returncode != 0:
            return None
        return len(result.stdout.strip()) > 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
