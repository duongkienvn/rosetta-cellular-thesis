"""Safe unique destination-owned pytest scratch, including a fresh public checkout."""
from pathlib import Path
import tempfile
import pytest
from rosetta_thesis.paths import PathGuard


def pytest_configure(config):
    if config.option.basetemp is None:
        root = Path(config.rootpath) / '.local'
        guard = PathGuard((root,))
        guard.mkdir(root)
        # Pytest may clean only this newly allocated, empty test-owned directory.
        config.option.basetemp = tempfile.mkdtemp(prefix='pytest-', dir=root)


def pytest_collection_modifyitems(items):
    for item in items:
        if item.path.name == 'test_foundation.py' and (
            'legacy' in item.fixturenames or item.name == 'test_migration_hash_integrity'
        ):
            item.add_marker(pytest.mark.legacy_reference)
