//! The values of a recorded run and their names (EDITION.md E3-c).

use super::Observer;
use crate::document::{Content, Entry, Start};
use crate::nat::Nat;
use crate::output::{Members, Out};
use std::io::{self, Write};

/// A value is known by its place: first the pool, then what the run forms, in the order of the
/// Commits. Nothing leaves the list, because the line of a formation is far longer than its value.
pub struct Values<'a, 't> {
    pool: &'a [Entry<'t>],
    formed: Vec<Content<'t>>,
}

impl<'a, 't> Values<'a, 't> {
    pub fn new(start: &'a Start<'t>) -> Values<'a, 't> {
        Values { pool: &start.pool, formed: Vec::new() }
    }

    /// Adds what the next Commit forms.
    pub fn form(&mut self, content: Content<'t>) -> usize {
        self.formed.push(content);
        self.pool.len() + self.formed.len() - 1
    }

    pub fn content(&self, value: usize) -> &Content<'t> {
        match self.pool.get(value) {
            Some(entry) => &entry.content,
            None => &self.formed[value - self.pool.len()],
        }
    }

    pub fn is_zero(&self, value: usize) -> bool {
        matches!(self.content(value), Content::Natural(Nat::Small(0)))
    }

    /// h: the width of a natural, and one for every tuple and every case.
    pub fn contribution(&self, value: usize) -> u64 {
        match self.content(value) {
            Content::Natural(number) => number.bits(),
            Content::Tuple(_) | Content::Case { .. } => 1,
        }
    }

    pub fn name(&self, value: usize) -> Out<'t> {
        match self.pool.get(value) {
            None => {
                let ordinal = value - self.pool.len() + 1;
                Out::List(vec![Out::Text("formed"), Out::Number(ordinal.into())])
            }
            Some(_) if self.is_zero(value) => {
                Out::List(vec![Out::Text("canonical"), Out::Text("natural-zero")])
            }
            Some(entry) => Out::Text(entry.label),
        }
    }

    /// What a Stage says of a new tuple or case.
    pub fn made(&self, value: usize) -> Members<'t> {
        let parts = self.content(value).parts().iter().map(|part| self.name(*part));
        vec![
            ("header", Out::Object(self.header(value))),
            ("slots", Out::List(parts.collect())),
            ("reference", self.name(value)),
        ]
    }

    fn header(&self, value: usize) -> Members<'t> {
        let (kind, arity) = match self.content(value) {
            Content::Natural(_) => ("natural", None),
            Content::Tuple(fields) => ("tuple", Some(("arity", Out::Number(fields.len().into())))),
            Content::Case { .. } => ("case", None),
        };
        let mut header = self.tag(value);
        header.push(("kind", Out::Text(kind)));
        header.extend(arity);
        header
    }

    /// What tells a case from others, and nothing for a natural or a tuple.
    pub fn tag(&self, value: usize) -> Members<'t> {
        let Content::Case { choice, count, number, .. } = self.content(value) else {
            return vec![];
        };
        vec![
            ("choice", Out::Text(choice)),
            ("count", Out::Number(count.clone())),
            ("alternative", Out::Number(number.clone())),
        ]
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
