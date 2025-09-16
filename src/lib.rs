#![no_std]
#![no_main]

extern crate libc;

use core::panic::PanicInfo;

// Panic handler required for no_std
#[panic_handler]
fn panic(_info: &PanicInfo) -> ! {
    loop {}
}

// C-compatible entry point for cosmopolitan
#[no_mangle]
pub extern "C" fn main_rust() -> libc::c_int {
    // Can't use println! in no_std, but we can return success
    0
}
