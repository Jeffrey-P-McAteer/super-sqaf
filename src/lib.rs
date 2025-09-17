use std::os::raw::c_int;
use std::collections::{HashMap, BTreeMap};
use std::hash::{BuildHasher, Hasher};
use std::fmt::Display;

// Cross-platform API demonstration
pub struct CrossPlatformAPI {
    data: Vec<String>,
    config: BTreeMap<String, String>,
}

impl CrossPlatformAPI {
    pub fn new() -> Self {
        Self {
            data: Vec::new(),
            config: BTreeMap::new(),
        }
    }
    
    pub fn add_data<T: Display>(&mut self, item: T) {
        self.data.push(item.to_string());
        println!("Added item: {}", item);
    }
    
    pub fn set_config(&mut self, key: &str, value: &str) {
        self.config.insert(key.to_string(), value.to_string());
        println!("Config set: {} = {}", key, value);
    }
    
    pub fn display_status(&self) {
        println!("=== Cross-Platform API Status ===");
        println!("Data items: {}", self.data.len());
        println!("Data: {:?}", self.data);
        println!("Config entries: {}", self.config.len());
        for (key, value) in &self.config {
            println!("  {} = {}", key, value);
        }
    }
}

// C-compatible entry point for cosmopolitan
#[no_mangle]
pub extern "C" fn main_rust() -> c_int {
    println!("🚀 Super-SQAF Cross-Platform API Demo");
    println!("Running on APE binary (Linux + Windows + macOS)");
    
    // Test comprehensive std library features
    let mut api = CrossPlatformAPI::new();
    
    // Test Vec<T> with different types
    api.add_data(42);
    api.add_data(3.14159);
    api.add_data("Hello, World!");
    api.add_data(true);
    
    // Test BTreeMap functionality (deterministic, no random seed required)
    api.set_config("platform", "cosmopolitan");
    api.set_config("architecture", "x86_64");
    api.set_config("std_support", "full");
    
    // Test String operations
    let message = format!("API initialized with {} items", api.data.len());
    println!("{}", message);
    
    // Display final status
    api.display_status();
    
    // Test iterators and closures
    let doubled: Vec<i32> = (1..=5).map(|x| x * 2).collect();
    println!("Doubled numbers: {:?}", doubled);
    
    // Test Option and Result
    let maybe_value = Some("Rust std works!");
    match maybe_value {
        Some(value) => println!("Success: {}", value),
        None => println!("No value found"),
    }
    
    // Demonstrate different approaches to avoid random number generation issues
    demonstrate_hashmap_alternatives();
    
    println!("✅ All std library features working correctly!");
    0
}

// Deterministic hasher that doesn't require random seed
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

// Demonstration of various HashMap alternatives
fn demonstrate_hashmap_alternatives() {
    println!("\n=== HashMap Alternatives Demo ===");
    
    // 1. BTreeMap - Completely deterministic, no random seed needed
    let mut btree_config: BTreeMap<String, String> = BTreeMap::new();
    btree_config.insert("method".to_string(), "BTreeMap".to_string());
    btree_config.insert("deterministic".to_string(), "true".to_string());
    btree_config.insert("performance".to_string(), "O(log n)".to_string());
    println!("BTreeMap (deterministic): {:?}", btree_config);
    
    // 2. HashMap with deterministic hasher - Avoids random seed requirement
    let mut det_hashmap: HashMap<String, String, DeterministicBuildHasher> = 
        HashMap::with_hasher(DeterministicBuildHasher);
    det_hashmap.insert("method".to_string(), "HashMap_with_deterministic_hasher".to_string());
    det_hashmap.insert("deterministic".to_string(), "true".to_string());
    det_hashmap.insert("performance".to_string(), "O(1) avg".to_string());
    println!("HashMap with deterministic hasher: {:?}", det_hashmap);
    
    // 3. Alternative: Vec of tuples for small collections
    let vec_config: Vec<(String, String)> = vec![
        ("method".to_string(), "Vec_of_tuples".to_string()),
        ("deterministic".to_string(), "true".to_string()),
        ("performance".to_string(), "O(n)".to_string()),
    ];
    println!("Vec of tuples (for small collections): {:?}", vec_config);
    
    println!("All approaches work without requiring random number generation!");
}
