//! The lines of a record. They are kept until the record is whole.

use super::{missing, Missing, Observer};
use crate::document::Start;
use crate::output::{Members, Out};
use std::io::{self, Write};

/// How many bytes a record may have.
const LONGEST: usize = 1 << 30;

pub struct Lines<'a, 't> {
    start: &'a Start<'t>,
    pub observer: Observer,
    bytes: Vec<u8>,
}

impl<'a, 't> Lines<'a, 't> {
    pub fn new(start: &'a Start<'t>, observer: Observer) -> Lines<'a, 't> {
        Lines { start, observer, bytes: Vec::new() }
    }

    pub fn add(&mut self, kind: &'static str, members: Members) -> Result<(), Missing> {
        let mut line = vec![
            ("batch", Out::Text(self.start.batch)),
            ("start", Out::Text(self.start.name)),
            ("observer", Out::Text(self.observer.name())),
            ("kind", Out::Text(kind)),
        ];
        line.extend(members);
        let mut end = Bounded(&mut self.bytes);
        match Out::Object(line).write(&mut end, &[]).and_then(|()| end.write_all(b"\n")) {
            Ok(()) => Ok(()),
            Err(_) => missing(format!("the record has more than {LONGEST} bytes")),
        }
    }

    pub fn into_bytes(self) -> Vec<u8> {
        self.bytes
    }
}

/// Takes bytes until there are too many. A label can be long, and a line can repeat it often.
struct Bounded<'a>(&'a mut Vec<u8>);

impl Write for Bounded<'_> {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        if bytes.len() > LONGEST - self.0.len() {
            return Err(io::ErrorKind::WriteZero.into());
        }
        self.0.extend_from_slice(bytes);
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}
