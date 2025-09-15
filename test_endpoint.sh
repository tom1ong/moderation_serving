#!/bin/bash
# Quick test script to verify the vLLM endpoint is working

echo "Testing vLLM endpoint..."
echo

# Test if server is running
curl -s http://localhost:8000/v1/models > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "❌ Error: vLLM server is not running on port 8000"
    echo "Please start the server with: ./docker_run.sh"
    exit 1
fi

echo "✅ Server is running"
echo

# Show available models
echo "Available models:"
curl -s http://localhost:8000/v1/models | python3 -m json.tool | grep '"id"' | head -5
echo

# Test content moderation with a simple example
echo "Testing content moderation..."
echo

# Create a test prompt
TEST_CONTENT="This is a test message to check if the model is working correctly."

# Load template and replace content
PROMPT=$(cat cope_prompt_template.txt | sed "s/{content_text}/$TEST_CONTENT/g")

# Create JSON payload
JSON_PAYLOAD=$(cat <<EOF
{
  "model": "cope-a",
  "prompt": "$PROMPT",
  "max_tokens": 10,
  "temperature": 0.0,
  "stop": ["\n", "="]
}
EOF
)

# Make the API call
echo "Test content: \"$TEST_CONTENT\""
echo
echo "API Response:"
curl -s -X POST http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d "$JSON_PAYLOAD" | python3 -m json.tool | grep -A2 '"text"'

echo
echo "✅ Endpoint test complete!"
