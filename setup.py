"""Setup script for F.R.I.D.A.Y."""
from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = [line.strip() for line in f if line.strip()]

setup(
    name="friday-ai",
    version="0.1.0",
    description="F.R.I.D.A.Y - Your personal AI assistant that runs on your PC",
    author="You",
    py_modules=["config", "database", "brain", "tools", "cli"],
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "friday=cli:app",
        ],
    },
    python_requires=">=3.11",
)
