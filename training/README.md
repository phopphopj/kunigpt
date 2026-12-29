# Kuzushi training experiment

This is a training candidate, not a trained model or a production release. The live Kuzushi 1 weights stay unchanged; live prompting may be improved separately. The candidate uses Qwen/Qwen2.5-1.5B-Instruct (Apache-2.0) with QLoRA adapters. The dataset contains 164 original, illustrative examples and 36 separate held-out prompts; it is intentionally small and not a comprehensive capability or safety dataset. The expanded examples span maths, school science, reasoning, coding, multilingual responses, instruction following, honesty and eight multi-turn conversations. The final assistant reply is the training target in each example.

## GPU run

Use a CUDA-enabled NVIDIA GPU environment with compatible PyTorch already installed, ideally 12 GB or more VRAM. Actual memory use and runtime depend on the GPU. An eligible GPU notebook service or a local computer can be used; free capacity is not guaranteed.

From the repository root:

```sh
pip install -r training/requirements.txt
python training/train.py --output kuzushi-adapter
python training/evaluate.py --adapter kuzushi-adapter --output evaluation.json
```

The new deployment-context cases provide the same context to both base and adapter. Review every held-out answer, not just the simple substring scores. Check identity, honesty, ordinary instruction-following, maths, and safety before any release. Do not train on the held-out prompts or claim a benchmark from this tiny test set.

## Export

```sh
python training/merge.py --adapter kuzushi-adapter --output kuzushi-merged
```

The merged weights still need MLC/WebLLM-compatible quantization, compilation and browser testing. A PEFT adapter or ordinary Hugging Face checkpoint cannot simply be loaded by the existing WebLLM catalog configuration. Consult the current MLC compiler documentation for the selected model architecture. Keep the original model's license and attribution, and document the changes. No cloud API key is required for the training script.

References: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct · https://huggingface.co/docs/peft/en/package_reference/lora · https://huggingface.co/docs/transformers/chat_templating · https://llm.mlc.ai/docs/
