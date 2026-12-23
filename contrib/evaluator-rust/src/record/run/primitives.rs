//! The events of the primitives.

use super::{position, Frame, Run};
use crate::document::{Content, Form, Primitive};
use crate::nat::{bits, Nat};
use crate::output::{list, Members, Out};
use crate::prices;
use crate::record::ledger::{number, Check, Event};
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
            size_reads: Some(self.digit_reads(frame, [x, y], 0..m, None)),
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

    pub(super) fn compare(&mut self, frame: &Frame) -> (Event<'t>, usize) {
        let Some([x, y]) = self.naturals(frame) else {
            return self.wrong_kind(frame, "b8_price");
        };
        let (a, b) = (x.bits(), y.bits());
        let (m, p) = (a.max(b), prices::p(a, b));
        let price = vec![
            ("route", Out::Text("natural-compare")),
            ("a", number(a)),
            ("b", number(b)),
            ("m", number(m)),
            ("p", number(p)),
            ("alpha", number(a + b)),
            ("R", number(3)),
            ("T", number(4 * p)),
            ("gamma", number(if a == b { 1 + 2 * m } else { 1 })),
        ];
        let order = prices::order(x.cmp(&y));
        let witness = if a == b {
            let first_difference = (0..m).rev().find(|index| x.digit(*index) != y.digit(*index));
            let sweep = (first_difference.unwrap_or(0)..m).rev();
            vec![
                ("method", Out::Text("digits")),
                ("first_difference", first_difference.map_or(Out::Null, number)),
                ("digit_reads", self.digit_reads(frame, [x, y], sweep, Some("compare"))),
            ]
        } else {
            vec![
                ("method", Out::Text("width")),
                ("widths", Out::List(vec![number(a), number(b)])),
                ("digit_reads", Out::List(vec![])),
            ]
        };
        let empty = self.values.empty;
        let value = self.values.form(Content::Case {
            choice: "order",
            count: Nat::Small(3),
            number: order.into(),
            payload: empty,
        });
        let reference = self.values.name(value);
        let mut stage = self.values.made(value);
        stage.extend([
            ("construction", number(prices::COMPARE_CONSTRUCTION)),
            ("payload_source", source("admitted-empty-tuple", self.values.name(empty))),
            ("order_witness", Out::Object(witness)),
        ]);
        let event = Event {
            price: (prices::compare(a, b), prices::COMPARE_CONSTRUCTION),
            check: Check::Pair,
            source: vec![("operands", self.completed(frame))],
            quote: vec![
                ("operand_headers", self.operand_headers(frame)),
                ("b8_price", Out::Object(price)),
            ],
            stage,
            primitive: Some(Out::Object(vec![
                ("result_source", source("order-case", reference)),
                ("route", Out::Text("natural-compare")),
            ])),
            ..Event::default()
        };
        (event, value)
    }

    pub(super) fn length(&mut self, frame: &Frame) -> (Event<'t>, usize) {
        let operand = frame.completed[0].value;
        let source = vec![("operands", self.completed(frame))];
        let quote = vec![("operand_headers", self.operand_headers(frame))];
        let Content::Tuple(fields) = self.values.content(operand) else {
            let price = (prices::length_wrong_kind(self.values.contribution(operand)), 0);
            let (value, stage) = self.no_result("wrong-kind");
            return (Event { price, source, quote, stage, ..Event::default() }, value);
        };
        let arity = fields.len();
        let price = prices::length(arity as u64);
        let value = self.values.form(Content::Natural(arity.into()));
        let mut stage = self.result("tuple", "arity", value, vec![]);
        stage.extend([("arity", Out::Number(arity.into())), ("width", number(price.1))]);
        let check = Check::Pair;
        (Event { price, check, source, quote, stage, ..Event::default() }, value)
    }

    pub(super) fn get(&self, frame: &Frame) -> (Event<'t>, usize) {
        let [subject, index] = [0, 1].map(|i| frame.completed[i].value);
        let [left, right] = [subject, index].map(|value| self.values.contribution(value));
        let mut event = Event {
            price: (prices::wrong_kind(left, right), 0),
            source: vec![("operands", self.completed(frame))],
            quote: vec![("operand_headers", self.operand_headers(frame))],
            ..Event::default()
        };
        let mut route = "wrong-kind";
        if let (Content::Tuple(fields), Content::Natural(i)) =
            (self.values.content(subject), self.values.content(index))
        {
            let arity = fields.len();
            // A wider index is outside in any case, so it is not read.
            let read = arity > 0 && i.bits() <= bits(arity as u64);
            let access = vec![
                ("access", Out::Text("index-value")),
                ("phase", Out::Text("PositionCheck")),
                position(1),
                ("reference", self.values.name(index)),
                ("value", Out::Number(i.clone())),
            ];
            let field = i.as_u64().and_then(|i| fields.get(i as usize));
            event.position_check = Some(vec![
                ("arity", Out::Number(arity.into())),
                ("tuple", self.values.name(subject)),
                ("index", self.values.name(index)),
                ("in_range", Out::Truth(field.is_some())),
                ("accesses", Out::List(if read { vec![Out::Object(access)] } else { vec![] })),
            ]);
            if let Some(&field) = field {
                event.price = (prices::get_inside(right), 0);
                let access = Out::Object(vec![
                    ("access", Out::Text("field-slot")),
                    ("phase", Out::Text("Stage")),
                    position(0),
                    ("index", Out::Number(i.clone())),
                    ("reference", self.values.name(subject)),
                    ("obtained_reference", self.values.name(field)),
                ]);
                event.stage = self.result("in-range", "field-slot", field, vec![access]);
                return (event, field);
            }
            route = "out-of-range";
        }
        let value;
        (value, event.stage) = self.no_result(route);
        (event, value)
    }

    /// The Stage of a length or a get: its route, where its result comes from, and the reads.
    fn result(
        &self,
        route: &'static str,
        kind: &'static str,
        value: usize,
        accesses: Vec<Out<'t>>,
    ) -> Members<'t> {
        let reference = self.values.name(value);
        vec![
            ("route", Out::Text(route)),
            ("result_source", source(kind, reference.clone())),
            ("reference", reference),
            ("accesses", Out::List(accesses)),
        ]
    }

    /// The none that a length or a get gives on this route, and its Stage.
    fn no_result(&self, route: &'static str) -> (usize, Members<'t>) {
        let none = self.values.none;
        (none, self.result(route, "admitted-none", none, vec![]))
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
        let is_length = matches!(self.start.sites[frame.site].form, Form::Length(_));
        let headers = frame.completed.iter().enumerate().map(|(i, operand)| {
            let contribution = number(self.values.contribution(operand.value));
            let mut members = vec![
                ("access", Out::Text("operand-header")),
                ("phase", Out::Text("Quote")),
                position(i),
                ("reference", self.values.name(operand.value)),
                ("contribution", contribution.clone()),
                ("kind", Out::Text(self.values.kind(operand.value))),
            ];
            match self.values.content(operand.value) {
                Content::Natural(_) => members.push(("width", contribution)),
                Content::Tuple(fields) if is_length => {
                    members.push(("arity", Out::Number(fields.len().into())));
                }
                _ => {}
            }
            Out::Object(members)
        });
        Out::List(headers.collect())
    }

    /// Reads of the binary digits at these indices, at each index the left one and then the right
    /// one, as far as they exist. A natural can have too many digits to keep their reads.
    fn digit_reads(
        &self,
        frame: &Frame,
        operands: [Nat; 2],
        indices: impl Iterator<Item = u64> + Clone + 't,
        sweep: Option<&'static str>,
    ) -> Out<'t> {
        let names = [0, 1].map(|i| self.values.name(frame.completed[i].value));
        Out::Lazy(Rc::new(move |out: &mut dyn Write| {
            let both = |index| [(index, 0), (index, 1)];
            let exists = |(index, i): &(u64, usize)| *index < operands[*i].bits();
            let read = |(index, i): (u64, usize)| {
                let mut members = vec![
                    position(i),
                    ("index", number(index)),
                    ("digit", number(operands[i].digit(index).into())),
                    ("reference", names[i].clone()),
                ];
                members.extend(sweep.map(|sweep| ("sweep", Out::Text(sweep))));
                Out::Object(members)
            };
            list(out, indices.clone().flat_map(both).filter(exists).map(read))
        }))
    }
}

/// The member `primitive` of a line. It says where the result comes from.
fn primitive<'t>(route: &'static str, kind: &'static str, reference: Out<'t>) -> Out<'t> {
    Out::Object(vec![
        ("position_check", Out::Text("unreached")),
        ("result_source", source(kind, reference)),
        ("route", Out::Text(route)),
    ])
}

/// Where a value comes from, and its name.
fn source<'t>(kind: &'static str, reference: Out<'t>) -> Out<'t> {
    Out::Object(vec![("kind", Out::Text(kind)), ("reference", reference)])
}
