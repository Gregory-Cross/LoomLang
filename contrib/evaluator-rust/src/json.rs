//! The reader for start documents (PROGRAM-INPUT.md, "The document").
//!
//! It accepts objects, arrays, strings without escape sequences, naturals written as canonical
//! decimal numerals, and null. An object keeps the written order of its members and may not
//! repeat a name. At most 64 arrays and objects may be open at once. The parsed document is one
//! flat list.
//!
//! A refusal names the first byte after which no more text could make the document valid. So the
//! bytes are judged strictly in their order, also inside a character, the word null and a name.

use crate::nat::Nat;
use std::collections::HashSet;
use std::ops::Range;

type Bytes = Range<usize>;

/// How many arrays and objects may be open at once. Empty ones count too.
const MOST_OPEN: usize = 64;

#[derive(Debug, PartialEq)]
pub struct ReadError {
    /// How many bytes come before the refused one, or all of them when more were needed.
    pub byte: usize,
    /// The JSON Pointer of the value that was being read, or had just been read.
    pub pointer: String,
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
        Reader::new(bytes).document()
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
struct Open<'t> {
    object: bool,
    /// Its own name, when it is a member of an object.
    name: Option<Bytes>,
    /// Where its children start in `Reader::pending`.
    first: usize,
    /// The names of its members so far.
    names: HashSet<&'t str>,
}

struct Reader<'t> {
    bytes: &'t [u8],
    /// The bytes before the first ones that are no character.
    text: &'t str,
    at: usize,
    nodes: Vec<Shape>,
    children: Vec<Child>,
    /// The open containers, innermost last.
    open: Vec<Open<'t>>,
    /// The finished children of the open containers, innermost last.
    pending: Vec<Child>,
    /// The name of the child that is being read or has just been read. A list has none, and an
    /// object has none before the closing quote.
    name: Option<Bytes>,
}

impl<'t> Reader<'t> {
    fn new(bytes: &'t [u8]) -> Reader<'t> {
        let text = bytes.utf8_chunks().next().map_or("", |chunk| chunk.valid());
        let (nodes, children, open, pending) = Default::default();
        Reader { bytes, text, at: 0, nodes, children, open, pending, name: None }
    }

    fn document(mut self) -> Result<Document<'t>, ReadError> {
        loop {
            // A value starts here.
            let mut shape = match self.peek() {
                Some(opener @ (b'{' | b'[')) => {
                    if self.open.len() == MOST_OPEN {
                        return self.fail("more than 64 arrays and objects are open");
                    }
                    self.at += 1;
                    self.open.push(Open {
                        object: opener == b'{',
                        name: self.name.take(),
                        first: self.pending.len(),
                        names: HashSet::new(),
                    });
                    if !self.at_closing() {
                        self.name_child()?;
                        continue;
                    }
                    self.close()
                }
                Some(b'"') => Shape::Text(self.string()?),
                Some(b'0'..=b'9') => Shape::Number(self.numeral()),
                Some(b'n') => self.null()?,
                _ => return self.fail("a value was expected"),
            };
            // It has ended. Close the containers that end with it.
            loop {
                self.nodes.push(shape);
                if self.open.is_empty() {
                    if self.peek().is_some() {
                        return self.fail("text after the end of the document");
                    }
                    let Reader { text, nodes, children, .. } = self;
                    return Ok(Document { text, nodes, children });
                }
                let more = self.peek() == Some(b',');
                if !more && !self.at_closing() {
                    return self.fail("a comma or a closing bracket was expected");
                }
                let name = self.name.take().unwrap_or_default();
                self.pending.push(Child { name, node: self.nodes.len() - 1 });
                if more {
                    self.at += 1;
                    self.name_child()?;
                    break;
                }
                shape = self.close();
            }
        }
    }

    fn fail<T>(&self, what: &'static str) -> Result<T, ReadError> {
        Err(ReadError { byte: self.at, pointer: self.pointer(), what })
    }

