# Title
Path Traversal via Unsafe tarfile.extractall (CWE-22 / CVE-2007-4559) in facebookresearch/sam3 — Arbitrary File Write via User-Controllable Archive URL

# Product
Open Source — https://github.com/facebookresearch/sam3 (~12.4K stars)

# Description
The file `scripts/eval/silver/download_inaturalist.py` in facebookresearch/sam3 (Segment Anything 3) uses `tarfile.extractall()` without path validation or the `filter='data'` safety parameter. The archive URL is user-controllable via the `--archive-url` command-line argument.

**Vulnerable code** in `extract_archive()`:

```python
def extract_archive(archive_path, dest_dir):
    print(f"Extracting {archive_path} to {dest_dir}...")
    with tarfile.open(archive_path, "r:gz") as tar:
        tar.extractall(path=dest_dir)
    print("Extraction complete.")
```

**Attack vector:** The `--archive-url` argument allows specifying any URL as the archive source. The archive is downloaded via `subprocess.run(["wget", "-O", str(archive_path), url])` with:
- No checksum or signature verification
- No hash pinning
- No tar member path validation
- No `filter='data'` parameter

If the file already exists locally (e.g., from a previous partial download), it is extracted without re-downloading — meaning a locally placed malicious tar is also extracted without validation.

**Additional issue:** The `copy_images()` function uses `src = Path(untar_dir) / rel_path` where `rel_path` comes from a JSON file, with no path containment check. An absolute path in the JSON would override the base directory.

# Impact
sam3 (Segment Anything 3) is Meta's latest flagship computer vision model with 12K+ stars. Researchers and developers routinely run dataset preparation scripts. A malicious tar archive containing path traversal entries (`../../../.bashrc`, `../../../.ssh/authorized_keys`) writes files outside the intended extraction directory.

Attack scenarios:
1. Attacker provides a malicious URL via `--archive-url` (e.g., in a tutorial, notebook, or script)
2. Attacker replaces a locally cached archive file before extraction
3. MITM on the download connection (wget with no certificate pinning)

This enables arbitrary file overwrite, leading to code execution via `.bashrc`, `.profile`, cron jobs, or Python packages.

# Steps to Reproduce
1. Create a malicious tar.gz:
```python
import tarfile, io
with tarfile.open("malicious.tar.gz", "w:gz") as tar:
    info = tarfile.TarInfo(name="../../../../../../tmp/pwned")
    data = b"SAM3 PATH TRAVERSAL"
    info.size = len(data)
    tar.addfile(info, io.BytesIO(data))
```
2. Host on HTTP server: `python -m http.server 8000`
3. Run: `python scripts/eval/silver/download_inaturalist.py --archive-url http://localhost:8000/malicious.tar.gz --raw_images_folder ./test`
4. Observe `/tmp/pwned` created outside extraction directory

# Fix
Add `filter='data'` parameter (Python >= 3.12):
```python
tar.extractall(path=dest_dir, filter='data')
```

Or validate paths for older Python:
```python
for member in tar.getmembers():
    member_path = os.path.realpath(os.path.join(dest_dir, member.name))
    if not member_path.startswith(os.path.realpath(str(dest_dir))):
        raise ValueError(f"Path traversal detected: {member.name}")
tar.extractall(path=dest_dir)
```

Also add checksum verification for downloaded archives.

# References
- CVE-2007-4559: Python tarfile path traversal
- CWE-22: Improper Limitation of a Pathname to a Restricted Directory
- Note: facebookresearch/fairchem and facebookresearch/boxer correctly use `filter="data"` — inconsistent remediation across Meta repos
