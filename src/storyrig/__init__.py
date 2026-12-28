"""StoryRig: a Python-first 2D storytelling and animation engine."""

from dotenv import load_dotenv

# Load the project-root .env before importing any modules that read settings.
# Keep already-exported process variables authoritative.
load_dotenv(override=False)

__version__ = "0.1.0"
