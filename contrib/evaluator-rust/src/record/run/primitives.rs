//! The events of the primitives.

use super::{position, Frame, Run};
use crate::document::{Content, Primitive};
use crate::nat::Nat;
use crate::output::{list, Out};
use crate::prices;
use crate::record::ledger::{number, Event};
use std::io::Write;
use std::rc::Rc;

impl<'t> Run<'_, 't> {
    pub(super) fn add_or_sub(&mut self, frame: &Frame, kind: Primitive) -> (Event<'t>, usize) {
        let is_add = kind == Primitive::Add;
        let Some([x, y]) = self.naturals(frame) else {
            let price = if is_add { "wrong_kind_add_price" } else { "wrong_kind_sub_price" };
            return self.wrong_kind(frame, price);
        };
        let (a, b) = (x.bits(), y.bits());
        let (m, p) = (a.max(b), prices::p(a, b));
        let (names, work, result_width, result) = if is_add {
            let names = ["natural_add_price", "natural-add", "constructed-sum"];
            (names, prices::add(a, b), m + 1, x.add(&y))
        } else {
            let names = ["natural_sub_price", "natural-sub", "constructed-difference"];
            (names, prices::sub(a, b), a, x.monus(&y))
        };
        let [price_name, route, source_kind] = names;
        let price = vec![
            ("left_width", number(a)),
            ("right_width", number(b)),
            ("m", number(m)),
            ("p", number(p)),
            ("T", number(4 * p)),
            ("R", number(result_width)),
            ("work", Out::Number(work.into())),
        ];
        let construction = result.bits();
        let value = self.values.form(Content::Natural(result.clone()));
        let reference = self.values.name(value);
        let payloads = frame.completed.iter().enumerate().map(|(i, operand)| {
            Out::Object(vec![
                ("access", Out::Text("natural-payload")),
                ("phase", Out::Text("Stage")),
                position(i),
                ("reference", self.values.name(operand.value)),
            ])
        });
        let event = Event {
            price: (work, construction),
            source: vec![("operands", self.completed(frame))],
            quote: vec![
                ("operand_headers", self.operand_headers(frame)),
                (price_name, Out::Object(price)),
            ],
            size_reads: Some(self.size_reads(frame, [x, y])),
            stage: vec![
                ("natural", Out::Number(result.clone())),
                ("width", number(construction)),
                ("binary_digits", Out::Name(result.to_binary())),
                ("reference", reference.clone()),
                ("accesses", Out::List(payloads.collect())),
            ],
            primitive: Some(primitive(route, source_kind, reference)),
            ..Event::default()
        };
        (event, value)
    }

    /// An event of two operands that are not both naturals.
    fn wrong_kind(&self, frame: &Frame, price_name: &'static str) -> (Event<'t>, usize) {
        let contributions = [0, 1].map(|i| self.values.contribution(frame.completed[i].value));
        let [left, right] = contributions;
        let price = vec![
            ("route", Out::Text("wrong-kind")),
            ("contributions", Out::List(contributions.map(number).to_vec())),
            ("alpha", number(left + right)),
            ("R", number(0)),
            ("T", number(0)),
            ("gamma", number(1)),
        ];
        let none = self.values.none;
        let reference = self.values.name(none);
        let event = Event {
            price: (prices::wrong_kind(left, right), 0),
            source: vec![("operands", self.completed(frame))],
            quote: vec![
                ("operand_headers", self.operand_headers(frame)),
                (price_name, Out::Object(price)),
            ],
            stage: vec![("construction", number(0)), ("reference", reference.clone())],
            primitive: Some(primitive("wrong-kind", "admitted-none", reference)),
            ..Event::default()
        };
        (event, none)
    }

    /// The two operands, if they are naturals.
    fn naturals(&self, frame: &Frame) -> Option<[Nat; 2]> {
        let natural = |i: usize| match self.values.content(frame.completed[i].value) {
            Content::Natural(natural) => Some(natural.clone()),
            _ => None,
        };
        Some([natural(0)?, natural(1)?])
    }

    fn operand_headers(&self, frame: &Frame) -> Out<'t> {
        let headers = frame.completed.iter().enumerate().map(|(i, operand)| {
            let contribution = number(self.values.contribution(operand.value));
            let kind = self.values.kind(operand.value);
            let mut members = vec![
                ("access", Out::Text("operand-header")),
                ("phase", Out::Text("Quote")),
                position(i),
                ("reference", self.values.name(operand.value)),
                ("contribution", contribution.clone()),
                ("kind", Out::Text(kind)),
            ];
            if kind == "natural" {
                members.push(("width", contribution));
            }
            Out::Object(members)
        });
        Out::List(headers.collect())
    }

    /// The digits that measure a sum or a difference: from the lowest index up, at each index the
    /// left one and then the right one, as far as they exist.
    fn size_reads(&self, frame: &Frame, operands: [Nat; 2]) -> Out<'t> {
        let names = [0, 1].map(|i| self.values.name(frame.completed[i].value));
        let longest = operands[0].bits().max(operands[1].bits());
        Out::Lazy(Rc::new(move |out: &mut dyn Write| {
            let both = |index| [(index, 0), (index, 1)];
            let exists = |(index, i): &(u64, usize)| *index < operands[*i].bits();
            let read = |(index, i): (u64, usize)| {
                Out::Object(vec![
                    position(i),
                    ("index", number(index)),
                    ("digit", number(operands[i].digit(index).into())),
                    ("reference", names[i].clone()),
                ])
            };
            list(out, (0..longest).flat_map(both).filter(exists).map(read))
        }))
    }
}

/// The member `primitive` of a line. It says where the result comes from.
fn primitive<'t>(route: &'static str, kind: &'static str, reference: Out<'t>) -> Out<'t> {
    let source = vec![("kind", Out::Text(kind)), ("reference", reference)];
    Out::Object(vec![
        ("position_check", Out::Text("unreached")),
        ("result_source", Out::Object(source)),
        ("route", Out::Text(route)),
    ])
}
