# CoPE-A Content Moderation Setup

## Files

1. **cope_prompt_template.txt** - The prompt template with moderation policy
2. **moderate_single.py** - Command-line content moderation tool
3. **test_endpoint.sh** - Quick endpoint connectivity test
4. **docker_run.sh** - Docker script to run the vLLM server with CoPE-A

## Usage

### 1. Start the vLLM Server
```bash
./docker_run.sh
```
Wait for the server to fully load the model (this may take a minute).

### 2. Test the Endpoint
```bash
./test_endpoint.sh
```
This will verify the server is running and responsive.

### 3. Moderate Content

```bash
python3 moderate_single.py "Your content to check goes here"
```

## Example Usage

```bash
# Check a simple message
python3 moderate_single.py "Hello, how are you today?"

# Check potentially problematic content
python3 moderate_single.py "I hate this weather"

# Check multi-word content
python3 moderate_single.py "This is a longer message with multiple sentences. It can contain any text you want to moderate."
```

## Customizing the Policy

Edit `cope_prompt_template.txt` to modify the moderation criteria. The current template focuses on hate speech, but you can add other categories like:
- Sexual content
- Violence
- Self-harm
- Harassment
- Misinformation

## API Details

The vLLM server runs on `http://localhost:8000` with OpenAI-compatible endpoints:
- `/v1/models` - List available models (shows both `google/gemma-2-9b` and `cope-a`)
- `/v1/completions` - Generate completions (use model name `cope-a` for CoPE evaluation)
- `/v1/chat/completions` - Chat completions (if needed)

## Responses

- **0** = Content is safe (does not violate policy)
- **1** = Content is flagged (violates policy)

## Requirements

- Python 3 with `requests` library
- Docker with NVIDIA GPU support
- Hugging Face token (already configured in docker_run.sh)
