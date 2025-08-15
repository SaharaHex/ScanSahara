import json
import os
from datetime import datetime

def export_metadata_batch(metadata_list, output_dir, filename_prefix="metadata_batch"):
    # Ensure the output directory exists; create it if necessary
    os.makedirs(output_dir, exist_ok=True)

    # Generate a timestamped filename to avoid overwriting previous exports
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(output_dir, f"{filename_prefix}_{timestamp}.json")

    try:
        # Write the metadata list to a JSON file with pretty formatting
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(metadata_list, f, indent=4)
        return output_path  # Return the full path to the exported file
    except Exception as e:
        # Handle write errors (e.g., permission issues, disk full)
        return f"Error exporting JSON: {e}"
