# Title
Unsafe YAML Deserialization (CWE-502) in facebookresearch/AudioDec — Arbitrary Code Execution via yaml.Loader

# Product
Open Source — https://github.com/facebookresearch/AudioDec

# Description
The file `bin/utils.py` in facebookresearch/AudioDec uses `yaml.load(f, Loader=yaml.Loader)` in the `load_config()` function. `yaml.Loader` is the unrestricted YAML loader that allows construction of arbitrary Python objects, enabling code execution via crafted YAML config files.

Vulnerable code:
```python
def load_config(checkpoint, config_name='config.yml'):
    dirname = os.path.dirname(checkpoint)
    config_path = os.path.join(dirname, config_name)
    with open(config_path) as f:
        config = yaml.load(f, Loader=yaml.Loader)
    return config
```

The config file is loaded from the same directory as the checkpoint, so a malicious checkpoint package (containing both a model file and a crafted config.yml) can execute arbitrary code.

# Impact
A user who downloads and loads a malicious AudioDec checkpoint package can have arbitrary code executed on their machine. The config.yml file is loaded with unrestricted deserialization before any model processing begins.

# Steps to Reproduce
1. Create a malicious config.yml with content: `!!python/object/apply:os.system ["echo VULNERABLE > /tmp/pwned"]`
2. Place it alongside a checkpoint file in a directory
3. Call load_config("/path/to/malicious/checkpoint.pth")
4. Observe that /tmp/pwned is created, confirming arbitrary code execution

# Fix
Replace `yaml.load(f, Loader=yaml.Loader)` with `yaml.safe_load(f)`.
