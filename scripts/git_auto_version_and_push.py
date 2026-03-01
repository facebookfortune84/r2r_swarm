import os
import subprocess
import sys
import argparse

def get_version():
    if not os.path.exists("VERSION"):
        return "0.1.0"
    with open("VERSION", "r") as f:
        return f.read().strip()

def bump_version(version, part="patch"):
    try:
        parts = list(map(int, version.split(".")))
    except ValueError:
        parts = [0, 1, 0]
        
    if part == "major":
        parts[0] += 1
        parts[1] = 0
        parts[2] = 0
    elif part == "minor":
        parts[1] += 1
        parts[2] = 0
    else:
        parts[2] += 1
    return ".".join(map(str, parts))

def run_git(args):
    try:
        result = subprocess.run(["git"] + args, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Git error: {result.stderr.strip()}")
            return False
        return True
    except Exception as e:
        print(f"Exception: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Auto-version and tag git repository.")
    parser.add_argument("--bump", choices=["patch", "minor", "major"], default="patch", help="Level of version bump.")
    parser.add_argument("--push", action="store_true", help="Push changes and tags to remote.")
    args = parser.parse_args()

    current_v = get_version()
    new_v = bump_version(current_v, args.bump)
    print(f"Bumping version: {current_v} -> {new_v}")
    
    with open("VERSION", "w") as f:
        f.write(new_v)
        
    # Check if in a git repo
    if not os.path.exists(".git"):
        print("Error: .git directory not found. Version updated but git actions skipped.")
        return

    if not run_git(["add", "VERSION"]): return
    if not run_git(["commit", "-m", f"chore: bump version to v{new_v}"]): return
    if not run_git(["tag", f"v{new_v}"]): return
    
    print(f"[OK] Committed and tagged v{new_v}")
    
    if args.push:
        print("Pushing to origin...")
        run_git(["push"])
        run_git(["push", "--tags"])
        print("[OK] Pushed.")
    else:
        print("Run 'git push && git push --tags' to upload changes.")

if __name__ == "__main__":
    main()
