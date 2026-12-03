import os
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("DB_ENGINE", "sqlite")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.conf import settings
from django.core.management import call_command


@pytest.fixture(scope="session")
def django_db_setup(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "test_aquasense.sqlite3"
    settings.DATABASES["default"]["NAME"] = str(db_file)
    call_command("migrate", verbosity=0)
    return db_file


@pytest.fixture
def db(django_db_setup):
    return django_db_setup
