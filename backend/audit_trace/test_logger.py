# backend/audit_trace/trace_logger.py

import json
from datetime import datetime, timezone
from backend.audit_trace.trace_schema import AuditTrace

def log_audit_trace(audit_trace: AuditTrace, output_file: str = "backend/audit_trace/audit_trace.json"):
    """
    Store the full audit trace in a JSON file.
    
    Parameters:
    - audit_trace: AuditTrace object (from Step 1)
    - output_file: file path to save the JSON
    """
    # Convert AuditTrace object to dictionary
    audit_dict = audit_trace.model_dump()  # Pydantic v2 compatible
    
    # Convert all datetime objects to ISO strings
    def convert_datetime(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"Type {type(obj)} not serializable")
    
    # Add logged_at timestamp
    audit_dict["logged_at"] = datetime.now(timezone.utc).isoformat()
    
    # Write to JSON using default=convert_datetime
    with open(output_file, "w") as f:
        json.dump(audit_dict, f, indent=4, default=convert_datetime)
    
    print(f"✅ Audit trace logged successfully to {output_file}")


def read_audit_trace(file_path: str = "backend/audit_trace/audit_trace.json") -> dict:
    """
    Read a previously stored audit trace.
    
    Returns the JSON as a dictionary.
    """
    try:
        with open(file_path, "r") as f:
            data = json.load(f)
        print(f"✅ Audit trace loaded successfully from {file_path}")
        return data
    except FileNotFoundError:
        print(f"❌ File {file_path} not found.")
        return {}
