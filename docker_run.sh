# Requires: NVIDIA drivers + nvidia-container-toolkit installed
# Optional: export your HF token if the LoRA/model is gated

docker run --rm --gpus all \
  -p 8000:8000 \
  -e HUGGING_FACE_HUB_TOKEN \
  -e VLLM_ATTENTION_BACKEND=FLASHINFER \
  -v $HOME/.cache/huggingface:/root/.cache/huggingface \
  --name vllm-gemma \
  vllm/vllm-openai:latest \
  --model google/gemma-2-9b \
  --enable-lora \
  --lora-modules cope-a=zentropi-ai/cope-a-9b \
  --max-lora-rank 32 \
  --host 0.0.0.0 \
  --port 8000

