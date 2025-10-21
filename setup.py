# setup.py
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="html2pdf",
    version="0.1.2",
    description="将在线 HTML 页面（含 CSS/图片）转换为高质量 PDF",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="you@example.com",
    url="https://github.com/yourname/html2pdf",
    packages=find_packages(),
    install_requires=[
        "requests",
        "beautifulsoup4",
        "weasyprint",
    ],
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "html2pdf=html2pdf.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Utilities",
        "Topic :: Text Processing :: Markup :: HTML",
    ],
)