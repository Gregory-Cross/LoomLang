//! A count of the bytes in use, so that a run can stop before memory runs out.
//!
//! Rust ends the process when an allocation fails. A run with a large grant can ask for any
//! amount of memory, so the evaluator checks this count at every event and stops by itself.

#![allow(unsafe_code)]

use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};

struct Counting;

#[global_allocator]
static ALLOCATOR: Counting = Counting;

static USED: AtomicUsize = AtomicUsize::new(0);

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
        unsafe { System.alloc(layout) }
    }

    unsafe fn dealloc(&self, block: *mut u8, layout: Layout) {
        change(0, size(layout.size()));
        unsafe { System.dealloc(block, layout) }
    }

    unsafe fn realloc(&self, block: *mut u8, layout: Layout, bytes: usize) -> *mut u8 {
        change(size(bytes), size(layout.size()));
        unsafe { System.realloc(block, layout, bytes) }
    }
}
