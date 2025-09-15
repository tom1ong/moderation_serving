#!/usr/bin/env python3
"""
Single-shot content moderation script
Usage: python moderate_single.py "Your content to moderate here"
"""

import sys
import requests

# Configuration
API_URL = "http://localhost:8000/v1/completions"
MODEL_NAME = "cope-a"  # Use the LoRA adapter name for CoPE-A
MAX_TOKENS = 10
TEMPERATURE = 0.0

def moderate_content(content: str) -> None:
    """Moderate a single piece of content."""
    
    # Load template
    try:
        with open("cope_prompt_template.txt", 'r') as f:
            template = f.read()
    except FileNotFoundError:
        print("Error: cope_prompt_template.txt not found")
        sys.exit(1)
    
    # Format prompt
    prompt = template.replace("{content_text}", content)
    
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
            
            print(f"Content: {content}")
            print(f"Result: {answer}")
            
            if answer == "1":
                print("Status: ⚠️  FLAGGED - Content violates policy")
            elif answer == "0":
                print("Status: ✅ SAFE - Content does not violate policy")
            else:
                print(f"Status: ⚠️  UNCERTAIN - Unexpected response: '{answer}'")
        else:
            print("Error: Unexpected API response format")
            
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to vLLM server on port 8000")
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python moderate_single.py \"Your content to moderate\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    moderate_content(content)
