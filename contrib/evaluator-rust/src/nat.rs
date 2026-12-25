//! Natural numbers without a size limit.
//!
//! A number below 2^64 is kept inline. A larger one is a shared list of 64-bit limbs, least
//! significant first. Nothing here uses floating point.

use std::cmp::Ordering;
use std::rc::Rc;

#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub enum Nat {
    Small(u64),
    /// At least two limbs. The last one is not zero, so equal numbers have equal limbs.
    Big(Rc<Vec<u64>>),
}

/// How many binary digits x has, with bits(0) = 1.
pub fn bits(x: u64) -> u64 {
    u64::from(64 - x.leading_zeros()).max(1)
}

impl Nat {
    pub const ZERO: Nat = Nat::Small(0);

    fn from_limbs(mut limbs: Vec<u64>) -> Nat {
        while limbs.last() == Some(&0) {
            limbs.pop();
        }
        match limbs[..] {
            [] => Nat::ZERO,
            [x] => Nat::Small(x),
            _ => Nat::Big(Rc::new(limbs)),
        }
    }

    fn limbs(&self) -> &[u64] {
        match self {
            Nat::Small(x) => std::slice::from_ref(x),
            Nat::Big(limbs) => limbs,
        }
    }

    /// The width: how many binary digits this has, with one for zero.
    pub fn bits(&self) -> u64 {
        match self {
            Nat::Small(x) => bits(*x),
            Nat::Big(limbs) => 64 * (limbs.len() as u64 - 1) + bits(limbs[limbs.len() - 1]),
        }
    }

    /// Whether the binary digit at this index is one. The lowest digit has index 0.
    pub fn digit(&self, index: u64) -> bool {
        self.limbs()[(index / 64) as usize] >> (index % 64) & 1 == 1
    }

    /// The binary digits, the highest first.
    pub fn to_binary(&self) -> String {
        (0..self.bits()).rev().map(|index| if self.digit(index) { '1' } else { '0' }).collect()
    }

    pub fn as_u64(&self) -> Option<u64> {
        match self {
            Nat::Small(x) => Some(*x),
            Nat::Big(_) => None,
        }
    }

    pub fn add(&self, other: &Nat) -> Nat {
        if let (Nat::Small(x), Nat::Small(y)) = (self, other) {
            return match x.checked_add(*y) {
                Some(sum) => Nat::Small(sum),
                None => Nat::from_limbs(vec![x.wrapping_add(*y), 1]),
            };
        }
        let (mut long, mut short) = (self.limbs(), other.limbs());
        if long.len() < short.len() {
            (long, short) = (short, long);
        }
        let mut sum = Vec::with_capacity(long.len() + 1);
        sum.extend_from_slice(long);
        let mut carry = false;
        for (i, limb) in sum.iter_mut().enumerate() {
            if i >= short.len() && !carry {
                break;
            }
            let (part, over) = limb.overflowing_add(short.get(i).copied().unwrap_or(0));
            let (part, again) = part.overflowing_add(u64::from(carry));
            *limb = part;
            carry = over || again;
        }
        if carry {
            sum.push(1);
        }
        Nat::from_limbs(sum)
    }

    /// Truncated subtraction: max(self - other, 0).
    pub fn monus(&self, other: &Nat) -> Nat {
        if self <= other {
            return Nat::ZERO;
        }
        if let (Nat::Small(x), Nat::Small(y)) = (self, other) {
            return Nat::Small(x - y);
        }
        let mut difference = self.limbs().to_vec();
        subtract(&mut difference, other.limbs());
        Nat::from_limbs(difference)
    }

    /// Whether self is at least `amount`.
    pub fn covers(&self, amount: u128) -> bool {
        match self {
            Nat::Small(x) => u128::from(*x) >= amount,
            Nat::Big(limbs) => {
                limbs.len() > 2 || u128::from(limbs[0]) | u128::from(limbs[1]) << 64 >= amount
            }
        }
    }

    /// Takes `amount` away. The caller has checked `covers(amount)`.
    pub fn take(&mut self, amount: u128) {
        match self {
            Nat::Small(x) => *x -= amount as u64,
            Nat::Big(limbs) => {
                let limbs = Rc::make_mut(limbs);
                subtract(limbs, &[amount as u64, (amount >> 64) as u64]);
                if limbs.last() == Some(&0) {
                    *self = Nat::from_limbs(std::mem::take(limbs));
                }
            }
        }
    }

