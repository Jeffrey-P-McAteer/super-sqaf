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

# Download cosmopolitan if not available
cosmopolitan_dir = os.path.join('target', 'cosmopolitan')
if not os.path.exists(cosmopolitan_dir):
    print("Downloading cosmopolitan...")
    download_and_extract(
        'https://github.com/jart/cosmopolitan/releases/download/4.0.2/cosmocc-4.0.2.zip',
        cosmopolitan_dir
    )

def setup_ape_support():
    """Set up APE binary format support"""
    ape_path = os.path.join(cosmopolitan_dir, 'bin', 'ape-x86_64.elf')
    
    # Check if APE interpreter is present
    if not os.path.exists(ape_path):
        print(f"APE interpreter not found at {ape_path}")
        return False
    
    # Make sure it's executable
    os.chmod(ape_path, 0o755)
    
    # Check if binfmt_misc is available
    if not os.path.exists('/proc/sys/fs/binfmt_misc'):
        print("binfmt_misc not available - APE binaries cannot be executed directly")
        return False
    
    # Check if APE format is already registered
    ape_entry = '/proc/sys/fs/binfmt_misc/APE'
    if os.path.exists(ape_entry):
        print("APE format already registered")
        return True
    
    # Try to register APE format
    try:
        print("Attempting to register APE binary format...")
        abs_ape_path = os.path.abspath(ape_path)
        register_cmd = f"echo ':APE:M::MZqFpD::{abs_ape_path}:' > /proc/sys/fs/binfmt_misc/register"
        result = subprocess.run(['sudo', 'sh', '-c', register_cmd], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ APE binary format registered successfully")
            return True
        else:
            print(f"Failed to register APE format: {result.stderr}")
            print("Note: This requires sudo privileges. Try running manually:")
            print(f"sudo sh -c \"echo ':APE:M::MZqFpD::{abs_ape_path}:' > /proc/sys/fs/binfmt_misc/register\"")
            return False
    except Exception as e:
        print(f"Failed to register APE format: {e}")
        return False

# Set up APE support
ape_supported = setup_ape_support()

# Make all cosmopolitan binaries executable and create APE wrappers
def fix_cosmopolitan_permissions():
    """Fix permissions for all cosmopolitan binaries and create APE wrappers"""
    bin_dir = os.path.join(cosmopolitan_dir, 'bin')
    if not os.path.exists(bin_dir):
        return
        
    print("Fixing cosmopolitan binary permissions...")
    ape_interpreter = os.path.join(bin_dir, 'ape-x86_64.elf')
    
    for file in os.listdir(bin_dir):
        file_path = os.path.join(bin_dir, file)
        if os.path.isfile(file_path):
            os.chmod(file_path, 0o755)
            
            # For APE binaries that can't execute directly, create shell wrappers
            # Skip if wrapper already exists to avoid recursive wrapping
            if (file.endswith('.ape') or 
                ('gcc' in file or 'g++' in file or 
                file in ['fixupobj', 'apelink', 'pecheck']) and not file.endswith('.ape')) and os.path.exists(ape_interpreter):
                
                if file.endswith('.ape'):
                    wrapper_path = file_path[:-4]  # Remove .ape extension
                    ape_binary = file_path
                else:
                    wrapper_path = file_path + '.wrapper'
                    ape_binary = file_path
                
                # Check if this is an APE binary that needs wrapping
                try:
                    with open(file_path, 'rb') as f:
                        header = f.read(6)
                        if header == b'MZqFpD':  # APE magic
                            if not os.path.exists(wrapper_path):
                                print(f"Creating APE wrapper for {file}")
                                # Backup original if not .ape file
                                if not file.endswith('.ape'):
                                    backup_path = file_path + '.ape'
                                    if not os.path.exists(backup_path):
                                        os.rename(file_path, backup_path)
                                    ape_binary = backup_path
                                    wrapper_path = file_path
                                
                                with open(wrapper_path, 'w') as f:
                                    f.write(f'#!/bin/sh\nexec "{ape_interpreter}" "{ape_binary}" "$@"\n')
                                os.chmod(wrapper_path, 0o755)
                except:
                    pass
    
    # Special case for mktemper - create a wrapper that uses APE interpreter or fallback
    mktemper_path = os.path.join(bin_dir, 'mktemper')
    mktemper_backup = mktemper_path + '.ape'
    
    # If mktemper exists but can't execute, backup and create wrapper
    if os.path.exists(mktemper_path):
        # Test if it can execute
        try:
            result = subprocess.run([mktemper_path, '--help'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode != 0 or 'cannot execute' in result.stderr:
                raise Exception("Cannot execute")
        except:
            print("mktemper cannot execute directly, creating wrapper...")
            # Backup original
            if not os.path.exists(mktemper_backup):
                os.rename(mktemper_path, mktemper_backup)
            
            # Create wrapper
            with open(mktemper_path, 'w') as f:
                f.write('#!/bin/sh\n')
                f.write('# Wrapper for mktemper APE binary\n')
                if os.path.exists(ape_interpreter):
                    f.write(f'exec "{ape_interpreter}" "{mktemper_backup}" "$@"\n')
                else:
                    # Fallback to system mktemp
                    f.write('pattern="$1"\n')
                    f.write('temp_file=$(mktemp "$pattern" 2>/dev/null || echo "${TMPDIR:-/tmp}/temp_$$_$(date +%s).tmp")\n')
                    f.write('echo "$temp_file"\n')
            os.chmod(mktemper_path, 0o755)

fix_cosmopolitan_permissions()

# Also fix permissions in libexec directories
def fix_libexec_permissions():
    """Fix permissions for libexec binaries"""
    libexec_dir = os.path.join(cosmopolitan_dir, 'libexec')
    if not os.path.exists(libexec_dir):
        return
        
    print("Fixing libexec binary permissions...")
    ape_interpreter = os.path.join(cosmopolitan_dir, 'bin', 'ape-x86_64.elf')
    
    # Recursively walk through libexec directory
    for root, dirs, files in os.walk(libexec_dir):
        for file in files:
            file_path = os.path.join(root, file)
            if os.path.isfile(file_path):
                os.chmod(file_path, 0o755)
                
                # Check if this is an APE binary that needs wrapping
                # Skip if already ends with .ape (to avoid recursive wrapping)
                if not file.endswith('.ape'):
                    try:
                        with open(file_path, 'rb') as f:
                            header = f.read(6)
                            if header == b'MZqFpD' and os.path.exists(ape_interpreter):  # APE magic
                                backup_path = file_path + '.ape'
                                if not os.path.exists(backup_path):
                                    print(f"Creating APE wrapper for libexec/{file}")
                                    os.rename(file_path, backup_path)
                                    
                                    with open(file_path, 'w') as f:
                                        f.write(f'#!/bin/sh\nexec "{ape_interpreter}" "{backup_path}" "$@"\n')
                                    os.chmod(file_path, 0o755)
                    except:
                        pass

fix_libexec_permissions()

# Fix x86_64-unknown-cosmo-cc to be a proper symlink to cosmocross
def fix_x86_64_unknown_cosmo_cc():
    """Fix the x86_64-unknown-cosmo-cc to be a proper symlink"""
    cc_path = os.path.join(cosmopolitan_dir, 'bin', 'x86_64-unknown-cosmo-cc')
    cosmocross_path = os.path.join(cosmopolitan_dir, 'bin', 'cosmocross')
    
    if os.path.exists(cc_path) and os.path.exists(cosmocross_path):
        print("Fixing x86_64-unknown-cosmo-cc symlink...")
        # Remove the existing file and create a proper symlink
        os.remove(cc_path)
        os.symlink('cosmocross', cc_path)
        os.chmod(cc_path, 0o755)

fix_x86_64_unknown_cosmo_cc()

# Note: x86_64-only mode doesn't require ARM64 libraries

# Try to build with cosmopolitan for polygot binary, fall back to static gcc
def try_cosmocc_build():
    """Try to build with cosmocc, return True if successful"""
    # Try system cosmocc first
    try:
        print("Trying system cosmocc...")
        result = subprocess.run([
            'cosmocc',
            '-o', os.path.join('target', 'super-sqaf.com'),
            '-Os', '-static',
            'src/main.c',
            'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Built target/super-sqaf.com - APE polygot binary (Linux + Windows)")
            return True
        else:
            print(f"System cosmocc failed with code {result.returncode}")
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
    except FileNotFoundError:
        print("System cosmocc not found")
    
    # Try x86_64-only compiler (no ARM64 required)
    x86_64_cc_path = os.path.join(cosmopolitan_dir, 'bin', 'x86_64-unknown-cosmo-cc')
    if os.path.exists(x86_64_cc_path):
        print(f"Trying x86_64-only cosmopolitan compiler at {x86_64_cc_path}...")
        try:
            result = subprocess.run([
                x86_64_cc_path,
                '-o', os.path.join('target', 'super-sqaf.com'),
                '-Os', '-static',
                'src/main.c',
                'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
            ], capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Built target/super-sqaf.com - APE x86_64-only binary (Linux + Windows + macOS)")
                return True
            else:
                print(f"x86_64-only compiler failed: {result.stderr}")
        except Exception as e:
            print(f"Exception running x86_64-only compiler: {e}")
    
    # Also try using the x86_64-linux-cosmo-gcc directly for APE output  
    x86_64_gcc_path = os.path.join(cosmopolitan_dir, 'bin', 'x86_64-linux-cosmo-gcc')
    if os.path.exists(x86_64_gcc_path):
        print(f"Trying direct x86_64-linux-cosmo-gcc at {x86_64_gcc_path}...")
        try:
            # Use cosmopolitan flags for APE binary generation
            ape_o = os.path.join(cosmopolitan_dir, 'x86_64-linux-cosmo', 'lib', 'ape.o')
            ape_lds = os.path.join(cosmopolitan_dir, 'x86_64-linux-cosmo', 'lib', 'ape.lds')
            include_dir = os.path.join(cosmopolitan_dir, 'include')
            lib_dir = os.path.join(cosmopolitan_dir, 'x86_64-linux-cosmo', 'lib')
            
            result = subprocess.run([
                x86_64_gcc_path,
                '-o', os.path.join('target', 'super-sqaf.com'),
                '-Os', '-static', '-no-pie', '-nostdlib',
                f'-isystem{include_dir}',
                f'-L{lib_dir}',
                f'-Wl,-T,{ape_lds}',
                ape_o,
                'src/main.c',
                'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
                '-lcosmo'
            ], capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Built target/super-sqaf.com - APE x86_64-only binary (Linux + Windows + macOS)")
                return True
            else:
                print(f"Direct x86_64-linux-cosmo-gcc failed: {result.stderr}")
        except Exception as e:
            print(f"Exception running direct x86_64-linux-cosmo-gcc: {e}")
    
    # Try downloaded cosmocc with APE interpreter (fat binary)
    cosmocc_path = os.path.join('target', 'cosmopolitan', 'bin', 'cosmocc')
    ape_path = os.path.join(cosmopolitan_dir, 'bin', 'ape-x86_64.elf')
    
    if os.path.exists(cosmocc_path):
        print(f"Trying downloaded fat binary cosmocc at {cosmocc_path}...")
        
        # Make sure binaries are executable
        os.chmod(cosmocc_path, 0o755)
        if os.path.exists(ape_path):
            os.chmod(ape_path, 0o755)
        
        # Try to run cosmocc directly first
        try:
            result = subprocess.run([
                cosmocc_path,
                '-o', os.path.join('target', 'super-sqaf.com'),
                '-Os', '-static',
                'src/main.c',
                'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
            ], capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Built target/super-sqaf.com - APE fat binary (Linux + Windows + ARM64)")
                return True
            else:
                print(f"Direct fat binary cosmocc failed: {result.stderr}")
        except Exception as e:
            print(f"Exception running direct fat binary cosmocc: {e}")
        
        # If direct execution fails and we have APE interpreter, try with it
        if os.path.exists(ape_path) and not ape_supported:
            print("Trying fat binary cosmocc with APE interpreter...")
            try:
                result = subprocess.run([
                    ape_path, cosmocc_path,
                    '-o', os.path.join('target', 'super-sqaf.com'),
                    '-Os', '-static',
                    'src/main.c',
                    'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
                ], capture_output=True, text=True)
                if result.returncode == 0:
                    print("✓ Built target/super-sqaf.com - APE fat binary (Linux + Windows + ARM64)")
                    return True
                else:
                    print(f"APE-interpreted fat binary cosmocc failed: {result.stderr}")
            except Exception as e:
                print(f"Exception running APE-interpreted fat binary cosmocc: {e}")
    else:
        print(f"Downloaded cosmocc not found at {cosmocc_path}")
    
    return False

# Try cosmopolitan first, fall back to regular static build
if not try_cosmocc_build():
    print("⚠ Cosmopolitan APE build failed, using static GCC fallback...")
    subprocess.run([
        'gcc',
        '-o', os.path.join('target', 'super-sqaf'),
        '-static',
        '-Os',
        'src/main.c',
        'target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a',
        '-lm', '-lpthread', '-ldl',
    ], check=True)
    print("✓ Built target/super-sqaf - static Linux binary")
    print("  Note: For polygot binary (Linux + Windows), enable APE support or use cosmocc")






