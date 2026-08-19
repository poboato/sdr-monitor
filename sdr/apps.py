from django.apps import AppConfig
from django.db.backends.signals import connection_created


def configure_sqlite(sender, connection, **kwargs):
    """Put sqlite into WAL mode and give it a busy timeout.

    The reader writes a burst of transmission chunks roughly once per second
    for the whole duration of a recording. In the default rollback-journal
    mode every one of those writes locks out all readers, so the web UI, the
    classifier and any external consumer of the database intermittently see
    "database is locked". WAL lets readers proceed while a write is in
    progress, and the busy timeout makes the remaining writer-vs-writer
    collisions wait instead of failing.

    No-op for any other database engine.
    """
    if connection.vendor == "sqlite":
        cursor = connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA busy_timeout=5000;")


class SdrConfig(AppConfig):
    name = "sdr"

    def ready(self):
        connection_created.connect(configure_sqlite)
