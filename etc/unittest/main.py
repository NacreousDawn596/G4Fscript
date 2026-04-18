import unittest

import g4fscript.version
from g4fscript.errors import VersionNotFoundError

DEFAULT_MESSAGES = [{'role': 'user', 'content': 'Hello'}]

class TestGetLastProvider(unittest.TestCase):

    def test_get_latest_version(self):
        current_version = g4fscript.version.utils.current_version
        if current_version is not None:
            self.assertIsInstance(g4fscript.version.utils.current_version, str)
        try:
            self.assertIsInstance(g4fscript.version.utils.latest_version, str)
        except VersionNotFoundError:
            pass