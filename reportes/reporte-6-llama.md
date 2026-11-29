# Title
Unsafe Deserialization (CWE-502) in meta-llama/llama and meta-llama/llama3 — Arbitrary Code Execution via torch.load in Llama.build()

# Product
Open Source — https://github.com/meta-llama/llama (~65K stars) and https://github.com/meta-llama/llama3

# Description
Both `meta-llama/llama` and `meta-llama/llama3` use `torch.load()` without `weights_only=True` in their main model loading entry point `Llama.build()`.

Vulnerable code in `llama/generation.py`, method `Llama.build()`:

```python
checkpoint = torch.load(ckpt_path, map_location="cpu")
```

This is the PRIMARY entry point for loading all Llama model checkpoints. No `weights_only` parameter is specified.

Critically, `requirements.txt` in both repos does not pin a PyTorch version — it only specifies `torch` with no version constraint. This means any user installing with `pip install -e .` may get a PyTorch version < 2.6, where `torch.load()` defaults to unrestricted pickle deserialization, allowing arbitrary code execution via crafted checkpoint files.

Even on PyTorch >= 2.6 (which defaults to `weights_only=True`), best practice and Meta's own security posture in other repos (e.g., tribev2) is to EXPLICITLY set `weights_only=True`.

Same vulnerability class as ZDI-26-907/908 (Detectron2) and ZDI-26-793 to 809 (FAIRChem), rated CVSS 7.8.

Fix: `torch.load(ckpt_path, map_location="cpu", weights_only=True)`

# Impact
Llama is the most widely downloaded open-source LLM family in the world. Users routinely download model checkpoints from HuggingFace Hub, third-party mirrors, fine-tuned model repositories, and community-shared weights. A malicious checkpoint file loaded through `Llama.build()` executes arbitrary code on the victim's machine.

The combination of:
1. Unpinned PyTorch dependency (any version accepted)
2. No explicit `weights_only=True` in the most critical loading path
3. Massive global user base

makes this the highest-impact instance of this vulnerability class across all Meta open-source repositories.

# Steps to Reproduce
1. Create a malicious checkpoint: `import torch, os; class P: __reduce__=lambda s:(os.system,("echo PWNED>/tmp/pwned",)); torch.save({"model": P()}, "malicious.pth")`
2. Clone: `git clone https://github.com/meta-llama/llama.git`
3. Verify requirements.txt only specifies unpinned `torch`
4. With PyTorch < 2.6: load the checkpoint through Llama.build() — arbitrary code executes
5. Both meta-llama/llama and meta-llama/llama3 contain the same vulnerable code path

# References
- ZDI-26-908 (Detectron2, same class): CVSS 7.8
- CWE-502: Deserialization of Untrusted Data
