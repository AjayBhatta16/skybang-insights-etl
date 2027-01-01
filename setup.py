from setuptools import setup, find_packages

setup(
    name="utils",
    version="1.0.40",
    packages=find_packages(),
    install_requires=[
        "nflreadpy",
        "joblib",
        "google-cloud-firestore",
        "google-auth",
        "pyspark",
        "pandas",
        "numpy"
    ]
)