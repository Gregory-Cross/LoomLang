//! The lines of a record. They are kept until the record is whole.

use super::{Observer, TooLong};
use crate::document::Start;
use crate::output::{Members, Out};
use std::io::{self, Write};

/// How many bytes a record may have.
pub const LONGEST: usize = 1 << 30;

/// A record in parts, which end anywhere, also inside a line. A full part never moves, so a record
/// needs little more than its own size.
pub type Parts = Vec<Vec<u8>>;

/// How many bytes a full part has. The first can have more.
const PART: usize = 1 << 20;

pub struct Lines<'a, 't> {
    start: &'a Start<'t>,
    pub observer: Observer,
    bytes: Bounded,
}

impl<'a, 't> Lines<'a, 't> {
    pub fn new(start: &'a Start<'t>, observer: Observer) -> Lines<'a, 't> {
        Lines { start, observer, bytes: Bounded { full: vec![], last: vec![], left: LONGEST } }
    }

    pub fn add(&mut self, kind: &'static str, members: Members) -> Result<(), TooLong> {
        let mut line = vec![
            ("batch", Out::Text(self.start.batch)),
            ("start", Out::Text(self.start.name)),
            ("observer", Out::Text(self.observer.name())),
            ("kind", Out::Text(kind)),
        ];
        line.extend(members);
        let end = &mut self.bytes;
        let written = Out::Object(line).write(end, &[]).and_then(|()| end.write_all(b"\n"));
        written.map_err(|_| TooLong)
    }

    pub fn into_parts(self) -> Parts {
        let mut parts = self.bytes.full;
        parts.push(self.bytes.last);
        parts
    }
}

/// Takes bytes until there are too many. A label can be long, and a line can repeat it often.
struct Bounded {
    full: Parts,
    last: Vec<u8>,
    /// How many bytes may still come.
    left: usize,
}

impl Bounded {
    /// Fills the last part and goes on in new ones.
    #[cold]
    fn spread(&mut self, mut bytes: &[u8]) {
        while !bytes.is_empty() {
            if self.last.len() >= PART {
                let next = Vec::with_capacity(PART);
                self.full.push(std::mem::replace(&mut self.last, next));
            }
            let (now, later) = bytes.split_at(bytes.len().min(PART - self.last.len()));
            self.last.extend_from_slice(now);
            bytes = later;
        }
    }
}

impl Write for Bounded {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        if bytes.len() > self.left {
            return Err(io::ErrorKind::WriteZero.into());
        }
        self.left -= bytes.len();
        if bytes.len() <= self.last.capacity() - self.last.len() {
            self.last.extend_from_slice(bytes);
        } else {
            self.spread(bytes);
        }
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}
