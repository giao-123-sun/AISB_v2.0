#!/usr/bin/env python3
"""
Setup script for AISB v2.0 framework.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    with open(requirements_path, 'r') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="aisb-framework",
    version="2.0.0",
    author="AISB Framework Team",
    author_email="aisb@example.com",
    description="AI Scientist Benchmark (AISB) v2.0 Framework",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/aisb-framework",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Testing",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "aisb-cli=aisb_cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "aisb-cli": ["*.py"],
    },
    keywords="artificial intelligence, benchmarking, scientific discovery, machine learning",
    project_urls={
        "Bug Reports": "https://github.com/example/aisb-framework/issues",
        "Source": "https://github.com/example/aisb-framework",
        "Documentation": "https://github.com/example/aisb-framework/docs",
    },
)