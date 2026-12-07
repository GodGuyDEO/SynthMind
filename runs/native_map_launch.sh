#!/bin/bash
# SAFE native-map run: Granite ideation GPU0(16) + 9B simulation GPU1(8).
# GPU2/3 idle. Power/thermal logged by the python monitor to ~/power-monitor.log.
export LD_LIBRARY_PATH=$HOME/llama-sm61/cuda-lib:$HOME/llama-sm61/bin
B=$HOME/llama-sm61/bin/llama-server
M=$HOME/NeuroWeaver/models
pkill -f 'llama-sm61/bin/llama-server' 2>/dev/null; sleep 3
CUDA_VISIBLE_DEVICES=0 nohup "$B" -m "$M/granite-4.0-h-tiny-Q4_K_M.gguf" -ngl 99 --parallel 16 -c 65536 --port 8080 --cache-reuse 256 --no-warmup > "$HOME/nm-g0.log" 2>&1 &
CUDA_VISIBLE_DEVICES=1 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf" -ngl 99 --parallel 8 -c 32768 --port 8081 --cache-reuse 256 --no-warmup > "$HOME/nm-g1.log" 2>&1 &
for i in $(seq 1 120); do
  grep -q 'listening on http' "$HOME/nm-g0.log" 2>/dev/null && grep -q 'listening on http' "$HOME/nm-g1.log" 2>/dev/null && break; sleep 2
done
echo "=== READY ==="; grep -h 'listening on http' "$HOME/nm-g0.log" "$HOME/nm-g1.log" 2>/dev/null
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
echo "=== NATIVE MAP FLEET (24 threads, 2 GPUs) ==="
cd "$HOME/SynthMind" && "$HOME/NeuroWeaver/.venv/bin/python3" scripts/native_map.py 24
echo "NATIVE_MAP_COMPLETE"