    /// The JSON Pointer of the child that is being read or has just been read. While an object
    /// waits for the name of a member, it is the pointer of that object.
    fn pointer(&self) -> String {
        // The next step inside each open container: a name, or the number of children before it.
        let inner = self.open.iter().skip(1).map(|inner| (&inner.name, inner.first));
        let steps = inner.chain([(&self.name, self.pending.len())]);
        let mut pointer = String::new();
        for (container, (name, count)) in self.open.iter().zip(steps) {
            if let Some(name) = name {
                let name = self.text[name.clone()].replace('~', "~0").replace('/', "~1");
                pointer += &format!("/{name}");
            } else if !container.object {
                pointer += &format!("/{}", count - container.first);
            }
        }
        pointer
    }

    /// The next byte that is not white space.
    fn peek(&mut self) -> Option<u8> {
        while let Some(b' ' | b'\t' | b'\n' | b'\r') = self.bytes.get(self.at) {
            self.at += 1;
        }
        self.bytes.get(self.at).copied()
    }

    /// Whether the innermost container closes here.
    fn at_closing(&mut self) -> bool {
        let object = self.open.last().is_some_and(|container| container.object);
        self.peek() == Some(if object { b'}' } else { b']' })
    }

    /// Closes the innermost container and gives its shape.
    fn close(&mut self) -> Shape {
        let container = self.open.pop().expect("a bracket closes an open container");
        self.at += 1;
        self.name = container.name;
        let start = self.children.len();
        self.children.extend(self.pending.drain(container.first..));
        let range = start..self.children.len();
        if container.object {
            Shape::Object(range)
        } else {
            Shape::List(range)
        }
    }

    /// In an object, reads the name of the next member and its colon. In a list, nothing.
    fn name_child(&mut self) -> Result<(), ReadError> {
        if !self.open.last().is_some_and(|container| container.object) {
            return Ok(());
        }
        if self.peek() != Some(b'"') {
            return self.fail("a member name was expected");
        }
        let name = self.string()?;
        self.name = Some(name.clone());
        if !self.open.last_mut().is_some_and(|object| object.names.insert(&self.text[name])) {
            self.at -= 1;
            return self.fail("an object repeats a member name");
        }
        if self.peek() != Some(b':') {
            return self.fail("a colon was expected");
        }
        self.at += 1;
        Ok(())
    }

    /// The bytes between the quotes.
    fn string(&mut self) -> Result<Bytes, ReadError> {
        self.at += 1;
        let start = self.at;
        loop {
            match self.text.as_bytes().get(self.at) {
                Some(b'"') => break,
                Some(b'\\') => return self.fail("a string has an escape sequence"),
                Some(0..=0x1f) => return self.fail("a string has a control character"),
                Some(_) => self.at += 1,
                None if self.at == self.bytes.len() => return self.fail("a string does not end"),
                None => {
                    self.at += character_start(&self.bytes[self.at..]);
                    return self.fail("a string has bytes that are no character");
                }
            }
        }
        self.at += 1;
        Ok(start..self.at - 1)
    }

    fn null(&mut self) -> Result<Shape, ReadError> {
        for letter in b"null" {
            if self.bytes.get(self.at) != Some(letter) {
                return self.fail("the word null was expected");
            }
            self.at += 1;
        }
        Ok(Shape::Null)
    }

    /// A canonical numeral. In 01 the numeral is 0, and the next byte is then not allowed.
    fn numeral(&mut self) -> Bytes {
        let start = self.at;
        self.at += 1;
        if self.bytes[start] != b'0' {
            while let Some(b'0'..=b'9') = self.bytes.get(self.at) {
                self.at += 1;
            }
        }
        start..self.at
    }
}

