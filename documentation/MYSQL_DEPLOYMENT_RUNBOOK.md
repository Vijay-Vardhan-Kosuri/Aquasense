# AquaSense MySQL 8.0 Deployment Runbook

1. Run `scripts/mysql_setup.sql`.
2. Configure `DB_ENGINE=mysql` in `.env`.
3. Run `python backend/manage.py migrate` and `python backend/manage.py bootstrap_aquasense`.
4. Backup daily with `mysqldump --single-transaction aquasense_db`.
