//! The prices of the events (EDITION.md E3-b). Work comes first, then construction.
//!
//! A width is a number of binary digits held in memory, so it is far below 2^57 and the sums of
//! a few widths here cannot pass 2^64. A sum over a whole tuple is kept in 128 bits.
//!
//! The plain run and the record both ask for prices. With two callers the compiler would leave the
//! three long ones out of the loop of the plain run, which gets slower by that, so they are inlined
//! always.

use crate::nat::bits;
use std::cmp::Ordering;

/// p, the width of the largest count that the arithmetic of a quote needs.
pub fn p(a: u64, b: u64) -> u64 {
    bits(2 * (a + b + 2))
}

/// The work of adding naturals of widths a and b. The construction is the width of the sum.
#[inline(always)]
pub fn add(a: u64, b: u64) -> u128 {
    let m = a.max(b);
    (a + b + (m + 1) + 4 * p(a, b) + 2 * (m + 1)).into()
}

/// The work of the truncated difference. The construction is the width of the difference.
#[inline(always)]
pub fn sub(a: u64, b: u64) -> u128 {
    let m = a.max(b);
    (a + b + a + 4 * p(a, b) + 2 * (m + 1)).into()
}

/// The work of comparing naturals. Equal widths also pay for a scan of both.
#[inline(always)]
pub fn compare(a: u64, b: u64) -> u128 {
    let scan = if a == b { 2 * a } else { 0 };
    (a + b + 3 + 4 * p(a, b) + 1 + scan).into()
}

/// The construction of the case that a comparison gives.
pub const COMPARE_CONSTRUCTION: u64 = 2;

/// Add, sub, compare or get on operands with these contributions and no natural result to make
/// or field to select. The construction is zero.
pub fn wrong_kind(left: u64, right: u64) -> u128 {
    (left + right + 1).into()
}

/// The work of selecting a field at an index of this width. The construction is zero.
pub fn get_inside(index: u64) -> u128 {
    (2 + index).into()
}

/// The length of a tuple of j fields.
pub fn length(j: u64) -> (u128, u64) {
    ((1 + bits(j)).into(), bits(j))
}

/// The work of the length of anything else. The construction is zero.
pub fn length_wrong_kind(subject: u64) -> u128 {
    (subject + 1).into()
}

/// A tuple of j fields whose contributions have the sum s.
pub fn tuple(s: u128, j: u64) -> (u128, u64) {
    (s + u128::from(j) + 1, j + 1)
}

/// A case whose payload has this contribution.
pub fn case(payload: u64) -> (u128, u64) {
    ((payload + 2).into(), 2)
}

/// The number of the order case for a comparison: 0 for less, 1 for equal, 2 for greater.
pub fn order(ordering: Ordering) -> usize {
    match ordering {
        Ordering::Less => 0,
        Ordering::Equal => 1,
        Ordering::Greater => 2,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The selected debits that checks.json of edition 3 predicts for its examples.
    #[test]
    fn prices_of_the_examples() {
        assert_eq!(add(3, 3), 38, "Gap01: 4 + 4");
        assert_eq!(wrong_kind(1, 1), 3, "Gap05: 0 + ⟨⟩");
        assert_eq!(sub(1, 1), 23, "Gap38: 0 - 0");
        assert_eq!(compare(1, 4), 25, "Gap14: 0 and 8");
        assert_eq!(compare(2, 2), 28, "MixA: 2 and 3");
        assert_eq!(get_inside(2), 4, "Gap21: field 2");
        assert_eq!(length(1), (2, 1), "Gap33: a tuple of one field");
        assert_eq!(length_wrong_kind(2), 3, "Gap34: the length of 2");
        assert_eq!(tuple(1, 1), (3, 2), "Gap45: ⟨0⟩");
        assert_eq!(case(1), (3, 2), "G28: a case around a case");
    }
}
