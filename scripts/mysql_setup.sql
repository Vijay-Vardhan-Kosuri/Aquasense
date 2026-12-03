CREATE DATABASE IF NOT EXISTS aquasense_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'aquasense_user'@'localhost' IDENTIFIED BY 'ChangeMeStrongPassword!';
CREATE USER IF NOT EXISTS 'aquasense_user'@'%' IDENTIFIED BY 'ChangeMeStrongPassword!';

GRANT ALL PRIVILEGES ON aquasense_db.* TO 'aquasense_user'@'localhost';
GRANT ALL PRIVILEGES ON aquasense_db.* TO 'aquasense_user'@'%';
FLUSH PRIVILEGES;
