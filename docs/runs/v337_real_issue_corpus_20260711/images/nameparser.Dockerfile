FROM python:3.12-slim

RUN python -m pip install --no-cache-dir \
    "pytest>=8,<10" "pytest-timeout>=2.4,<3" "dill>=0.2.5"
