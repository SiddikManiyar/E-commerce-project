CREATE DATABASE IF NOT EXISTS smart_attendance_db;

CREATE USER IF NOT EXISTS 'attendance_user'@'localhost' IDENTIFIED BY 'attendance_pass';
CREATE USER IF NOT EXISTS 'attendance_user'@'127.0.0.1' IDENTIFIED BY 'attendance_pass';

GRANT ALL PRIVILEGES ON smart_attendance_db.* TO 'attendance_user'@'localhost';
GRANT ALL PRIVILEGES ON smart_attendance_db.* TO 'attendance_user'@'127.0.0.1';

FLUSH PRIVILEGES;
