use std::os::raw::c_int;

fn main() {
    println!("Hello, world!");
}

// C-compatible entry point for cosmopolitan
#[no_mangle]
pub extern "C" fn main_rust() -> c_int {
    main();
    0
}