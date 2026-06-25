# llama.cpp Remote Connectivity

The project supports llama.cpp through `llama-server` OpenAI-compatible endpoints.

## Local

Current detected local server:

- Host: `0.0.0.0`
- Port: `8080`
- Health: `http://127.0.0.1:8080/health`
- Models: `http://127.0.0.1:8080/v1/models`

Set:

```bash
TEXT2SQL_LLAMA_BASE_URL=http://127.0.0.1:8080/v1
TEXT2SQL_LLAMA_MODEL=qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf
```

## Remote VPS/VM via Tailscale

1. Install Tailscale on the remote backend host.
2. Join the same tailnet as the local workstation.
3. Keep local `llama-server` bound to `0.0.0.0:8080`.
4. Configure the remote backend:

```bash
TEXT2SQL_LLAMA_BASE_URL=http://justin-computer:8080/v1
```

Fallback IP:

```bash
TEXT2SQL_LLAMA_BASE_URL=http://100.111.87.28:8080/v1
```

Do not expose llama.cpp directly to the public internet. Use Tailscale private routing or a protected tunnel.
