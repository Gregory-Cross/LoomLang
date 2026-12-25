//! What the widths of two naturals tell of the width of their sum or difference, before any digit
//! is read (EDITION.md E3-b and E3-h).

use crate::nat::Nat;
use crate::output::{Members, Out};

/// An Add or a Sub of two naturals. Its construction is the width of its result, and its quote does
/// not know that yet.
pub struct Sizing<'a> {
    /// Its row in the table of prices.
    pub row: &'static str,
    /// The names of the operands.
    pub operands: Vec<Out<'a>>,
    pub widths: Range,
    /// The digits read to measure the result.
    pub digit_reads: Out<'a>,
}

impl<'a> Sizing<'a> {
    /// What is known of the construction when there is too little work. `event` are the members that
    /// name the event, and `available` is the construction that is left.
    pub fn evidence(&self, event: &Members<'a>, available: &Nat, profile: &'a str) -> Out<'a> {
        let deficits = self.widths.deficits(available);
        let classification = if deficits.highest == Nat::ZERO {
            "sufficient"
        } else if deficits.lowest > Nat::ZERO {
            "short"
        } else {
            "undetermined"
        };
        let expression = match self.row {
            "add" => "max(0,bits(left+right)-C)",
            _ => "max(0,bits(max(left-right,0))-C)",
        };
        let mut symbolic = event.clone();
        symbolic.extend([
            ("C", Out::Number(available.clone())),
            ("operands", Out::List(self.operands.clone())),
            ("profile", Out::Text(profile)),
            ("price_row", Out::Text(self.row)),
            ("expression", Out::Text(expression)),
        ]);
        Out::Object(vec![
            ("classification", Out::Text(classification)),
            ("minimum", Out::Number(deficits.lowest.clone())),
            ("exact_width", self.widths.only()),
            ("exact_deficit", deficits.only()),
            ("possible_widths", self.widths.to_out()),
            ("deficit_image", deficits.to_out()),
            ("symbolic_deficit", Out::Object(symbolic)),
        ])
    }
}

/// The widths that a result can have, or the deficits that they give.
pub struct Range {
    lowest: Nat,
    highest: Nat,
    /// Whether the record lists the numbers. There are at most two then.
    listed: bool,
}

impl Range {
    fn new(lowest: u64, highest: u64, listed: bool) -> Range {
        Range { lowest: Nat::Small(lowest), highest: Nat::Small(highest), listed }
    }

    /// The widths of the sums of two naturals that have these widths.
    pub fn of_sum(a: u64, b: u64) -> Range {
        let m = a.max(b);
        Range::new(if a == b && a >= 2 { a + 1 } else { m }, m + 1, true)
    }

    /// The widths of the differences of two naturals that have these widths.
    pub fn of_difference(a: u64, b: u64) -> Range {
        if a < b {
            Range::new(1, 1, false)
        } else if a == b {
            Range::new(1, (a - 1).max(1), false)
        } else if a == b + 1 {
            Range::new(1, a, false)
        } else {
            Range::new(a - 1, a, true)
        }
    }

    /// What is missing for each of these widths.
    pub fn deficits(&self, available: &Nat) -> Range {
        let [lowest, highest] = [&self.lowest, &self.highest].map(|width| width.monus(available));
        Range { lowest, highest, listed: self.listed }
    }

    /// The only number, or null if there are more.
    pub fn only(&self) -> Out<'static> {
        if self.lowest == self.highest {
            Out::Number(self.lowest.clone())
        } else {
            Out::Null
        }
    }

    fn to_out(&self) -> Out<'static> {
        let [lowest, highest] = [&self.lowest, &self.highest].map(|end| Out::Number(end.clone()));
        Out::Object(if !self.listed {
            vec![("kind", Out::Text("interval")), ("lower", lowest), ("upper", highest)]
        } else if self.lowest == self.highest {
            vec![("kind", Out::Text("set")), ("members", Out::List(vec![lowest]))]
        } else {
            vec![("kind", Out::Text("set")), ("members", Out::List(vec![lowest, highest]))]
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Every pair of naturals below 64: the width of the result is one of those said to be possible,
    /// and each of these is the width of some result.
    #[test]
    fn possible_widths() {
        let widest = 6;
        for (of, operation) in [
            (Range::of_sum as fn(u64, u64) -> Range, Nat::add as fn(&Nat, &Nat) -> Nat),
            (Range::of_difference, Nat::monus),
        ] {
            for (a, b) in (1..=widest).flat_map(|a| (1..=widest).map(move |b| (a, b))) {
                let naturals =
                    |width: u64| (0..64).map(Nat::Small).filter(move |x| x.bits() == width);
                let mut widths: Vec<u64> = naturals(a)
                    .flat_map(|x| naturals(b).map(move |y| operation(&x, &y).bits()))
                    .collect();
                widths.sort_unstable();
                widths.dedup();
                let Range { lowest, highest, listed } = of(a, b);
                let ends = [lowest, highest].map(|end| end.as_u64().unwrap());
                assert_eq!(widths, (ends[0]..=ends[1]).collect::<Vec<_>>(), "widths {a} and {b}");
                assert!(!listed || widths.len() <= 2, "widths {a} and {b}");
            }
        }
    }
}
