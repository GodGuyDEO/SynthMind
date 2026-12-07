#!/bin/bash
# Launch SynthMind fleet on chassis-pascal 4x TITAN X Pascal (sm_61 llama-server).
export LD_LIBRARY_PATH=$HOME/llama-sm61/cuda-lib:$HOME/llama-sm61/bin
B=$HOME/llama-sm61/bin/llama-server
M=$HOME/NeuroWeaver/models
CUDA_VISIBLE_DEVICES=0 nohup "$B" -m "$M/granite-4.0-h-tiny-Q4_K_M.gguf" -ngl 99 --parallel 8 -c 32768 --port 8080 --cache-reuse 256 --no-warmup > "$HOME/srv-granite.log" 2>&1 &
CUDA_VISIBLE_DEVICES=1 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf" -ngl 99 --parallel 4 -c 16384 --port 8081 --cache-reuse 256 --no-warmup > "$HOME/srv-9b.log" 2>&1 &
for i in $(seq 1 120); do
  grep -q 'listening on http' "$HOME/srv-granite.log" 2>/dev/null && grep -q 'listening on http' "$HOME/srv-9b.log" 2>/dev/null && break
  sleep 2
done
echo "=== SERVERS READY ==="
grep -h 'listening on http' "$HOME/srv-granite.log" "$HOME/srv-9b.log" 2>/dev/null
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
echo "=== PASCAL FLEET RUN ==="
cd "$HOME/SynthMind" && "$HOME/NeuroWeaver/.venv/bin/python3" scripts/e2c_concurrent_fleet.py 8 1.0
echo "PASCAL_FLEET_COMPLETE"
