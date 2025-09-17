# Solving Random Number Generation Issues with Rust + Cosmopolitan APE Binaries

## Problem Description

When running Rust applications compiled as Cosmopolitan APE binaries on Windows, you may encounter:

```
thread '<unnamed>' panicked at library/std/src/sys/random/linux.rs:126:26:
failed to generate random data
```

This panic occurs when Rust's `std::collections::HashMap` attempts to generate random seeds for hash-based data structures.

## Root Cause Analysis

### Why This Happens

1. **Cross-Platform Abstraction**: Cosmopolitan libc provides POSIX-like APIs across platforms. Rust compiled with cosmopolitan uses Linux code paths even on Windows.

2. **BCrypt Library Failures**: On Windows, `Bcrypt.dll` or `bcryptprimitives.dll` may fail to load, preventing random number generation.

3. **getrandom() Syscall Issues**: Cosmopolitan's `getrandom()` implementation relies on Windows APIs that may not be available in all environments.

### Cosmopolitan's Random Number Generation Fallback Chain

Cosmopolitan libc implements the following fallback sequence:

1. Hardware RDRAND instruction
2. `getrandom()` with `GRND_RANDOM | GRND_NONBLOCK`
3. `getrandom()` with zero flags
4. `ProcessPrng()` (Windows)
5. `sysctl(KERN_ARND)` (BSD/macOS)
6. `/dev/urandom`
7. `getauxval(AT_RANDOM)`
8. RDTSC and getpid() (last resort)

## Practical Solutions

### Solution 1: Use BTreeMap Instead of HashMap (Recommended)

Replace `HashMap` with `BTreeMap` for deterministic behavior without random seeding:

```rust
use std::collections::BTreeMap;

// Instead of HashMap<String, String>
let mut config: BTreeMap<String, String> = BTreeMap::new();
```

**Advantages:**
- No random number generation required
- Deterministic behavior across runs
- Maintains ordering
- Slightly different performance characteristics: O(log n) vs O(1) average

### Solution 2: Use HashMap with Deterministic Hasher

Implement a custom hasher that doesn't require random seeding:

```rust
use std::collections::HashMap;
use std::hash::{BuildHasher, Hasher};

#[derive(Default)]
pub struct DeterministicHasher {
    state: u64,
}

impl Hasher for DeterministicHasher {
    fn write(&mut self, bytes: &[u8]) {
        for &byte in bytes {
            self.state = self.state.wrapping_mul(31).wrapping_add(byte as u64);
        }
    }
    
    fn finish(&self) -> u64 {
        self.state
    }
}

#[derive(Default)]
pub struct DeterministicBuildHasher;

impl BuildHasher for DeterministicBuildHasher {
    type Hasher = DeterministicHasher;
    
    fn build_hasher(&self) -> Self::Hasher {
        DeterministicHasher::default()
    }
}

// Usage
let mut map: HashMap<String, String, DeterministicBuildHasher> = 
    HashMap::with_hasher(DeterministicBuildHasher);
```

**Warning:** This approach is vulnerable to hash collision attacks. Only use in trusted environments.

### Solution 3: Use Vec of Tuples for Small Collections

For small key-value collections, use `Vec<(K, V)>`:

```rust
let config: Vec<(String, String)> = vec![
    ("key1".to_string(), "value1".to_string()),
    ("key2".to_string(), "value2".to_string()),
];

// Helper functions for Vec-based map operations
fn get_value(map: &[(String, String)], key: &str) -> Option<&String> {
    map.iter().find(|(k, _)| k == key).map(|(_, v)| v)
}

fn insert_value(map: &mut Vec<(String, String)>, key: String, value: String) {
    if let Some(pos) = map.iter().position(|(k, _)| k == &key) {
        map[pos] = (key, value);
    } else {
        map.push((key, value));
    }
}
```

### Solution 4: Custom getrandom Implementation

For applications that absolutely need HashMap with random seeding, implement a custom getrandom:

```toml
# Cargo.toml
[dependencies]
getrandom = { version = "0.2", features = ["custom"] }
```

```rust
// custom_random.rs
use getrandom::{register_custom_getrandom, Error};

fn custom_getrandom(dest: &mut [u8]) -> Result<(), Error> {
    // Use a deterministic but non-trivial source
    use std::time::{SystemTime, UNIX_EPOCH};
    
    let seed = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_nanos() as u64;
    
    let mut rng_state = seed;
    for byte in dest.iter_mut() {
        rng_state = rng_state.wrapping_mul(1103515245).wrapping_add(12345);
        *byte = (rng_state >> 24) as u8;
    }
    
    Ok(())
}

register_custom_getrandom!(custom_getrandom);
```

### Solution 5: Compile-Time Configuration

Add conditional compilation flags:

```rust
#[cfg(target_os = "unknown")]  // or cosmopolitan-specific target
use std::collections::BTreeMap as ConfigMap;

#[cfg(not(target_os = "unknown"))]
use std::collections::HashMap as ConfigMap;
```

## Build Configuration

### Cargo.toml Additions

```toml
# For environments where getrandom fails
[dependencies]
getrandom = { version = "0.2", features = ["custom"], optional = true }

[features]
default = []
custom-random = ["getrandom"]
deterministic = []
```

### Environment Variables

Set these environment variables to help debug random number generation issues:

```bash
# Increase cosmopolitan debugging
export COSMO_MODE=DBG

# Use specific cosmopolitan random source
export COSMO_RANDOM=0  # Use RDTSC fallback
```

## Alternative Crates

### indexmap
Preserves insertion order while maintaining HashMap-like performance:

```toml
[dependencies]
indexmap = "2.0"
```

```rust
use indexmap::IndexMap;
let mut map: IndexMap<String, String> = IndexMap::new();
```

### hashbrown
More control over hashing:

```toml
[dependencies]
hashbrown = "0.14"
```

```rust
use hashbrown::HashMap;
// Can be used with custom BuildHasher implementations
```

## Recommendations by Use Case

### Production Applications
- **Primary**: Use `BTreeMap` for configuration and small maps
- **Secondary**: Use `Vec<(K, V)>` for very small collections
- **Avoid**: Custom deterministic hashers (security risk)

### Development/Testing
- Use deterministic approaches for reproducible behavior
- Consider `BTreeMap` or custom hashers with fixed seeds

### Embedded/No-std
- Use `BTreeMap` from the `alloc` crate
- Implement custom collection types if needed

### High-Performance Applications
- Profile BTreeMap vs HashMap performance for your specific use case
- Consider `indexmap` for ordered maps with HashMap-like performance
- Use custom hashers only in controlled environments

## Testing Your Solution

Build and test with cosmopolitan:

```bash
# Build with cosmopolitan
cargo build --release --target=x86_64-unknown-linux-musl
cosmocc -o target/app.com -Os -static src/main.c target/x86_64-unknown-linux-musl/release/libapp.a

# Test on different platforms
./target/app.com  # Linux
./target/app.com  # Windows (if APE format registered)
```

## Conclusion

The most reliable and secure solution is to use `BTreeMap` instead of `HashMap` when building Rust applications for cosmopolitan APE binaries. This approach:

1. ✅ Avoids random number generation entirely
2. ✅ Provides deterministic behavior
3. ✅ Works reliably across all platforms
4. ✅ Maintains reasonable performance (O(log n))
5. ✅ Preserves ordering of elements

For applications that absolutely require HashMap performance characteristics, custom deterministic hashers can be used with proper security considerations.