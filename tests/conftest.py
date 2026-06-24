"""Pytest configuration for mcli-forge tests."""

import asyncio
import pytest


# pytest-asyncio mode: each test that uses @pytest.mark.asyncio gets its own event loop.
# If pytest-asyncio is unavailable in the environment, tests requiring async will be skipped
# at collection by the missing marker.
