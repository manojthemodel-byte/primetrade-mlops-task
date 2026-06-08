# Primetrade.ai MLOps Task 0 Technical Assessment

Minimal MLOps-style batch job pipeline in Python demonstrating deterministic results, system execution logging, and container deployment readiness.

## Local Execution Instructions

To install dependencies locally and execute the data processing pipeline script, run:

```bash
pip install -r requirements.txt
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log