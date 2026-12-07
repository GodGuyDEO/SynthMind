#!/bin/bash
# Sharded saturation: Granite ideation GPU0(32), 9B simulation GPU1/2/3(12 each).
export LD_LIBRARY_PATH=$HOME/llama-sm61/cuda-lib:$HOME/llama-sm61/bin
B=$HOME/llama-sm61/bin/llama-server
M=$HOME/NeuroWeaver/models
pkill -f 'saturate_fleet' 2>/dev/null
pkill -f 'llama-sm61/bin/llama-server' 2>/dev/null; sleep 4
CUDA_VISIBLE_DEVICES=0 nohup "$B" -m "$M/granite-4.0-h-tiny-Q4_K_M.gguf" -ngl 99 --parallel 32 -c 131072 --port 8080 --cache-reuse 256 --no-warmup > "$HOME/sh-g0.log" 2>&1 &
CUDA_VISIBLE_DEVICES=1 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf" -ngl 99 --parallel 12 -c 49152 --port 8081 --cache-reuse 256 --no-warmup > "$HOME/sh-g1.log" 2>&1 &
CUDA_VISIBLE_DEVICES=2 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf" -ngl 99 --parallel 12 -c 49152 --port 8082 --cache-reuse 256 --no-warmup > "$HOME/sh-g2.log" 2>&1 &
CUDA_VISIBLE_DEVICES=3 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf" -ngl 99 --parallel 12 -c 49152 --port 8083 --cache-reuse 256 --no-warmup > "$HOME/sh-g3.log" 2>&1 &
echo "launching Granite GPU0 + 9B GPU1/2/3..."
for i in $(seq 1 150); do
  ok=0; for p in 0 1 2 3; do grep -q 'listening on http' "$HOME/sh-g$p.log" 2>/dev/null && ok=$((ok+1)); done
  [ "$ok" -eq 4 ] && break; sleep 2
done
echo "=== READY ($ok/4) ==="
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
echo "=== SHARDED SATURATION (64 threads, simulation across 3 GPUs) ==="
cd "$HOME/SynthMind" && "$HOME/NeuroWeaver/.venv/bin/python3" scripts/saturate_sharded.py 64
echo "SHARDED_COMPLETE"
