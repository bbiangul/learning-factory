FROM python:3.12-slim

RUN python -m pip install --no-cache-dir \
    "pytest>=8,<10" blinker dill "numpy>=2" "pandas>=2.2" \
    "pyomo>=6.8" networkx "oemof.tools>=0.4.3" "oemof.network>=0.5.1b2"
