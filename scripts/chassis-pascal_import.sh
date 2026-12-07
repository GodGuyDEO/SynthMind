#!/bin/bash
# Import SynthMind GGUFs into ollama on chassis-pascal (Pascal sm_61, cuda_v12 runner
# verified 100% GPU). ollama's /v1/chat/completions is OpenAI-compatible with
# LlamaServerBackend (model name passed via extra_body). No sm_61 llama.cpp
# build needed — ollama JITs to Pascal.
set -e
M=~/NeuroWeaver/models
mk() { printf 'FROM %s\n' "$1" > /tmp/sm-modelfile; ollama create "$2" -f /tmp/sm-modelfile; }
mk "$M/granite-4.0-h-tiny-Q4_K_M.gguf" sm-ideation
mk "$M/Qwen3.5-9B-Q4_K_M.gguf"        sm-simulation
mk "$M/Qwen3.5-4B-Q4_K_M.gguf"        sm-debugger-harsh
mk "$M/LFM3-1.7B-Q4_K_M.gguf"         sm-ideation-cheap
echo "IMPORTED:"; ollama list | grep sm-