    /// The number with these binary digits, least significant first.
    pub fn from_binary(digits: impl Iterator<Item = bool>) -> Nat {
        let mut limbs = Vec::new();
        for (i, digit) in digits.enumerate() {
            if i % 64 == 0 {
                limbs.push(0);
            }
            if let Some(last) = limbs.last_mut() {
                *last |= u64::from(digit) << (i % 64);
            }
        }
        Nat::from_limbs(limbs)
    }

    /// The number written by these ASCII decimal digits.
    pub fn from_decimal(digits: &str) -> Nat {
        if let Ok(x) = digits.parse() {
            return Nat::Small(x);
        }
        let groups: Vec<u64> = digits
            .as_bytes()
            .rchunks(GROUP)
            .map(|group| group.iter().fold(0, |x, digit| x * 10 + u64::from(digit - b'0')))
            .collect();
        Nat::from_limbs(regroup(&rebase::<Binary>(&groups, &[Decimal::BASE]), 60, 64))
    }

    pub fn to_decimal(&self) -> String {
        let limbs = match self {
            Nat::Small(x) => return x.to_string(),
            Nat::Big(limbs) => limbs,
        };
        let base = [Binary::BASE % Decimal::BASE, Binary::BASE / Decimal::BASE];
        let groups = rebase::<Decimal>(&regroup(limbs, 64, 60), &base);
        let mut text = String::with_capacity(groups.len() * GROUP);
        for (i, group) in groups.iter().rev().enumerate() {
            match i {
                0 => text += &group.to_string(),
                _ => text += &format!("{group:0GROUP$}"),
            }
        }
        text
    }

    /// A bound on the length of the decimal numeral: log10(2) < 1234/4096.
    pub fn decimal_length_bound(&self) -> u64 {
        self.bits() / 4096 * 1234 + self.bits() % 4096 * 1234 / 4096 + 1
    }
}

impl From<u128> for Nat {
    fn from(x: u128) -> Nat {
        Nat::from_limbs(vec![x as u64, (x >> 64) as u64])
    }
}

impl From<usize> for Nat {
    fn from(x: usize) -> Nat {
        Nat::Small(x as u64)
    }
}

