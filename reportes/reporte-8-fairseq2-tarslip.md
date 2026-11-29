# Title
Path Traversal via Unsafe tarfile.extractall (CWE-22 / CVE-2007-4559) in facebookresearch/fairseq2 — Arbitrary File Write via Malicious Model Archive

# Product
Open Source — https://github.com/facebookresearch/fairseq2 (~1.1K stars)

# Description
The file `src/fairseq2/assets/download_manager.py` in facebookresearch/fairseq2 uses `tarfile.extractall()` and `zipfile.extractall()` without path validation or the `filter='data'` safety parameter, allowing a malicious archive to write files to arbitrary locations on the filesystem.

**Vulnerable code** in `_AssetDownloadOperation._ensure_asset_extracted()`:

```python
elif is_tarfile(download_file):
    with TarFile(download_file) as tar_fp:
        tar_fp.extractall(path=asset_dir)
```

And the zip branch:
```python
if download_file.suffix == ".zip":
    with ZipFile(download_file) as zip_fp:
        zip_fp.extractall(path=asset_dir)
```

**Attack vector:** fairseq2's `StandardAssetDownloadManager` accepts **caller-supplied URLs** (any http/https URI). It downloads the archive, determines the filename from the server's `Content-Disposition` header or URL path, and extracts it without:
- Hash or signature verification
- Tar member path validation (no check for `../` or absolute paths)
- The `filter='data'` parameter (added in Python 3.12 for safe extraction)
- Symlink/hardlink validation

This is the **core asset download pipeline** for all fairseq2 models. Any code that loads a model from a URL goes through this path.

# Impact
An attacker who controls a model hosting URL (e.g., a compromised or attacker-controlled model repository) can serve a malicious tar archive containing entries with path traversal sequences like `../../../.bashrc` or `../../../.ssh/authorized_keys`. When fairseq2 downloads and extracts this archive, files are written outside the intended cache directory to arbitrary locations on the filesystem.

This enables:
1. **Arbitrary file overwrite** — replace system configs, scripts, or cron jobs
2. **Code execution** — write to `.bashrc`, `.profile`, cron directories, or Python site-packages
3. **Credential theft** — write SSH authorized_keys to gain remote access

Additionally, the server-controlled filename from the `Content-Disposition` header may also allow path traversal during the download phase itself.

# Steps to Reproduce
1. Create a malicious tar archive with path traversal:
```python
import tarfile, io
with tarfile.open("malicious.tar.gz", "w:gz") as tar:
    info = tarfile.TarInfo(name="../../../../../../tmp/pwned")
    data = b"PATH TRAVERSAL SUCCESSFUL"
    info.size = len(data)
    tar.addfile(info, io.BytesIO(data))
```
2. Host the malicious archive on an HTTP server
3. Use fairseq2 to download a model from the malicious URL
4. Observe that `/tmp/pwned` is created outside the intended extraction directory

# Fix
Add `filter='data'` to the extractall call (Python >= 3.12), or validate member paths before extraction:
```python
with TarFile(download_file) as tar_fp:
    tar_fp.extractall(path=asset_dir, filter='data')
```

For Python < 3.12, validate each member:
```python
import os
for member in tar_fp.getmembers():
    member_path = os.path.realpath(os.path.join(asset_dir, member.name))
    if not member_path.startswith(os.path.realpath(asset_dir)):
        raise ValueError(f"Path traversal detected: {member.name}")
tar_fp.extractall(path=asset_dir)
```

# References
- CVE-2007-4559: Python tarfile path traversal
- CWE-22: Improper Limitation of a Pathname to a Restricted Directory
- Python docs: https://docs.python.org/3/library/tarfile.html#tarfile.TarFile.extractall
- Note: facebookresearch/fairchem correctly uses `filter="data"` — this shows Meta is aware of the fix but missed fairseq2
