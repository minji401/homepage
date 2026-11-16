import os

from django.conf import settings
from django.test import SimpleTestCase


class DatabaseIsolationTests(SimpleTestCase):
    def test_production_urls_are_not_in_the_environment(self):
        self.assertNotIn("DATABASE_URL", os.environ)
        self.assertNotIn("SHARED_DATABASE_URL", os.environ)

    def test_default_and_shared_are_memory_sqlite(self):
        self.assertEqual(set(settings.DATABASES), {"default", "shared"})
        for alias, cfg in settings.DATABASES.items():
            self.assertEqual(cfg["ENGINE"], "django.db.backends.sqlite3", alias)
            name = str(cfg["NAME"])
            self.assertTrue(name == ":memory:" or "mode=memory" in name, name)
            test_name = str(cfg["TEST"]["NAME"])
            self.assertTrue(test_name == ":memory:" or "mode=memory" in test_name, test_name)
