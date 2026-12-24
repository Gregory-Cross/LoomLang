//! The values of a recorded run and their names (EDITION.md E3-c).

use super::Observer;
use crate::document::{Content, Entry, Start};
use crate::nat::Nat;
use crate::output::{Members, Out};
use std::io::{self, Write};
use std::rc::Rc;

/// A value is known by its place: first the pool, then the built-in empty tuple and none, then what
/// the run forms, in the order of the Commits. Nothing leaves the list, because the line of a
/// formation is far longer than its value.
pub struct Values<'a, 't> {
    pool: &'a [Entry<'t>],
    more: Vec<Content<'t>>,
    /// The empty tuple that a comparison gives in its order case.
    pub empty: usize,
    /// The none that a wrong kind gives, an index outside its tuple, and an analysis without a case
    /// of its choice.
    pub none: usize,
}

impl<'a, 't> Values<'a, 't> {
    pub fn new(start: &'a Start<'t>) -> Values<'a, 't> {
        let pool = &start.pool;
        // An equal entry of the pool stands in for a built-in constant if a root reaches it.
        let rooted = start.reached(start.roots().chain(start.reserved.iter().copied()));
        let entry = |equal: &dyn Fn(&Content) -> bool| {
            (0..pool.len()).find(|entry| rooted[*entry] && equal(&pool[*entry].content))
        };
        let is_empty = |content: &Content| matches!(content, Content::Tuple(f) if f.is_empty());
        let is_none = |content: &Content| match content {
            Content::Case { choice: "option", number: Nat::Small(0), payload, .. } => {
                is_empty(&pool[*payload].content)
            }
            _ => false,
        };
        let empty = entry(&is_empty).unwrap_or(pool.len());
        let none = Content::Case {
            choice: "option",
            count: Nat::Small(2),
            number: Nat::ZERO,
            payload: empty,
        };
        Values {
            pool,
            more: vec![Content::Tuple(vec![]), none],
            empty,
            none: entry(&is_none).unwrap_or(pool.len() + 1),
        }
    }

    /// Adds what the next Commit forms.
    pub fn form(&mut self, content: Content<'t>) -> usize {
        self.more.push(content);
        self.pool.len() + self.more.len() - 1
    }

    pub fn content(&self, value: usize) -> &Content<'t> {
        match self.pool.get(value) {
            Some(entry) => &entry.content,
            None => &self.more[value - self.pool.len()],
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
        let (kind, which) = match self.pool.get(value) {
            Some(_) if self.is_zero(value) => ("canonical", Out::Text("natural-zero")),
            Some(entry) => return Out::Text(entry.label),
            None => match value - self.pool.len() {
                0 => ("builtin", Out::Text("empty-tuple")),
                1 => ("builtin", Out::Text("none")),
                i => ("formed", Out::Number((i - 1).into())),
            },
        };
        Out::List(vec![Out::Text(kind), which])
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

    pub fn header(&self, value: usize) -> Members<'t> {
        let mut header = self.tag(value);
        header.push(("kind", Out::Text(self.kind(value))));
        if let Content::Tuple(fields) = self.content(value) {
            header.push(("arity", Out::Number(fields.len().into())));
        }
        header
    }

    pub fn kind(&self, value: usize) -> &'static str {
        match self.content(value) {
            Content::Natural(_) => "natural",
            Content::Tuple(_) => "tuple",
            Content::Case { .. } => "case",
        }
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

    /// A value as the last line shows it: a natural as a number, all else as text.
    pub fn shown(&self, value: usize) -> Out<'_> {
        Out::Lazy(Rc::new(move |out: &mut dyn Write| self.show(value, out)))
    }

    fn show(&self, value: usize, out: &mut dyn Write) -> io::Result<()> {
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

    /// The reads that show a value. An argument of a failure has its position.
    pub fn reads(
        &self,
        value: usize,
        observer: Observer,
        failure_argument: Option<usize>,
    ) -> impl Iterator<Item = Out<'t>> + '_ {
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
            let argument = |argument: usize| ("failure_argument", Out::Number(argument.into()));
            members.extend(failure_argument.map(argument));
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
