# /// script
# requires-python = ">=3.11"
# dependencies = [
#
# ]
# ///

import os
import sys
import subprocess
import traceback

import io
import tarfile
import zipfile
import gzip
import urllib.request

def download_and_extract(url: str, folder_path: str):
    """
    Download archive from `url` and extract into `folder_path`.
    Supports .zip, .tar, .tar.gz, .tgz, .gz (single file).
    Extraction happens entirely in-memory (no temp files).
    """
    os.makedirs(folder_path, exist_ok=True)

    # Download into memory
    with urllib.request.urlopen(url) as resp:
        data = io.BytesIO(resp.read())

    lower_url = url.lower()

    if lower_url.endswith(".zip"):
        with zipfile.ZipFile(data) as zf:
            zf.extractall(folder_path)

    elif lower_url.endswith((".tar.gz", ".tgz")):
        with tarfile.open(fileobj=data, mode="r:gz") as tf:
            tf.extractall(folder_path)

    elif lower_url.endswith(".tar"):
        with tarfile.open(fileobj=data, mode="r:") as tf:
            tf.extractall(folder_path)

    elif lower_url.endswith(".gz"):
        # treat as single gzipped file
        outname = os.path.join(folder_path, os.path.basename(url[:-3]))
        with gzip.open(data, "rb") as gz, open(outname, "wb") as out_f:
            out_f.write(gz.read())

    else:
        raise ValueError(f"Unsupported archive type for URL: {url}")


# Builds

subprocess.run([
  'cargo', 'build', '--release', '--target=x86_64-unknown-linux-musl'
], check=True)

# subprocess.run([
#   'cargo', 'build', '--release', '--target=x86_64-pc-windows-gnu'
# ], check=True)

print('= = = = = Completed Builds = = = = =')

# Grab a copy of cosmopolitan
cosmopolitan_dir = os.path.join('target', 'cosmopolitan')
if not os.path.exists(cosmopolitan_dir):
  download_and_extract(
    'https://github.com/jart/cosmopolitan/releases/download/4.0.2/cosmocc-4.0.2.zip',
    cosmopolitan_dir
  )

# Allows cosmocc to be run from cli w/o full path
os.environ['PATH'] = os.environ['PATH']+os.pathsep+os.path.join(cosmopolitan_dir, 'bin')

ape_o = os.path.join(cosmopolitan_dir, 'x86_64-linux-cosmo', 'lib', 'ape.o')

subprocess.run([
  'cosmocc',
    '-mno-redbean',
    '-o', os.path.join('target', 'super-squaf.com'),
    '-Os', '-static',
    '-fno-pie', '-no-pie',
    '-Wl,--gc-sections',
    '-include', 'cosmopolitan.h',
    '-fuse-ld=lld',
    ape_o,
    'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
    '-lm', '-pthread',
], check=True)






