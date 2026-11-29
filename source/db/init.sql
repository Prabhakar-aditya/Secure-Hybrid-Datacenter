-- Runs automatically on first container start (Postgres official image
-- executes every .sql file in /docker-entrypoint-initdb.d/).

CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL
);

INSERT INTO courses (title) VALUES
    ('Introduction to Cyber Security'),
    ('Cloud Network Architecture'),
    ('Applied Cryptography')
ON CONFLICT DO NOTHING;

-- Principle of least privilege at the DB layer too: a read-only role for
-- reporting, separate from the application's read-write role. This mirrors
-- the IAM "Database Administrator" vs "Developer" distinction documented
-- in configuration/security_groups.md.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'readonly_role') THEN
        CREATE ROLE readonly_role;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE coursedb TO readonly_role;
GRANT SELECT ON courses TO readonly_role;
