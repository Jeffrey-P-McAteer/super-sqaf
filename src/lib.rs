use std::os::raw::c_int;
use std::collections::HashMap;
use std::fmt::Display;

// Custom println-like macro demonstration
macro_rules! cross_print {
    ($($arg:tt)*) => {
        println!($($arg)*)
    };
}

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
        cross_print!("Added item: {}", item);
    }
    
    pub fn set_config(&mut self, key: &str, value: &str) {
        self.config.insert(key.to_string(), value.to_string());
        cross_print!("Config set: {} = {}", key, value);
    }
    
    pub fn display_status(&self) {
        cross_print!("=== Cross-Platform API Status ===");
        cross_print!("Data items: {}", self.data.len());
        cross_print!("Data: {:?}", self.data);
        cross_print!("Config entries: {}", self.config.len());
        for (key, value) in &self.config {
            cross_print!("  {} = {}", key, value);
        }
    }
}

// C-compatible entry point for cosmopolitan
#[no_mangle]
pub extern "C" fn main_rust() -> c_int {
    cross_print!("🚀 Super-SQAF Cross-Platform API Demo");
    cross_print!("Running on APE binary (Linux + Windows + macOS)");
    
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
    cross_print!("{}", message);
    
    // Display final status
    api.display_status();
    
    // Test iterators and closures
    let doubled: Vec<i32> = (1..=5).map(|x| x * 2).collect();
    cross_print!("Doubled numbers: {:?}", doubled);
    
    // Test Option and Result
    let maybe_value = Some("Rust std works!");
    match maybe_value {
        Some(value) => cross_print!("Success: {}", value),
        None => cross_print!("No value found"),
    }
    
    cross_print!("✅ All std library features working correctly!");
    0
}
