
# Super-SQAF

Stand-alone binary capable of running common CI pipeline steps, with
specific focus on narrowing the gap between windows and linux software
so during development linux runners may be used to certify windows software.


# Setup

```bash
yay -S cosmocc-bin

RUSTFLAGS='-C target-feature=+crt-static' cargo build --release --target=x86_64-unknown-linux-musl

cosmocc -o target/super-squaf.com \
    -Os -static \
    -fno-pie -no-pie \
    -Wl,--gc-sections \
    -include cosmopolitan.h \
    -fuse-ld=lld \
    ape.o \
    target/x86_64-unknown-linux-musl/release/libsuper_squaf.a \
    -lm -pthread



```


