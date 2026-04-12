"""
CFPB Complaint Data Loader
Downloads and samples real complaints from the CFPB Consumer Complaint Database.
API Docs: https://cfpb.github.io/api/ccdb/
"""

import requests
import pandas as pd
import json
import os
from pathlib import Path


CFPB_API_BASE = "https://api.consumerfinance.gov/data/complaints"
DATA_DIR = Path(__file__).parent.parent / "data"


def fetch_cfpb_complaints(
    size: int = 100,
    product: str = None,
    state: str = None,
    save_path: str = None,
) -> pd.DataFrame:
    """
    Fetch real complaints from CFPB public API.
    
    Args:
        size: Number of complaints to fetch
        product: Filter by product type (optional)
        state: Filter by US state (optional)  
        save_path: Path to save CSV (optional)
    
    Returns:
        DataFrame with complaint records
    """
    params = {
        "_size": min(size, 100),  # API max per page
        "field": "all",
        "format": "json",
    }
    
    if product:
        params["product"] = product
    if state:
        params["state"] = state

    print(f"Fetching {size} complaints from CFPB API...")
    
    all_complaints = []
    page = 0
    
    while len(all_complaints) < size:
        params["_from"] = page * 100
        
        try:
            response = requests.get(
                f"{CFPB_API_BASE}.json",
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            hits = data.get("hits", {}).get("hits", [])
            
            if not hits:
                break
                
            for hit in hits:
                source = hit.get("_source", {})
                all_complaints.append({
                    "complaint_id": source.get("complaint_id", ""),
                    "narrative": source.get("complaint_what_happened", ""),
                    "product": source.get("product", ""),
                    "sub_product": source.get("sub_product", ""),
                    "issue": source.get("issue", ""),
                    "sub_issue": source.get("sub_issue", ""),
                    "company": source.get("company", ""),
                    "state": source.get("state", ""),
                    "submitted_via": source.get("submitted_via", ""),
                    "date_received": source.get("date_received", ""),
                    "company_response": source.get("company_response", ""),
                    "timely_response": source.get("timely", ""),
                })
            
            page += 1
            
            if len(all_complaints) >= size:
                break
                
        except requests.RequestException as e:
            print(f"API error on page {page}: {e}")
            break
    
    df = pd.DataFrame(all_complaints[:size])
    
    # Filter to only complaints with narratives
    df = df[df["narrative"].str.len() > 50].dropna(subset=["narrative"])
    
    print(f"Fetched {len(df)} complaints with narratives")
    
    if save_path:
        os.makedirs(DATA_DIR, exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"Saved to {save_path}")
    
    return df


def load_sample_complaints(n: int = 10) -> list[dict]:
    """Load a sample of complaints for demo/testing."""
    csv_path = DATA_DIR / "complaints.csv"
    
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        df = df[df["narrative"].str.len() > 50].dropna(subset=["narrative"])
        sample = df.head(n).to_dict(orient="records")
        return sample
    
    # Fallback: fetch from API
    df = fetch_cfpb_complaints(size=n * 3, save_path=str(csv_path))
    return df.head(n).to_dict(orient="records")


def get_demo_complaints() -> list[dict]:
    """Return hardcoded demo complaints for testing without API."""
    return [
        {
            "complaint_id": "DEMO-001",
            "narrative": "I noticed several unauthorized charges on my credit card statement totaling over $2,400. I contacted the company immediately but they refused to issue a provisional credit while investigating. It has been 45 days and they still haven't resolved the issue. I believe this is a violation of Regulation E requirements. I am now being charged interest on the disputed amounts.",
            "product": "Credit card",
            "state": "CA",
            "submitted_via": "Web",
        },
        {
            "complaint_id": "DEMO-002", 
            "narrative": "My personal loan payment was returned as insufficient funds even though I had sufficient funds in my checking account. The company charged me a $35 returned payment fee and then reported me as 30 days late to all three credit bureaus, which dropped my credit score by 87 points. I have documentation showing the funds were available. This error is causing significant financial harm.",
            "product": "Personal loan",
            "state": "TX",
            "submitted_via": "Phone",
        },
        {
            "complaint_id": "DEMO-003",
            "narrative": "The bank closed my checking account without any prior notice and refused to explain why. I had automatic bill payments set up and direct deposit from my employer. The sudden closure caused three bounced payments with fees and my employer's direct deposit was rejected. I am a long-time customer with no history of overdrafts or suspicious activity.",
            "product": "Checking account",
            "state": "NY",
            "submitted_via": "Web",
        },
        {
            "complaint_id": "DEMO-004",
            "narrative": "I have been trying to get mortgage loan modification for 8 months. Every time I call I speak to a different representative who gives conflicting information. I submitted all required documents three times and keep getting told they were not received. Meanwhile foreclosure proceedings have been initiated even though I was told there would be a foreclosure moratorium during the review process.",
            "product": "Mortgage",
            "state": "FL",
            "submitted_via": "Web",
        },
        {
            "complaint_id": "DEMO-005",
            "narrative": "The interest rate on my credit card was increased from 18% to 29.99% without proper advance notice. I received a letter but it was buried in small print and did not clearly state my right to opt out and close the account at the existing rate. When I called to exercise my opt-out right the representative said the deadline had already passed.",
            "product": "Credit card",
            "state": "IL",
            "submitted_via": "Web",
        },
    ]
