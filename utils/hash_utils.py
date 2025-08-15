import hashlib

# List of supported hashing algorithms
SUPPORTED_ALGORITHMS = ["md5", "sha1", "sha256"]

def compute_hash(file_path, algo="sha256"):
    # Validate that the requested algorithm is supported
    if algo not in SUPPORTED_ALGORITHMS:
        return f"Unsupported algorithm: {algo}"

    # Dynamically retrieve the hash constructor from hashlib
    hash_func = getattr(hashlib, algo)()

    try:
        # Open the file in binary mode and read in chunks to avoid memory issues
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        # Return the final hexadecimal digest
        return hash_func.hexdigest()
    except Exception as e:
        # Handle file access or read errors
        return f"Error computing hash: {e}"

def compute_all_hashes(file_path):
    # Compute all supported hashes and return them in a dictionary
    results = {}
    for algo in SUPPORTED_ALGORITHMS:
        results[algo.upper()] = compute_hash(file_path, algo)
    return results
