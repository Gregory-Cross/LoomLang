//! A count of the bytes in use, so that a run can stop before memory runs out.
//!
//! Rust ends the process when an allocation fails. A run with a large grant can ask for any
//! amount of memory, so the plain run checks this count at every event and stops by itself. The
//! record has no such limit. When an allocation fails there, it ends with exit code 3 and a message.

#![allow(unsafe_code)]

use std::alloc::{GlobalAlloc, Layout, System};
use std::io::{self, Write};
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::Relaxed};

struct Counting;

#[global_allocator]
static ALLOCATOR: Counting = Counting;

static USED: AtomicUsize = AtomicUsize::new(0);

static ENDS: AtomicBool = AtomicBool::new(false);

/// From now on a failed allocation ends the program with a message and exit code 3, not with a
/// signal. This is for a run that writes nothing before it has everything.
pub fn end_when_exhausted() {
    ENDS.store(true, Relaxed);
}

fn found(block: *mut u8) -> *mut u8 {
    if block.is_null() && ENDS.swap(false, Relaxed) {
        let _ = io::stderr().write_all(b"no record: there is not enough memory for it\n");
        std::process::exit(3);
    }
    block
}

/// About how many bytes the program holds now.
pub fn used() -> usize {
    USED.load(Relaxed)
}

/// The size of a block with the usual overhead of an allocator.
fn size(bytes: usize) -> usize {
    bytes.saturating_add(8).max(32).saturating_add(15) & !15
}

// The evaluator has one thread, so loading and storing separately loses nothing. In a program
// with more threads the count would only be less exact.
fn change(taken: usize, given_back: usize) {
    USED.store(USED.load(Relaxed).wrapping_add(taken).wrapping_sub(given_back), Relaxed);
}

// SAFETY: every call goes to the system allocator unchanged. The count is separate from it.
unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        change(size(layout.size()), 0);
        found(unsafe { System.alloc(layout) })
    }

    unsafe fn dealloc(&self, block: *mut u8, layout: Layout) {
        change(0, size(layout.size()));
        unsafe { System.dealloc(block, layout) }
    }

    unsafe fn realloc(&self, block: *mut u8, layout: Layout, bytes: usize) -> *mut u8 {
        change(size(bytes), size(layout.size()));
        found(unsafe { System.realloc(block, layout, bytes) })
    }
}
