# KuniGPT

Kuzushi 1 is an experimental, browser-based AI assistant powered by Qwen2.5-1.5B-Instruct via WebLLM. Model weights download to a WebGPU-capable browser; chat generation uses the device rather than a paid API. History is stored locally. The production site is hosted on Vercel; the browser-engine branch holds the GitHub Pages edition.

## Development

```sh
npm install
npm run dev
```

The current model and interface are under `public/`. No API credentials or paid inference services are required.
