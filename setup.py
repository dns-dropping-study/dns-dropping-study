# setup.py
from setuptools import setup, find_packages


setup(
    name="dns-dropping-study-artifact",
    version="0.1.0",
    description="Artifact for 'DNSSEC Under Interference'",
    py_modules=["downloader"],  
    packages=find_packages(exclude=["tests*", "docs*"]),
    install_requires=[
        "pandas",
        "matplotlib",
        "numpy",
        "dnspython==2.7.0",
        "pycountry",
        "pycountry-convert",
        "seaborn",
    ],
    python_requires=">=3.8",
)