/// These bytes do not start with a whole character. Gives how many of them could still start one.
fn character_start(bytes: &[u8]) -> usize {
    let first = bytes.utf8_chunks().next().map_or(&[][..], |chunk| chunk.invalid());
    // The chunk has the wrong byte itself only if that byte is the first.
    if matches!(first, [0xc2..=0xf4, ..]) {
        first.len()
    } else {
        0
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The byte and the pointer of a refusal.
    fn fault(text: &[u8]) -> Option<(usize, String)> {
        Document::read(text).err().map(|error| (error.byte, error.pointer))
    }

    /// Checks texts in which the sign ^ marks the byte that has to be refused.
    fn check(marked: &[(&[u8], &str)]) {
        for (text, pointer) in marked {
            let byte = text.iter().position(|byte| *byte == b'^').unwrap();
            let text = [&text[..byte], &text[byte + 1..]].concat();
            let wanted = Some((byte, pointer.to_string()));
            assert_eq!(fault(&text), wanted, "{}", String::from_utf8_lossy(&text));
        }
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
        check(&[
            (b"^", ""),
            (b"^x", ""),
            (b"[1,^]", "/1"),
            (b"[1^", "/0"),
            (b"[1^}", "/0"),
            (b"[^true]", "/0"),
            (b"[^-1]", "/0"),
            (b"[0^1]", "/0"),
            (b"[1^.5]", "/0"),
            (b"[1^e3]", "/0"),
            (b"[nul^x]", "/0"),
            (b"[nu^", "/0"),
            (b"[1]^2", ""),
            (b"[\"a^\\n\"]", "/0"),
            (b"[\"a^\x01\"]", "/0"),
            (b"[\"a^", "/0"),
            (b"^\xef\xbb\xbf[]", ""),
        ]);
        // The same name may stand in two objects.
        assert_eq!(fault(b"{\"a\":{\"a\":1},\"b\":{\"a\":1}}"), None);
    }

    #[test]
    fn names_the_place_of_a_refusal() {
        check(&[
            // Before the closing quote of a name it is the object, and from there on the member.
            (b"{\"a\":1,\"b\":{\"c^\x01\":1}}", "/b"),
            (b"{\"a\":1,\"b\":{^1:1}}", "/b"),
            (b"{\"a\":1,\"b\":{\"c\"^}}", "/b/c"),
            (b"{\"a\":1,\"b\":{\"c\":^}}", "/b/c"),
            (b"{\"a\":[5,{\"b\":1,\"c\":2,\"b^\":3}]}", "/a/1/b"),
            // After a value it is that value, and after a comma the next one.
            (b"[0,{\"a\":[],\"b\":[1,[2]^:", "/1/b/1"),
            (b"[0,{\"a\":[],\"b\":[1,[2],^:", "/1/b/2"),
            (b"[0,{\"a\":[],\"b\":[1,[2]],^:", "/1"),
            (b"{\"a/b~1\":{\"\":^x", "/a~1b~01/"),
        ]);
    }

    #[test]
    fn refuses_the_byte_that_spoils_a_character() {
        check(&[
            (b"[\"^\xff\"]", "/0"),
            (b"[\"^\x80\"]", "/0"),
            (b"[\"^\xc1\xbf\"]", "/0"),
            (b"[\"\xc3^\"]", "/0"),
            (b"[\"\xe0^\x9f\xbf\"]", "/0"),
            (b"[\"\xed^\xa0\x80\"]", "/0"),
            (b"[\"\xe2\x9f^\xe2\"]", "/0"),
            (b"[\"\xf0^\x8f\xbf\xbf\"]", "/0"),
            (b"[\"\xf0\x9f\x98^\"]", "/0"),
            (b"[\"\xf4^\x90\x80\x80\"]", "/0"),
            (b"[\"^\xf5\x80\"]", "/0"),
            (b"[\"\xe2\x9f^", "/0"),
            // An earlier fault comes first, and outside a string no such byte is allowed.
            (b"[1 ^1,\"\xff\"]", "/0"),
            (b"[^\xc3\xa9]", "/0"),
            (b"[]^\xff", ""),
        ]);
    }

    #[test]
    fn sixty_four_containers_may_be_open() {
        for (open, close, empty, step) in [("[", "]", "[]", "/0"), ("{\"a\":", "}", "{}", "/a")] {
            let around = |levels, inside: &str| {
                (open.repeat(levels) + inside + &close.repeat(levels)).into_bytes()
            };
            // A scalar opens nothing. An empty container opens one, also when it is closed at once.
            assert_eq!(fault(&around(64, "1")), None);
            assert_eq!(fault(&around(63, empty)), None);
            for inside in [empty, "[1]", "[", "{"] {
                let first = Some((64 * open.len(), step.repeat(64)));
                assert_eq!(fault(&around(64, inside)), first, "{open} {inside}");
            }
        }
        // Closed containers no longer count.
        let many = "[".repeat(63) + &"[],".repeat(100) + "[]" + &"]".repeat(63);
        assert_eq!(fault(many.as_bytes()), None);
    }
}
