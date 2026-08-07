from contextlib import contextmanager
@contextmanager
def connect(settings):
    import psycopg
    with psycopg.connect(settings.postgres_dsn()) as conn: yield conn

