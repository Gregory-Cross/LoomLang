//! The reader for start documents (PROGRAM-INPUT.md, "The document").
//!
//! It accepts objects, arrays, strings without escape sequences, naturals written as canonical
//! decimal numerals, and null. An object keeps the written order of its members and may not
//! repeat a name. At most 64 arrays and objects may be open at once. The parsed document is one
//! flat list.

use crate::nat::Nat;
use std::collections::HashSet;
use std::ops::Range;

type Bytes = Range<usize>;

/// How many arrays and objects may be open at once. Empty ones count too.
const MOST_OPEN: usize = 64;

#[derive(Debug, PartialEq)]
pub struct ReadError {
    /// How many bytes come before the fault.
    pub byte: usize,
    pub what: &'static str,
}

enum Shape {
    Null,
    /// The bytes of the numeral.
    Number(Bytes),
    /// The bytes between the quotes.
    Text(Bytes),
    /// The items, as a range of `Document::children`.
    List(Range<usize>),
    /// The members, as a range of `Document::children`.
    Object(Range<usize>),
}

/// An item of a list or a member of an object. An item has an empty name.
struct Child {
    name: Bytes,
    node: usize,
}

pub struct Document<'t> {
    text: &'t str,
    /// Every value, in the order in which the values end. The outermost one is the last.
    nodes: Vec<Shape>,
    children: Vec<Child>,
}

impl<'t> Document<'t> {
    pub fn read(bytes: &'t [u8]) -> Result<Document<'t>, ReadError> {
        match std::str::from_utf8(bytes) {
            Ok(text) => Reader::new(text).document(),
            Err(e) => Err(ReadError { byte: e.valid_up_to(), what: "invalid UTF-8" }),
        }
    }

    pub fn root(&'t self) -> Node<'t> {
        Node { document: self, index: self.nodes.len() - 1 }
    }
}

/// One value of a document.
#[derive(Clone, Copy)]
pub struct Node<'t> {
    document: &'t Document<'t>,
    index: usize,
}

impl<'t> Node<'t> {
    fn shape(self) -> &'t Shape {
        &self.document.nodes[self.index]
    }

    fn children(
        self,
        range: &Range<usize>,
    ) -> impl ExactSizeIterator<Item = (&'t str, Node<'t>)> + 't {
        let document = self.document;
        document.children[range.clone()].iter().map(move |child| {
            (&document.text[child.name.clone()], Node { document, index: child.node })
        })
    }

    pub fn is_null(self) -> bool {
        matches!(self.shape(), Shape::Null)
    }

    pub fn text(self) -> Option<&'t str> {
        match self.shape() {
            Shape::Text(bytes) => Some(&self.document.text[bytes.clone()]),
            _ => None,
        }
    }

    pub fn number(self) -> Option<Nat> {
        match self.shape() {
            Shape::Number(bytes) => Some(Nat::from_decimal(&self.document.text[bytes.clone()])),
            _ => None,
        }
    }

    pub fn list(self) -> Option<impl ExactSizeIterator<Item = Node<'t>> + 't> {
        match self.shape() {
            Shape::List(range) => Some(self.children(range).map(|(_, node)| node)),
            _ => None,
        }
    }

    /// The items of a list of exactly N.
    pub fn items<const N: usize>(self) -> Option<[Node<'t>; N]> {
        let items = self.list()?;
        if items.len() != N {
            return None;
        }
        items.collect::<Vec<_>>().try_into().ok()
    }

    /// The members of an object, in written order.
    pub fn object(self) -> Option<impl ExactSizeIterator<Item = (&'t str, Node<'t>)> + 't> {
        match self.shape() {
            Shape::Object(range) => Some(self.children(range)),
            _ => None,
        }
    }
}

/// A list or an object whose end has not been read.
struct Open {
    object: bool,
    /// Its own name, when it is a member of an object.
    name: Bytes,
    /// Where its children start in `Reader::pending`.
    first: usize,
}

struct Reader<'t> {
    text: &'t str,
    at: usize,
    nodes: Vec<Shape>,
    children: Vec<Child>,
    /// The open containers, innermost last.
    open: Vec<Open>,
    /// The finished children of the open containers, innermost last.
    pending: Vec<Child>,
}

