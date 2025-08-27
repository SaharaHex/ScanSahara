import requests

# Replace with your actual VirusTotal API key
API_KEY = ""
BASE_URL = "https://www.virustotal.com/api/v3/files"

def query_hash(file_hash):
    """
    Query VirusTotal for a given file hash.
    Returns a dictionary with scan results or an error message.
    """

    headers = {
        "x-apikey": API_KEY
    }

    url = f"{BASE_URL}/{file_hash}"

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return parse_results(data)
        elif response.status_code == 404:
            return {"error": "Hash not found in VirusTotal database."}
        else:
            return {"error": f"Unexpected response: {response.status_code}"}
    except Exception as e:
        return {"error": f"Request failed: {e}"}

def parse_results(data):
    """
    Extracts relevant scan results from the VirusTotal response.
    """

    try:
        attributes = data.get("data", {}).get("attributes", {})
        if not attributes:
            raise ValueError("Missing 'attributes' in response")

        stats = attributes.get("last_analysis_stats", {})
        results = attributes.get("last_analysis_results", {})

        detections = {
            engine: result["category"]
            for engine, result in results.items()
            if result["category"] != "undetected"
        }

        return {
            "scan_date": attributes.get("last_analysis_date"),
            "total_engines": sum(stats.values()),
            "malicious": stats.get("malicious", 0),
            "suspicious": stats.get("suspicious", 0),
            "harmless": stats.get("harmless", 0),
            "detections": detections
        }
    except Exception as e:
        return {"error": f"Failed to parse results: {e}"}
