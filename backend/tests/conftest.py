"""Make the test suite independent of the developer's local .env file.

``app.config`` reads environment variables (and .env via python-dotenv, which never
overrides variables that are already set) when it is imported, so the defaults are
fixed here before any test module imports the application.
"""
import os

for name, value in {
    "AUTH_ENABLED": "false",
    "SEARCH_ENABLED": "false",
    "MONGO_SEARCH_ENABLED": "false",
    "MONGO_ENABLED": "false",
}.items():
    os.environ[name] = value