impl PartialOrd for Nat {
    fn partial_cmp(&self, other: &Nat) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Nat {
    fn cmp(&self, other: &Nat) -> Ordering {
        if let (Nat::Small(x), Nat::Small(y)) = (self, other) {
            return x.cmp(y);
        }
        let (a, b) = (self.limbs(), other.limbs());
        a.len().cmp(&b.len()).then_with(|| a.iter().rev().cmp(b.iter().rev()))
    }
}

/// Takes `small` away from `large` in place, where large >= small.
fn subtract(large: &mut [u64], small: &[u64]) {
    let mut borrow = false;
    for (i, limb) in large.iter_mut().enumerate() {
        if i >= small.len() && !borrow {
            break;
        }
        let (part, under) = limb.overflowing_sub(small.get(i).copied().unwrap_or(0));
        let (part, again) = part.overflowing_sub(u64::from(borrow));
        *limb = part;
        borrow = under || again;
    }
}

// Conversion between binary and decimal. Both directions rewrite a list of digits in another
// base by joining neighbours pairwise, so their cost is that of a few large multiplications.
// The two bases stay at or below 2^60: a sum of 31 products of digits, with its carry, then fits
// in 128 bits.

/// Decimal digits per group.
const GROUP: usize = 18;

trait Base {
    const BASE: u64;
    /// The quotient and the remainder by the base.
    fn split(x: u128) -> (u128, u64);
}

struct Binary;
struct Decimal;

impl Base for Binary {
    const BASE: u64 = 1 << 60;
    fn split(x: u128) -> (u128, u64) {
        (x >> 60, x as u64 & (Self::BASE - 1))
    }
}

impl Base for Decimal {
    const BASE: u64 = 1_000_000_000_000_000_000;
    fn split(x: u128) -> (u128, u64) {
        let base = u128::from(Self::BASE);
        (x / base, (x % base) as u64)
    }
}

/// Rewrites a number from the base `old`, itself written in base B, to base B.
fn rebase<B: Base>(digits: &[u64], old: &[u64]) -> Vec<u64> {
    let mut parts: Vec<Vec<u64>> =
        digits.iter().map(|&x| trimmed(vec![x % B::BASE, x / B::BASE])).collect();
    let mut power = old.to_vec();
    while parts.len() > 1 {
        parts = parts
            .chunks(2)
            .map(|pair| {
                let Some(high) = pair.get(1) else { return pair[0].clone() };
                let mut joined = multiply::<B>(high, &power);
                joined.resize(joined.len().max(pair[0].len()) + 1, 0);
                increase::<B>(&mut joined, &pair[0]);
                trimmed(joined)
            })
            .collect();
        if parts.len() > 1 {
            power = trimmed(multiply::<B>(&power, &power));
        }
    }
    parts.pop().unwrap_or_default()
}

fn trimmed(mut digits: Vec<u64>) -> Vec<u64> {
    while digits.last() == Some(&0) {
        digits.pop();
    }
    digits
}

/// Adds `y` to `x` in place. The sum must fit in the digits of `x`.
fn increase<B: Base>(x: &mut [u64], y: &[u64]) {
    let mut carry = 0;
    for (i, digit) in x.iter_mut().enumerate() {
        if i >= y.len() && carry == 0 {
            break;
        }
        let sum = *digit + y.get(i).copied().unwrap_or(0) + carry;
        carry = u64::from(sum >= B::BASE);
        *digit = sum - carry * B::BASE;
    }
}

/// Takes `y` away from `x` in place, where x >= y.
fn decrease<B: Base>(x: &mut [u64], y: &[u64]) {
    let mut borrow = 0;
    for (i, digit) in x.iter_mut().enumerate() {
        if i >= y.len() && borrow == 0 {
            break;
        }
        let taken = y.get(i).copied().unwrap_or(0) + borrow;
        borrow = u64::from(*digit < taken);
        *digit = *digit + borrow * B::BASE - taken;
    }
}

/// The product, by schoolbook columns when one factor is short and by Karatsuba's rule otherwise.
fn multiply<B: Base>(a: &[u64], b: &[u64]) -> Vec<u64> {
    let (a, b) = if a.len() < b.len() { (b, a) } else { (a, b) };
    if b.is_empty() {
        return Vec::new();
    }
    let mut product = vec![0; a.len() + b.len()];
    if b.len() < 32 {
        let mut carry = 0;
        for (k, digit) in product.iter_mut().enumerate() {
            let first = (k + 1).saturating_sub(b.len());
            for i in first..a.len().min(k + 1) {
                carry += u128::from(a[i]) * u128::from(b[k - i]);
            }
            (carry, *digit) = B::split(carry);
        }
        return product;
    }
    if a.len() >= 2 * b.len() {
        for (i, part) in a.chunks(b.len()).enumerate() {
            let shifted = multiply::<B>(part, b);
            increase::<B>(&mut product[i * b.len()..], &shifted);
        }
        return product;
    }
    let half = a.len().div_ceil(2);
    let (a_low, a_high) = a.split_at(half);
    let (b_low, b_high) = b.split_at(half);
    let low = trimmed(multiply::<B>(a_low, b_low));
    let high = trimmed(multiply::<B>(a_high, b_high));
    let mut middle = multiply::<B>(&sum::<B>(a_low, a_high), &sum::<B>(b_low, b_high));
    decrease::<B>(&mut middle, &low);
    decrease::<B>(&mut middle, &high);
    increase::<B>(&mut product, &low);
    increase::<B>(&mut product[half..], &trimmed(middle));
    increase::<B>(&mut product[2 * half..], &high);
    product
}

fn sum<B: Base>(x: &[u64], y: &[u64]) -> Vec<u64> {
    let mut total = x.to_vec();
    total.resize(x.len().max(y.len()) + 1, 0);
    increase::<B>(&mut total, y);
    trimmed(total)
}

/// Rewrites digits of `old` bits as digits of `new` bits, both at most 64.
fn regroup(digits: &[u64], old: u32, new: u32) -> Vec<u64> {
    let mask = u64::MAX >> (64 - new);
    let mut out = Vec::with_capacity(digits.len() * old as usize / new as usize + 1);
    let (mut held, mut count) = (0u128, 0);
    for &digit in digits {
        held |= u128::from(digit) << count;
        count += old;
        while count >= new {
            out.push(held as u64 & mask);
            held >>= new;
            count -= new;
        }
    }
    if held != 0 {
        out.push(held as u64);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn nat(text: &str) -> Nat {
        Nat::from_decimal(text)
    }

    /// 2^n, from its binary digits.
    fn power(n: usize) -> Nat {
        Nat::from_binary((0..=n).map(|i| i == n))
    }

    #[test]
    fn widths() {
        for (x, bits) in [("0", 1), ("1", 1), ("2", 2), ("7", 3), ("8", 4)] {
            assert_eq!(nat(x).bits(), bits);
        }
        assert_eq!(nat("18446744073709551615").bits(), 64);
        assert_eq!(nat("18446744073709551616").bits(), 65);
        assert_eq!(power(4000).bits(), 4001);
    }

    #[test]
    fn binary_digits() {
        for (x, digits) in [("0", "0"), ("1", "1"), ("6", "110")] {
            assert_eq!(nat(x).to_binary(), digits);
        }
        for n in [1, 63, 64, 65, 128] {
            let ends = power(n).add(&Nat::Small(1));
            assert_eq!(ends.to_binary(), format!("1{}1", "0".repeat(n - 1)));
            assert_eq!(ends.digit(1), n == 1);
        }
    }

    #[test]
    fn carries_and_borrows_cross_limbs() {
        for n in [1, 63, 64, 65, 127, 128, 129, 1000] {
            let below = power(n).monus(&Nat::Small(1));
            assert_eq!(below.bits(), n as u64);
            assert_eq!(below.add(&Nat::Small(1)), power(n));
            assert_eq!(power(n).add(&power(n)), power(n + 1));
            assert_eq!(power(n).monus(&power(n)), Nat::ZERO);
            assert_eq!(below.monus(&power(n)), Nat::ZERO);
            assert!(below < power(n) && power(n) < power(n + 1));
        }
    }

    #[test]
    fn balances() {
        let mut balance = power(128);
        assert!(balance.covers(u128::MAX) && !nat("9").covers(10) && nat("9").covers(9));
        assert!(power(64).covers(1 << 64) && !power(64).covers((1 << 64) + 1));
        balance.take(u128::MAX);
        assert_eq!(balance, Nat::Small(1));
        let mut balance = power(64);
        let kept = balance.clone();
        balance.take(1);
        assert_eq!((balance, kept), (Nat::Small(u64::MAX), power(64)));
    }

    #[test]
    fn decimal_round_trip() {
        assert_eq!(power(128).to_decimal(), "340282366920938463463374607431768211456");
        assert_eq!(nat("340282366920938463463374607431768211456"), power(128));
        // Lengths on both sides of the group size and of the change of multiplication rule.
        for length in [1, 17, 18, 19, 36, 37, 500, 1151, 1152, 1153, 5000, 40001] {
            let mut x = 7u64;
            let digits: String = (0..length)
                .map(|_| {
                    x = x.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
                    char::from(b'1' + (x >> 60) as u8 % 9)
                })
                .collect();
            assert_eq!(nat(&digits).to_decimal(), digits);
            let zeros = format!("1{}", "0".repeat(length));
            assert_eq!(nat(&zeros).to_decimal(), zeros);
            let nines = nat(&"9".repeat(length));
            assert_eq!(nines.add(&Nat::Small(1)), nat(&zeros));
            assert!(nat(&zeros).decimal_length_bound() > length as u64);
        }
    }

    #[test]
    fn conversion_agrees_with_repeated_doubling() {
        // An independent route from binary to decimal, one digit at a time.
        let mut digits = vec![1u8];
        for _ in 0..5000 {
            let mut carry = 0;
            for digit in &mut digits {
                let doubled = *digit * 2 + carry;
                (*digit, carry) = (doubled % 10, doubled / 10);
            }
            if carry > 0 {
                digits.push(carry);
            }
        }
        let text: String = digits.iter().rev().map(|d| char::from(b'0' + d)).collect();
        assert_eq!(power(5000).to_decimal(), text);
        assert_eq!(nat(&text), power(5000));
    }
}
