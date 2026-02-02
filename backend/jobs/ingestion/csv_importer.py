"""
CSV Importer: reads CSV files, normalizes data, and ingests into Supabase.
Handles flexible column names and deduplication.
"""

import logging
import uuid
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from backend.core.database import SessionLocal
from backend.models.organization import Organization
from backend.jobs.discovery.dedupe import generate_dedupe_key, normalize_domain

logger = logging.getLogger(__name__)

# Column mapping configuration (case-insensitive)
COLUMN_MAPPING = {
    "name": ["name", "organization", "company", "church", "school"],
    "domain": ["domain", "website", "url", "site"],
    "city": ["city", "town", "location"],
    "state": ["state", "province"],
    "email": ["email", "contact_email", "address_email"],
    "phone": ["phone", "telephone", "contact_phone", "mobile"],
    "address": ["address", "street", "street_address"],
}

def detect_column_mapping(df: pd.DataFrame) -> Dict[str, str]:
    """
    Map CSV columns to database fields based on known aliases.
    Returns: {db_field: csv_column_name}
    """
    mapping = {}
    csv_cols = [c.lower() for c in df.columns]
    
    for db_field, aliases in COLUMN_MAPPING.items():
        for alias in aliases:
            if alias in csv_cols:
                # Find original column name
                original_col = df.columns[csv_cols.index(alias)]
                mapping[db_field] = original_col
                break
    
    return mapping

def import_csv_file(filepath: str) -> Dict[str, int]:
    """
    Import organizations from a CSV file.
    1. Read CSV using pandas
    2. Detect columns
    3. Normalize and Dedupe
    4. Insert into DB (skip duplicates)
    
    Returns summary: {total, inserted, duplicates, errors}
    """
    summary = {"total": 0, "inserted": 0, "duplicates": 0, "errors": 0}
    
    try:
        df = pd.read_csv(filepath)
        summary["total"] = len(df)
        
        mapping = detect_column_mapping(df)
        if "name" not in mapping:
            logger.error("CSV missing required 'name' column")
            summary["errors"] = len(df)
            return summary

        db = SessionLocal()
        
        for _, row in df.iterrows():
            try:
                # Extract fields
                name = str(row[mapping["name"]]).strip() if "name" in mapping and pd.notna(row[mapping["name"]]) else None
                if not name:
                    continue
                    
                raw_domain = str(row[mapping["domain"]]).strip() if "domain" in mapping and pd.notna(row[mapping["domain"]]) else None
                city = str(row[mapping["city"]]).strip() if "city" in mapping and pd.notna(row[mapping["city"]]) else None
                state = str(row[mapping["state"]]).strip() if "state" in mapping and pd.notna(row[mapping["state"]]) else "FL"
                
                # Normalize
                norm_domain = normalize_domain(raw_domain) if raw_domain else None
                dedupe_key = generate_dedupe_key(raw_domain, name, city)
                
                if not dedupe_key or dedupe_key == "||":
                    continue

                # Prepare record
                org_data = {
                    "id": uuid.uuid4(),
                    "name": name,
                    "domain": raw_domain,
                    "normalized_domain": norm_domain,
                    "city": city,
                    "state": state,
                    "status": "INGESTED",
                    "discovery_source": "csv_import",
                    "dedupe_key": dedupe_key,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }

                # Insert with On Conflict Do Nothing (deduplication)
                stmt = insert(Organization).values(org_data).on_conflict_do_nothing(
                    index_elements=['dedupe_key']
                )
                result = db.execute(stmt)
                
                if result.rowcount > 0:
                    summary["inserted"] += 1
                else:
                    summary["duplicates"] += 1
                    
            except Exception as e:
                logger.error(f"Error processing row: {e}")
                summary["errors"] += 1
                
        db.commit()
        db.close()
        
    except Exception as e:
        logger.exception(f"Failed to process file {filepath}: {e}")
        summary["errors"] = summary["total"] # Assume all failed if file read fails

    return summary
