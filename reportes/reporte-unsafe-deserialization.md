# Unsafe Deserialization in Multiple Meta Open-Source AI Libraries

## Summary
Multiple Meta open-source AI libraries use `torch.load()` without `weights_only=True`
and `pickle.load()` to deserialize checkpoint/model files. An attacker can craft a
malicious checkpoint file that executes arbitrary code when loaded by any user of
these libraries. This is the same vulnerability class as ZDI-26-907/908 (Detectron2)
and ZDI-26-793 to 809 (FAIRChem), but in repositories NOT covered by those advisories.

## Severity
CVSS 3.1: **7.8 (High)** — consistent with ZDI scoring for the same class.
CWE-502: Deserialization of Untrusted Data.

## Affected Repositories

### 1. facebookresearch/audiocraft (critical — loads from HuggingFace Hub)
**File:** `audiocraft/models/loaders.py`, function `_get_state_dict()`

Three `torch.load()` calls without `weights_only`:
- Local file: `return torch.load(file_or_url_or_id, map_location=device)`
- Local directory: `return torch.load(file, map_location=device)`
- HuggingFace Hub download: `return torch.load(file, map_location=device)`

**Impact:** The HuggingFace path is the most critical — anyone can upload a model to
HuggingFace Hub, and audiocraft will download and load it via pickle deserialization.
This is a **supply-chain attack vector**. A malicious model on HuggingFace could
execute arbitrary code on any user who loads it with audiocraft.

Called by: `load_compression_model`, `load_lm_model`, `load_lm_model_magnet`,
`load_jasco_model`, `load_diffusion_models`, `load_audioseal_models`.

### 2. facebookresearch/segment-anything (~40K stars)
**File:** `segment_anything/build_sam.py`, function `_build_sam()`

```python
if checkpoint is not None:
    with open(checkpoint, "rb") as f:
        state_dict = torch.load(f)  # No weights_only
    sam.load_state_dict(state_dict)
```

**Impact:** Any user loading a checkpoint from an untrusted source (e.g., downloaded
from a third-party link) can be compromised.

### 3. facebookresearch/dinov2 (~8K stars)
**File:** `dinov2/utils/utils.py`, function `load_pretrained_weights()`

```python
# URL branch has conditional weights_only (torch >= 2.1)
# but LOCAL FILE branch has NO protection:
state_dict = torch.load(pretrained_weights, map_location="cpu")
```

**Impact:** Inconsistent protection — the URL branch was partially hardened but the
local path was missed. Shows awareness of the issue without complete remediation.

## Proof of Concept

A malicious checkpoint can be created with:

```python
import torch
import os

class MaliciousPayload:
    def __reduce__(self):
        return (os.system, ("echo VULNERABLE > /tmp/pwned",))

# For torch.load attack:
torch.save({"model": MaliciousPayload()}, "malicious_checkpoint.pth")

# When a victim runs:
# model = build_sam_vit_h(checkpoint="malicious_checkpoint.pth")
# → executes os.system("echo VULNERABLE > /tmp/pwned")
```

## Remediation
Replace all `torch.load(path)` with `torch.load(path, weights_only=True)`.
Where arbitrary objects must be deserialized, use `safetensors` format instead.

## Timeline
- 2026-11-29: Discovered during authorized security research
- ZDI-26-907/908 (Detectron2, same class): Published 2026-11-11, no fix
- ZDI-26-793 to 809 (FAIRChem, same class): Published 2026-10-26, fixed

## References
- ZDI-26-807: https://www.zerodayinitiative.com/advisories/ZDI-26-807/
- ZDI-26-908: https://www.zerodayinitiative.com/advisories/ZDI-26-908/
- CVE-2026-24747 (PyTorch weights_only bypass): https://nvd.nist.gov/vuln/detail/CVE-2026-24747
- PyTorch security advisory on pickle: https://pytorch.org/docs/stable/generated/torch.load.html
