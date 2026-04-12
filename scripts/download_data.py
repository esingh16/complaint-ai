#!/usr/bin/env python3
"""
Download real CFPB complaint data for use with the system.
Run this once before starting the backend.

Usage:
    python scripts/download_data.py
    python scripts/download_data.py --size 500 --product "Credit card"
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from utils.cfpb_loader import fetch_cfpb_complaints
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "backend" / "data"


def main():
    parser = argparse.ArgumentParser(description="Download CFPB complaint data")
    parser.add_argument("--size", type=int, default=200, help="Number of complaints (default: 200)")
    parser.add_argument("--product", type=str, default=None, help="Filter by product type")
    parser.add_argument("--state", type=str, default=None, help="Filter by US state code")
    args = parser.parse_args()

    os.makedirs(DATA_DIR, exist_ok=True)
    save_path = DATA_DIR / "complaints.csv"

    print(f"📥 Downloading {args.size} CFPB complaints...")
    if args.product:
        print(f"   Product filter: {args.product}")
    if args.state:
        print(f"   State filter: {args.state}")

    df = fetch_cfpb_complaints(
        size=args.size,
        product=args.product,
        state=args.state,
        save_path=str(save_path),
    )

    print(f"\n✅ Downloaded {len(df)} complaints with narratives")
    print(f"   Saved to: {save_path}")
    print(f"\nProduct breakdown:")
    print(df["product"].value_counts().head(10).to_string())


if __name__ == "__main__":
    main()
