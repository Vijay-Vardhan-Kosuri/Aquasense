import os, subprocess, sys

def main():
    env = os.environ.copy()
    env.setdefault("DB_ENGINE", "sqlite")
    for cmd in [
        [sys.executable, "backend/manage.py", "check"],
        [sys.executable, "backend/manage.py", "makemigrations", "--check", "--dry-run"],
        [sys.executable, "-m", "pytest", "tests/", "-v"],
    ]:
        subprocess.run(cmd, env=env, check=True)

if __name__ == "__main__":
    main()
