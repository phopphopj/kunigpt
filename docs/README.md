# KuniGPT local edition

Kuzushi 1 uses Qwen2.5-1.5B-Instruct in MLC format with WebLLM. It runs locally in a WebGPU-capable browser. No inference API key or subscription is required. Model weights are downloaded from the model provider and chat history is stored in localStorage on each device. This is an experimental prototype, not a safety-reviewed production assistant.

Publish this branch using GitHub Pages from `/docs`, or serve the docs directory with an HTTPS development server (localhost also works). The engine needs a supported GPU and significant memory. First-run downloads and real generation must be tested on a compatible device.
