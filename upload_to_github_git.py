#!/usr/bin/env python3
"""
Uploads filtered_tv.m3u to GitHub using a local git clone.
"""

import subprocess
import shutil
from pathlib import Path
from datetime import datetime
import sys

# ====================== CONFIG ======================
# Location of the filtered playlist
LOCAL_M3U = Path(r"C:\Users\timsc\Downloads\MEmu Download\IPTV\filtered_tv.m3u")

# Location of your cloned GitHub repo
REPO_DIR = Path(r"C:\Scripts\Filter_M3u\Timmy_Chew_Chew")

# Name of the file inside the repo
TARGET_FILENAME = "filtered_tv.m3u"
# ====================================================

def run_git(command: list[str]) -> bool:
    """Run a git command inside the repo folder."""
    try:
        result = subprocess.run(
            ["git"] + command,
            cwd=REPO_DIR,
            capture_output=True,
            text=True,
            check=True
        )
        if result.stdout.strip():
            print(result.stdout.strip())
        return True
    except subprocess.CalledProcessError as e:
        print("Git error:")
        print(e.stderr)
        return False

def main():
    if not LOCAL_M3U.exists():
        print(f"ERROR: Filtered playlist not found → {LOCAL_M3U}")
        return 1

    if not REPO_DIR.exists():
        print(f"ERROR: Repo folder not found → {REPO_DIR}")
        print("Did you run the 'git clone' command?")
        return 1

    target = REPO_DIR / TARGET_FILENAME

    # Copy the new filtered playlist into the repo
    shutil.copy2(LOCAL_M3U, target)
    print(f"Copied → {target}")

    # Git commands
    if not run_git(["add", TARGET_FILENAME]):
        return 1

    commit_msg = f"Update filtered playlist - {datetime.now():%Y-%m-%d %H:%M}"
    if not run_git(["commit", "-m", commit_msg]):
        # If nothing changed, git commit fails — that's okay
        print("No changes to commit (file was identical).")
        return 0

    print("Pushing to GitHub...")
    if not run_git(["push"]):
        return 1

    print("Success! File uploaded to GitHub.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
