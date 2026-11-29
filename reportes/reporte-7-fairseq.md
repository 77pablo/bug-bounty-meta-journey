# Title
Unsafe Deserialization (CWE-502) in facebookresearch/fairseq — Arbitrary Code Execution via Explicit weights_only=False in torch.load

# Product
Open Source — https://github.com/facebookresearch/fairseq (~32K stars, 6.6K forks)

# Description
The file `fairseq/checkpoint_utils.py` in facebookresearch/fairseq contains **two** instances of `torch.load()` with `weights_only=False` **explicitly set**, deliberately disabling PyTorch's deserialization safety mechanism.

**Occurrence 1** — `load_checkpoint_to_cpu()`:
```python
state = torch.load(f, map_location=torch.device("cpu"), weights_only=False)
```

**Occurrence 2** — `load_ema_from_checkpoint()`:
```python
new_state = torch.load(
    f,
    map_location=(lambda s, _: torch.serialization.default_restore_location(s, "cpu")),
    weights_only=False,
)
```

This is notably worse than simply omitting the parameter: the developers were aware of the `weights_only` parameter but explicitly set it to `False`, bypassing PyTorch's safety check on ALL versions including >= 2.6 where the default is `True`.

`load_checkpoint_to_cpu()` is the central checkpoint loading function used throughout the fairseq framework for loading all model weights, optimizer states, and training configurations.

Same vulnerability class as ZDI-26-907/908 (Detectron2) and ZDI-26-793 to 809 (FAIRChem), rated CVSS 7.8.

**Note:** The repository is currently archived, but with 32K+ stars and 6.6K+ forks, the vulnerable code is actively used in thousands of downstream projects and research codebases worldwide.

# Impact
fairseq is one of Meta's most influential NLP/ML frameworks, used extensively in academic research and production systems. A malicious checkpoint file loaded through any fairseq workflow executes arbitrary code on the victim's machine.

The explicit `weights_only=False` means:
1. Even on PyTorch >= 2.6 (which defaults to `weights_only=True`), the safety is bypassed
2. Users cannot protect themselves by upgrading PyTorch — the code actively disables the protection
3. The function is the central loading path for ALL fairseq models

Attack vector: attacker uploads a malicious fairseq checkpoint to HuggingFace Hub, model zoo, or shared research repository. Victim loads it with any fairseq training/inference script.

# Steps to Reproduce
1. Create a malicious checkpoint: `import torch, os; class P: __reduce__=lambda s:(os.system,("echo PWNED>/tmp/pwned",)); torch.save({"model": P()}, "malicious.pt")`
2. Clone: `git clone https://github.com/facebookresearch/fairseq.git`
3. Verify in `fairseq/checkpoint_utils.py`: both torch.load calls have `weights_only=False`
4. Load the malicious checkpoint through fairseq's standard loading path — arbitrary code executes even on PyTorch >= 2.6

# Fix
Replace `weights_only=False` with `weights_only=True` in both occurrences:
```python
state = torch.load(f, map_location=torch.device("cpu"), weights_only=True)
```

# References
- ZDI-26-908 (Detectron2, same class): CVSS 7.8
- CWE-502: Deserialization of Untrusted Data