impl<'t> Reader<'t> {
    fn new(text: &'t str) -> Reader<'t> {
        let (nodes, children, open, pending) = Default::default();
        Reader { text, at: 0, nodes, children, open, pending }
    }

    fn document(mut self) -> Result<Document<'t>, ReadError> {
        let mut name = 0..0;
        loop {
            // A value starts here.
            let mut shape = match self.peek() {
                Some(opener @ (b'{' | b'[')) => {
                    if self.open.len() == MOST_OPEN {
                        return self.fail("more than 64 arrays and objects are open");
                    }
                    self.at += 1;
                    let object = opener == b'{';
                    self.open.push(Open { object, name, first: self.pending.len() });
                    if self.peek() == Some(if object { b'}' } else { b']' }) {
                        let empty = self.close()?;
                        name = empty.0;
                        empty.1
                    } else {
                        name = self.name_before_value(object)?;
                        continue;
                    }
                }
                Some(b'"') => Shape::Text(self.string()?),
                Some(b'0'..=b'9') => Shape::Number(self.numeral()),
                Some(b'n') if self.text[self.at..].starts_with("null") => {
                    self.at += 4;
                    Shape::Null
                }
                _ => return self.fail("a value was expected"),
            };
            // It has ended. Close the containers that end with it.
            loop {
                self.nodes.push(shape);
                let node = self.nodes.len() - 1;
                let Some(container) = self.open.last() else {
                    return match self.peek() {
                        None => Ok(Document {
                            text: self.text,
                            nodes: self.nodes,
                            children: self.children,
                        }),
                        Some(_) => self.fail("text after the end of the document"),
                    };
                };
                self.pending.push(Child { name, node });
                let object = container.object;
                match self.peek() {
                    Some(b',') => {
                        self.at += 1;
                        name = self.name_before_value(object)?;
                        break;
                    }
                    Some(b'}') if object => (name, shape) = self.close()?,
                    Some(b']') if !object => (name, shape) = self.close()?,
                    _ => return self.fail("a comma or a closing bracket was expected"),
                }
            }
        }
    }

    fn fail<T>(&self, what: &'static str) -> Result<T, ReadError> {
        Err(ReadError { byte: self.at, what })
    }

    /// The next byte that is not white space.
    fn peek(&mut self) -> Option<u8> {
        let bytes = self.text.as_bytes();
        while let Some(b' ' | b'\t' | b'\n' | b'\r') = bytes.get(self.at) {
            self.at += 1;
        }
        bytes.get(self.at).copied()
    }

    /// Closes the innermost container and gives its own name and its shape.
    fn close(&mut self) -> Result<(Bytes, Shape), ReadError> {
        let Some(container) = self.open.pop() else {
            return self.fail("nothing is open here");
        };
        let start = self.children.len();
        self.children.extend(self.pending.drain(container.first..));
        let range = start..self.children.len();
        if container.object {
            let mut names = HashSet::with_capacity(range.len());
            if !self.children[range.clone()]
                .iter()
                .all(|c| names.insert(&self.text[c.name.clone()]))
            {
                return self.fail("an object repeats a member name");
            }
        }
        self.at += 1;
        let shape = if container.object { Shape::Object(range) } else { Shape::List(range) };
        Ok((container.name, shape))
    }

    /// In an object, the name of the next member and its colon. In a list, nothing.
    fn name_before_value(&mut self, object: bool) -> Result<Bytes, ReadError> {
        if !object {
            return Ok(0..0);
        }
        if self.peek() != Some(b'"') {
            return self.fail("a member name was expected");
        }
        let name = self.string()?;
        if self.peek() != Some(b':') {
            return self.fail("a colon was expected");
        }
        self.at += 1;
        Ok(name)
    }

    fn string(&mut self) -> Result<Bytes, ReadError> {
        let start = self.at + 1;
        self.at = start;
        loop {
            match self.text.as_bytes().get(self.at) {
                Some(b'"') => break,
                Some(b'\\') => return self.fail("a string has an escape sequence"),
                Some(0..=0x1f) => return self.fail("a string has a control character"),
                Some(_) => self.at += 1,
                None => return self.fail("a string does not end"),
            }
        }
        self.at += 1;
        Ok(start..self.at - 1)
    }

