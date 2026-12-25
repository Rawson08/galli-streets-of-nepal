"""Download voice models into <workspace>/downloads/voice/<name> (each its own dir; untrusted data).
usage: python -I dl.py <name> <repo_id> [allow_pattern ...]"""
import sys
from huggingface_hub import snapshot_download

name, repo = sys.argv[1], sys.argv[2]
pats = sys.argv[3:] or None
p = snapshot_download(repo_id=repo, local_dir=f"<workspace>/downloads/voice{name}", allow_patterns=pats)
print("DONE", name, p, flush=True)
