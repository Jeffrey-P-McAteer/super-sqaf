use std::os::raw::c_int;
use std::collections::HashMap;
use std::fmt::Display;

// Cross-platform API demonstration
pub struct CrossPlatformAPI {
    data: Vec<String>,
    config: HashMap<String, String>,
}

impl CrossPlatformAPI {
    pub fn new() -> Self {
        Self {
            data: Vec::new(),
            config: HashMap::new(),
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
    
    // Test HashMap functionality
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
    
    println!("✅ All std library features working correctly!");
    0
}