    /// A canonical numeral. In 01 the numeral is 0, and the next byte is then not allowed.
    fn numeral(&mut self) -> Bytes {
        let start = self.at;
        let bytes = self.text.as_bytes();
        self.at += 1;
        if bytes[start] != b'0' {
            while let Some(b'0'..=b'9') = bytes.get(self.at) {
                self.at += 1;
            }
        }
        start..self.at
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fault(text: &str) -> Option<(usize, &'static str)> {
        Document::read(text.as_bytes()).err().map(|e| (e.byte, e.what))
    }

    #[test]
    fn keeps_order_and_spelling() {
        let text = " { \"b\" : [ 1 , null , \"é⟨\" ] ,\r\n\t\"a\" : { } , \"\" : [ ] } \n";
        let document = Document::read(text.as_bytes()).unwrap();
        let members: Vec<_> = document.root().object().unwrap().collect();
        assert_eq!(members.iter().map(|m| m.0).collect::<Vec<_>>(), ["b", "a", ""]);
        let [one, null, text] = members[0].1.items().unwrap();
        assert_eq!(one.number(), Some(Nat::Small(1)));
        assert!(null.is_null() && !one.is_null());
        assert_eq!(text.text(), Some("é⟨"));
        assert_eq!(members[1].1.object().unwrap().len(), 0);
        assert_eq!(members[2].1.list().unwrap().len(), 0);
        assert!(members[1].1.list().is_none() && one.text().is_none());
    }

    #[test]
    fn names_belong_to_their_own_level() {
        let text = r#"{"a":{"b":{"c":1},"d":2},"e":3}"#;
        let document = Document::read(text.as_bytes()).unwrap();
        let outer: Vec<_> = document.root().object().unwrap().collect();
        let inner: Vec<_> = outer[0].1.object().unwrap().collect();
        assert_eq!((outer[0].0, outer[1].0), ("a", "e"));
        assert_eq!((inner[0].0, inner[1].0), ("b", "d"));
    }

    #[test]
    fn refuses_what_the_format_leaves_out() {
        for (text, byte) in [
            ("", 0),
            ("[1,]", 3),
            ("[1", 2),
            ("[1}", 2),
            ("{\"a\"}", 4),
            ("{\"a\":1,}", 7),
            ("{1:1}", 1),
            ("[true]", 1),
            ("[-1]", 1),
            ("[01]", 2),
            ("[1.5]", 2),
            ("[1e3]", 2),
            ("[1] 2", 4),
            ("[\"a\\n\"]", 3),
            ("[\"a\u{1}\"]", 3),
            ("[\"a", 3),
            ("\u{feff}[]", 0),
            ("{\"a\":1,\"a\":2}", 12),
        ] {
            assert_eq!(fault(text).map(|f| f.0), Some(byte), "{text:?}");
        }
        assert_eq!(Document::read(b"[\"\xff\"]").err().map(|e| e.byte), Some(2));
        assert_eq!(Document::read(b"[\"\xed\xa0\x80\"]").err().map(|e| e.byte), Some(2));
        // The same name may stand in two objects.
        assert_eq!(fault("{\"a\":{\"a\":1},\"b\":{\"a\":1}}"), None);
    }

    #[test]
    fn sixty_four_containers_may_be_open() {
        for (open, close, empty) in [("[", "]", "[]"), ("{\"a\":", "}", "{}")] {
            let around =
                |levels, inside: &str| open.repeat(levels) + inside + &close.repeat(levels);
            // A scalar opens nothing. An empty container opens one, also when it is closed at once.
            assert_eq!(fault(&around(64, "1")), None);
            assert_eq!(fault(&around(63, empty)), None);
            for inside in [empty, "[1]", "[", "{"] {
                let first = 64 * open.len();
                assert_eq!(fault(&around(64, inside)).map(|f| f.0), Some(first), "{open} {inside}");
            }
        }
        // Closed containers no longer count.
        assert_eq!(fault(&("[".repeat(63) + &"[],".repeat(100) + "[]" + &"]".repeat(63))), None);
    }
}
