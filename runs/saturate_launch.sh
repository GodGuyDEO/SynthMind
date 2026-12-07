#!/bin/bash
# Saturate all 4 TITAN X Pascal cards: Granite ideation GPU0(32 slots),
# 9B simulation GPU1(12), 4B debugger-harsh GPU2(16), Granite debugger-lenient
# GPU3(16). Slots sized to 12GB VRAM. Then braid 64 threads with debugger live.
export LD_LIBRARY_PATH=$HOME/llama-sm61/cuda-lib:$HOME/llama-sm61/bin
B=$HOME/llama-sm61/bin/llama-server
M=$HOME/NeuroWeaver/models
pkill -f 'llama-sm61/bin/llama-server' 2>/dev/null; sleep 4
CUDA_VISIBLE_DEVICES=0 nohup "$B" -m "$M/granite-4.0-h-tiny-Q4_K_M.gguf" -ngl 99 --parallel 32 -c 131072 --port 8080 --cache-reuse 256 --no-warmup > "$HOME/sat-g0.log" 2>&1 &
CUDA_VISIBLE_DEVICES=1 nohup "$B" -m "$M/Qwen3.5-9B-Q4_K_M.gguf"        -ngl 99 --parallel 12 -c 49152  --port 8081 --cache-reuse 256 --no-warmup > "$HOME/sat-g1.log" 2>&1 &
CUDA_VISIBLE_DEVICES=2 nohup "$B" -m "$M/Qwen3.5-4B-Q4_K_M.gguf"        -ngl 99 --parallel 16 -c 65536  --port 8082 --cache-reuse 256 --no-warmup > "$HOME/sat-g2.log" 2>&1 &
CUDA_VISIBLE_DEVICES=3 nohup "$B" -m "$M/granite-4.0-h-tiny-Q4_K_M.gguf" -ngl 99 --parallel 16 -c 65536  --port 8083 --cache-reuse 256 --no-warmup > "$HOME/sat-g3.log" 2>&1 &
echo "launching 4 servers, waiting for readiness..."
for i in $(seq 1 150); do
  ok=0
  for p in 0 1 2 3; do grep -q 'listening on http' "$HOME/sat-g$p.log" 2>/dev/null && ok=$((ok+1)); done
  [ "$ok" -eq 4 ] && break
  sleep 2
done
echo "=== READY ($ok/4) ==="
for p in 0 1 2 3; do echo "GPU$p:"; grep -hiE 'listening on http|load time|no kernel|error|failed|out of memory|illegal' "$HOME/sat-g$p.log" 2>/dev/null | tail -2; done
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
echo "=== SATURATION FLEET (64 threads) ==="
cd "$HOME/SynthMind" && "$HOME/NeuroWeaver/.venv/bin/python3" scripts/saturate_fleet.py 64
echo "SATURATION_COMPLETE"
