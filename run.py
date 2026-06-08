import argparse
import json
import logging
import os
import time
import traceback
import numpy as np
import pandas as pd
import yaml

def setup_logger(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def write_metrics(output_path, version, status, fields):
    out_dict = {"version": version, "status": status}
    out_dict.update(fields)
    with open(output_path, "w") as f:
        json.dump(out_dict, f, indent=4)
    print(json.dumps(out_dict, indent=4))

def main():
    start_time = time.time()
    
    parser = argparse.ArgumentParser(description="Primetrade.ai MLOps Task 0")
    parser.add_argument("--input", required=True, help="Path to input data.csv")
    parser.add_argument("--config", required=True, help="Path to config.yaml")
    parser.add_argument("--output", required=True, help="Path to output metrics.json")
    parser.add_argument("--log-file", required=True, help="Path to output run.log")
    args = parser.parse_args()
    
    setup_logger(args.log_file)
    logging.info("Job start timestamp initiated.")
    
    cfg_version = "v1" 
    
    try:
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Configuration file not found at: {args.config}")
            
        with open(args.config, "r") as f:
            try:
                config = yaml.safe_load(f)
            except Exception as e:
                raise ValueError(f"Invalid config structure: YAML syntax error: {str(e)}")
                
        if not config or not all(k in config for k in ["seed", "window", "version"]):
            raise ValueError("Invalid config structure: Missing required fields (seed, window, version)")
            
        seed = config["seed"]
        window = config["window"]
        cfg_version = config["version"]
        
        np.random.seed(seed)
        logging.info(f"Config loaded + validated. Seed: {seed}, Window: {window}, Version: {cfg_version}")
        
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Missing input file: Data file not found at {args.input}")
            
        if os.path.getsize(args.input) == 0:
            raise ValueError("Empty file: The input dataset contains no data.")
            
        try:
            df = pd.read_csv(args.input)
        except Exception:
            raise ValueError("Invalid CSV format: Failed to parse input as CSV.")
            
        if "close" not in df.columns:
            raise ValueError("Missing required column: 'close' header is absent.")
            
        rows_count = len(df)
        logging.info(f"Rows loaded successfully: {rows_count} items found.")
        
        logging.info("Processing step: Generating rolling mean indicators.")
        df["rolling_mean"] = df["close"].rolling(window=window).mean()
        
        logging.info("Processing step: Evaluating core signal rules logic.")
        df["signal"] = 0
        
        valid_mask = df["rolling_mean"].notna()
        df.loc[valid_mask & (df["close"] > df["rolling_mean"]), "signal"] = 1
        
        signal_rate = float(df["signal"].mean())
        
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        metrics_fields = {
            "rows_processed": rows_count,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed
        }
        
        write_metrics(args.output, cfg_version, "success", metrics_fields)
        logging.info(f"Job completed with status: success.")
        
    except Exception as err:
        logging.error(f"Validation error or exception caught: {str(err)}")
        error_fields = {"error_message": str(err)}
        write_metrics(args.output, cfg_version, "error", error_fields)
        exit(1)

if __name__ == "__main__":
    main()