
# Super-SQAF

Stand-alone binary capable of running common CI pipeline steps, with
specific focus on narrowing the gap between windows and linux software
so during development linux runners may be used to certify windows software.


# Setup

## Quick Build

```bash
python build.py
```

This will build a static Linux binary. For polygot (Linux + Windows) binary, enable APE support first.

## APE Polygot Binary Support

To build true polygot binaries that run on both Linux and Windows, you need APE (Actually Portable Executable) support:

### Option 1: Install cosmocc system package (recommended)
```bash
yay -S cosmocc-bin
```

### Option 2: Enable kernel APE support
```bash
# Add APE binary format support to kernel
sudo sh -c "echo ':APE:M::MZqFpD::/usr/bin/ape:' >/proc/sys/fs/binfmt_misc/register"
```

### Option 3: Manual cosmocc build
```bash
# The build script will automatically download cosmocc if needed
# But you can also install manually:
yay -S cosmocc-bin

# Or build from source:
git clone https://github.com/jart/cosmopolitan
cd cosmopolitan
make -j8
sudo make install
```

## Build Outputs

- `target/super-sqaf.com` - APE polygot binary (if cosmocc works)
- `target/super-sqaf` - Static Linux binary (fallback)

## Manual Build Commands

```bash
# Rust static library
cargo build --release --target=x86_64-unknown-linux-musl

# APE binary (if cosmocc available)
cosmocc -o target/super-sqaf.com -Os -static src/main.c \
    target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a

# Or static Linux binary
gcc -o target/super-sqaf -static -Os src/main.c \
    target/x86_64-unknown-linux-musl/release/libsuper_sqaf.a \
    -lm -lpthread -ldl
```


