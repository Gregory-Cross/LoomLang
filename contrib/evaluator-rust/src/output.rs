//! What the evaluator prints, in the edition's byte convention (EDITION.md E3-d): compact UTF-8,
//! members in the byte order of their names, naturals as decimal numerals.

use crate::machine::Pair;
use crate::nat::Nat;
use crate::value::{Tag, Value};
use std::io::{self, Write};

/// The members of an object, in any order.
pub type Members<'a> = Vec<(&'a str, Out<'a>)>;

/// A value to print. The nesting is fixed by the program, except inside `Content`.
#[derive(Clone)]
pub enum Out<'a> {
    Null,
    Truth(bool),
    Text(&'a str),
    Name(String),
    Number(Nat),
    List(Vec<Out<'a>>),
    Object(Members<'a>),
    /// A Loom value: a natural as a number, a tuple or a case as text.
    Content(&'a Value),
    /// JSON that was written before.
    Written(&'a str),
}

/// A pair of the edition: [work, construction].
pub fn pair((work, construction): &Pair) -> Out<'static> {
    Out::List(vec![Out::Number(work.clone()), Out::Number(construction.clone())])
}

impl Out<'_> {
    pub fn write(&self, out: &mut impl Write, tags: &[Tag]) -> io::Result<()> {
        match self {
            Out::Null => out.write_all(b"null"),
            Out::Truth(truth) => write!(out, "{truth}"),
            Out::Text(text) => quote(out, text),
            Out::Name(text) => quote(out, text),
            Out::Number(number) => out.write_all(number.to_decimal().as_bytes()),
            Out::List(items) => {
                out.write_all(b"[")?;
                for (i, item) in items.iter().enumerate() {
                    if i > 0 {
                        out.write_all(b",")?;
                    }
                    item.write(out, tags)?;
                }
                out.write_all(b"]")
            }
            Out::Object(members) => {
                let mut members: Vec<_> = members.iter().collect();
                members.sort_by_key(|(name, _)| *name);
                out.write_all(b"{")?;
                for (i, (name, value)) in members.into_iter().enumerate() {
                    if i > 0 {
                        out.write_all(b",")?;
                    }
                    quote(out, name)?;
                    out.write_all(b":")?;
                    value.write(out, tags)?;
                }
                out.write_all(b"}")
            }
            Out::Written(json) => out.write_all(json.as_bytes()),
            Out::Content(Value::Natural(number)) => out.write_all(number.to_decimal().as_bytes()),
            // The names in it come from strings without quotes, backslashes or control
            // characters, so the text needs no escapes.
            Out::Content(value) => {
                out.write_all(b"\"")?;
                value.write(out, tags)?;
                out.write_all(b"\"")
            }
        }
    }
}

fn quote(out: &mut impl Write, text: &str) -> io::Result<()> {
    write!(out, "\"{}\"", text.replace('\\', "\\\\").replace('"', "\\\""))
}
