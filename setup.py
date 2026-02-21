from setuptools import setup, find_packages

setup(
    name="linkcheck",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "ruff>=0.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "linkcheck=linkcheck.cli:main",
        ],
    },
    python_requires=">=3.9",
)
