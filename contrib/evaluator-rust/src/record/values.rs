//! The values of a recorded run and their names (EDITION.md E3-c).

use super::Observer;
use crate::document::{Content, Entry, Start};
use crate::nat::Nat;
use crate::output::Out;
use std::io::{self, Write};

/// A value is known by its place in the pool.
pub struct Values<'a, 't> {
    pool: &'a [Entry<'t>],
}

impl<'a, 't> Values<'a, 't> {
    pub fn new(start: &'a Start<'t>) -> Values<'a, 't> {
        Values { pool: &start.pool }
    }

    fn content(&self, value: usize) -> &Content<'t> {
        &self.pool[value].content
    }

    pub fn is_zero(&self, value: usize) -> bool {
        matches!(self.content(value), Content::Natural(Nat::Small(0)))
    }

    pub fn name(&self, value: usize) -> Out<'t> {
        match self.is_zero(value) {
            true => Out::List(vec![Out::Text("canonical"), Out::Text("natural-zero")]),
            false => Out::Text(self.pool[value].label),
        }
    }

    fn walk(&self, value: usize) -> Walk<'_, 't> {
        Walk { values: self, next: Some(value), open: Vec::new() }
    }

    /// Writes a value as the last line shows it: a natural as a number, all else as text.
    pub fn show(&self, value: usize, out: &mut dyn Write) -> io::Result<()> {
        // The names of choices have no quotes, backslashes or control characters.
        let quote = if matches!(self.content(value), Content::Natural(_)) { "" } else { "\"" };
        out.write_all(quote.as_bytes())?;
        for step in self.walk(value) {
            match step {
                Step::Open(value) => match self.content(value) {
                    Content::Natural(number) => out.write_all(number.to_decimal().as_bytes())?,
                    Content::Tuple(_) => out.write_all("⟨".as_bytes())?,
                    Content::Case { choice, number, .. } => {
                        write!(out, "{choice}.{}(", number.to_decimal())?;
                    }
                },
                Step::Slot { position: 1, .. } => {}
                Step::Slot { .. } => out.write_all(b",")?,
                Step::Close(value) => match self.content(value) {
                    Content::Natural(_) => {}
                    Content::Tuple(_) => out.write_all("⟩".as_bytes())?,
                    Content::Case { .. } => out.write_all(b")")?,
                },
            }
        }
        out.write_all(quote.as_bytes())
    }

    /// The reads that show a value.
    pub fn reads(&self, value: usize, observer: Observer) -> impl Iterator<Item = Out<'t>> + '_ {
        self.walk(value).filter_map(move |step| {
            let (access, value, slot) = match step {
                Step::Open(value) => match self.content(value) {
                    Content::Natural(_) => ("natural-payload", value, vec![]),
                    _ => ("construction-header", value, vec![]),
                },
                Step::Slot { holder, position, part } => {
                    let position = Out::Number(position.into());
                    let slot =
                        vec![("position", position), ("obtained_reference", self.name(part))];
                    ("construction-slot", holder, slot)
                }
                Step::Close(_) => return None,
            };
            let mut members = vec![
                ("access", Out::Text(access)),
                ("phase", Out::Text("Projection")),
                ("observer", Out::Text(observer.name())),
                ("reference", self.name(value)),
            ];
            members.extend(slot);
            Some(Out::Object(members))
        })
    }
}

/// A step of the way through a value.
enum Step {
    Open(usize),
    /// The next slot of an open value. Positions count from one.
    Slot {
        holder: usize,
        position: usize,
        part: usize,
    },
    Close(usize),
}

/// The way through a value and everything in it, a shared part each time.
struct Walk<'v, 't> {
    values: &'v Values<'v, 't>,
    /// The value to open now.
    next: Option<usize>,
    /// The open values, the innermost last, each with the number of its slots that are done.
    open: Vec<(usize, usize)>,
}

impl Iterator for Walk<'_, '_> {
    type Item = Step;

    fn next(&mut self) -> Option<Step> {
        if let Some(value) = self.next.take() {
            self.open.push((value, 0));
            return Some(Step::Open(value));
        }
        let (holder, done) = self.open.last_mut()?;
        let holder = *holder;
        let Some(&part) = self.values.content(holder).parts().get(*done) else {
            self.open.pop();
            return Some(Step::Close(holder));
        };
        *done += 1;
        self.next = Some(part);
        Some(Step::Slot { holder, position: *done, part })
    }
}
