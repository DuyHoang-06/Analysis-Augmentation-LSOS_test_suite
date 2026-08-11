import os
import sys
import unittest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "test_settings.settings")

import django
django.setup()

suite = unittest.TestLoader().discover(
    "llm_generated_test",
    pattern="*.py"
)

result = unittest.TextTestRunner(verbosity=2).run(suite)

sys.exit(0 if result.wasSuccessful() else 1)