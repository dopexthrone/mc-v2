# Ubuntu Hardware Profile

Captured for the Semantic Compiler self-compile target.

## Operating System

- Ubuntu 24.04.3 LTS (`noble`)
- Kernel: `6.17.0-22-generic`
- Architecture: `x86_64`

## CPU

- AMD Ryzen 9 9900X 12-Core Processor
- 12 cores / 24 threads
- AVX2, AVX512, AVX512 BF16, AVX512 VNNI available
- AMD-V virtualization available

## Memory

- 60 GiB RAM
- 8 GiB swap

## GPU

- NVIDIA GeForce RTX 3060
- 12 GiB VRAM
- NVIDIA driver `580.126.09`

## Storage

- NVMe root filesystem
- 1.8 TiB total
- About 1.2 TiB available at capture time

## Local Model Runtime

- Ollama available
- Preferred LLM CPU: `qwen3-coder:30b`
- Smaller local models available under `mother:*`, `qwen3.5:4b`, and `nemotron-3-nano:4b`

## Runtime Implication

This machine can run the semantic compiler as a local Ubuntu user service, use `qwen3-coder:30b`
for high-quality semantic compiles, and use smaller local models for cheap monitoring, routing, or
draft planning tasks.
