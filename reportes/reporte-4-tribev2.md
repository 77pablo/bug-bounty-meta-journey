# Title
Unsafe YAML Deserialization (CWE-502) in facebookresearch/tribev2 — Arbitrary Code Execution via yaml.UnsafeLoader in from_pretrained

# Product
Open Source — https://github.com/facebookresearch/tribev2

# Description
The file `tribev2/demo_utils.py` in facebookresearch/tribev2 uses `yaml.load(f, Loader=yaml.UnsafeLoader)` in the `TribeModel.from_pretrained()` method to load model configuration files. `yaml.UnsafeLoader` allows construction of arbitrary Python objects from YAML tags, enabling code execution via crafted config files.

Notably, the developers correctly secured torch.load with `weights_only=True`, but left the YAML loading path completely unprotected — an inconsistent remediation.

The config file can come from HuggingFace Hub (`hf_hub_download(repo_id, "config.yaml")`), making this a supply-chain attack vector.

# Impact
An attacker can upload a malicious model repository to HuggingFace Hub containing a crafted `config.yaml`. When any user calls `TribeModel.from_pretrained("attacker/malicious-repo")`, the YAML file is downloaded and deserialized with UnsafeLoader, executing arbitrary code on the victim's machine.

# Steps to Reproduce
1. Create a malicious config.yaml: `!!python/object/apply:os.system ["echo VULNERABLE > /tmp/pwned"]`
2. Place it in a local checkpoint directory or upload to a HuggingFace Hub repo
3. Load the model: `from tribev2.demo_utils import TribeModel; model = TribeModel.from_pretrained("/path/to/malicious/dir")`
4. Observe that /tmp/pwned is created, confirming arbitrary code execution
5. Note: torch.load in the same function correctly uses weights_only=True, showing awareness of deserialization risks but incomplete fix

# Fix
Replace `yaml.load(f, Loader=yaml.UnsafeLoader)` with `yaml.safe_load(f)`.
