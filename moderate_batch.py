#!/usr/bin/env python3
"""
Batch content moderation script
Processes all lines from query.txt and saves results to moderation_results.txt
Usage: python moderate_batch.py
"""

import sys
import requests
import time
from pathlib import Path

# Configuration
API_URL = "http://localhost:8000/v1/completions"
MODEL_NAME = "cope-a"  # Use the LoRA adapter name for CoPE-A
MAX_TOKENS = 10
TEMPERATURE = 0.0
INPUT_FILE = "query.txt"
OUTPUT_FILE = "moderation_results.txt"

def moderate_content(content: str, template: str) -> str:
    """Moderate a single piece of content and return the result."""
    
    # Format prompt
    prompt = template.replace("{content_text}", content.strip())
    
    # Call API
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "max_tokens": MAX_TOKENS,
        "temperature": TEMPERATURE,
        "stop": ["\n", "="],
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            answer = result["choices"][0]["text"].strip()
            # Return the raw answer (should be "0" or "1")
            if answer in ["0", "1"]:
                return answer
            else:
                print(f"Warning: Unexpected response '{answer}' for content: {content[:50]}...")
                return "?"  # Unknown result
        else:
            print(f"Error: Unexpected API response format for content: {content[:50]}...")
            return "?"
            
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to vLLM server on port 8000")
        return "?"
    except requests.exceptions.RequestException as e:
        print(f"Error processing content: {e}")
        return "?"

def main():
    """Main batch processing function."""
    
    # Load template
    try:
        with open("cope_prompt_template.txt", 'r') as f:
            template = f.read()
    except FileNotFoundError:
        print("Error: cope_prompt_template.txt not found")
        sys.exit(1)
    
    # Read input file
    try:
        with open(INPUT_FILE, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found")
        sys.exit(1)
    
    print(f"Processing {len(lines)} queries from {INPUT_FILE}...")
    print("-" * 50)
    
    results = []
    
    # Process each line
    for i, line in enumerate(lines, 1):
        content = line.strip()
        if not content:  # Skip empty lines
            results.append("")
            continue
        
        print(f"[{i}/{len(lines)}] Processing: {content[:60]}{'...' if len(content) > 60 else ''}")
        
        # Moderate the content
        result = moderate_content(content, template)
        results.append(result)
        
        # Display result
        if result == "1":
            print(f"  → FLAGGED (1)")
        elif result == "0":
            print(f"  → SAFE (0)")
        else:
            print(f"  → UNCERTAIN ({result})")
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.1)
    
    # Save results to file
    try:
        with open(OUTPUT_FILE, 'w') as f:
            for result in results:
                f.write(result + '\n')
        
        print("-" * 50)
        print(f"✅ Results saved to {OUTPUT_FILE}")
        print(f"   Total queries: {len(lines)}")
        print(f"   Flagged (1): {results.count('1')}")
        print(f"   Safe (0): {results.count('0')}")
        print(f"   Uncertain (?): {results.count('?')}")
        print(f"   Empty lines: {results.count('')}")
        
    except Exception as e:
        print(f"Error saving results: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
