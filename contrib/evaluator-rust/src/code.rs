//! An admitted program in the form that the evaluator runs: every name is a number.

use crate::admission::{Choices, OPTION, ORDER};
use crate::document::{Body, Content, Form, Inside, Primitive, Start};
use crate::nat::Nat;
use crate::value::{Tag, Value};
use std::collections::HashMap;

pub struct Code<'t> {
    /// One per site of the program, with the same numbers.
    pub operations: Vec<Operation>,
    pub definitions: Vec<Procedure>,
    /// The value of every pool entry that the input or a literal reaches.
    pub constants: Vec<Option<Value>>,
    pub tags: Vec<Tag<'t>>,
    /// The entry definition and its admitted input.
    pub entry: u32,
    pub input: Value,
    pub empty: Value,
    pub none: Value,
    /// order.0, order.1 and order.2.
    pub orders: [Value; 3],
}

pub enum Operation {
    /// Read a slot of the activation.
    Local(u32),
    /// Read a constant.
    Literal(u32),
    Let {
        initializer: u32,
        body: u32,
        slot: u32,
    },
    Analysis(Analysis),
    Call {
        target: u32,
        arguments: Box<[u32]>,
    },
    Tuple(Box<[u32]>),
    Case {
        tag: u32,
        payload: u32,
    },
    Primitive(Primitive, [u32; 2]),
    Length(u32),
}

impl Operation {
    /// The sites whose values the event of this operation needs, in written order.
    pub fn operands(&self) -> &[u32] {
        match self {
            Operation::Call { arguments: sites, .. } | Operation::Tuple(sites) => sites,
            Operation::Case { payload: site, .. } | Operation::Length(site) => {
                std::slice::from_ref(site)
            }
            Operation::Primitive(_, sites) => sites,
            Operation::Local(_)
            | Operation::Literal(_)
            | Operation::Let { .. }
            | Operation::Analysis(_) => &[],
        }
    }
}

pub struct Analysis {
    pub subject: u32,
    pub choice: u32,
    /// In the order of their tags.
    pub branches: Box<[Branch]>,
    pub otherwise: Option<u32>,
}

pub struct Branch {
    pub tag: u32,
    pub body: u32,
    pub slot: u32,
}

pub struct Procedure {
    pub slots: usize,
    pub body: Entrance,
}

/// Where a call goes.
pub enum Entrance {
    /// The arguments become the first slots, and the site is evaluated.
    Root(u32),
    /// The first rule whose head matches the arguments is taken.
    Rules(Box<[Rule]>),
}

pub struct Rule {
    pub head: Box<[Pattern]>,
    pub body: u32,
}

pub struct Pattern {
    /// The tags of the constructors, outermost first.
    tags: Box<[u32]>,
    /// The slot of the variable inside them. Without one, the empty tuple has to be there.
    pub slot: Option<u32>,
}

impl Pattern {
    pub fn matches(&self, argument: &Value) -> bool {
        match self.inside(argument) {
            Some(value) => self.slot.is_some() || value.is_empty_tuple(),
            None => false,
        }
    }

    /// The value inside the constructors, if the argument has them.
    pub fn inside<'v>(&self, argument: &'v Value) -> Option<&'v Value> {
        let mut value = argument;
        for tag in &self.tags {
            match value {
                Value::Case(case) if case.tag == *tag => value = &case.payload,
                _ => return None,
            }
        }
        Some(value)
    }
}

/// Numbers the pairs of a choice and a case number.
#[derive(Default)]
struct Tags<'t> {
    numbers: HashMap<(usize, Nat), u32>,
    tags: Vec<Tag<'t>>,
}

impl<'t> Tags<'t> {
    fn number(&mut self, choice: usize, name: &'t str, case: &Nat) -> u32 {
        *self.numbers.entry((choice, case.clone())).or_insert_with(|| {
            let opening = format!(".{}(", case.to_decimal());
            self.tags.push(Tag { choice: index(choice), name, opening });
            index(self.tags.len() - 1)
        })
    }
}

fn index(number: usize) -> u32 {
    u32::try_from(number).expect("a document has fewer than 2^32 parts")
}

fn indices(numbers: &[usize]) -> Box<[u32]> {
    numbers.iter().copied().map(index).collect()
}

impl<'t> Code<'t> {
    /// The start has no ground against entry, so its handle is admitted and its choices resolve.
    pub fn new(start: &Start<'t>, choices: &Choices, input: usize) -> Code<'t> {
        let mut tags = Tags::default();
        // Looking a long name up takes time, so an analysis does that once for all its branches.
        let choice = |name: &'t str| (choices.number(name), name);
        let mut tag = |(choice, name), case: &Nat| tags.number(choice, name, case);

        let operations = start.sites.iter().map(|site| match &site.form {
            Form::Local { slot, .. } => Operation::Local(index(*slot)),
            Form::Literal(entry) => Operation::Literal(index(*entry)),
            Form::Let { initializer, body, slot } => Operation::Let {
                initializer: index(*initializer),
                body: index(*body),
                slot: index(*slot),
            },
            Form::Call { target, arguments } => {
                Operation::Call { target: index(*target), arguments: indices(arguments) }
            }
            Form::Tuple(fields) => Operation::Tuple(indices(fields)),
            Form::Case { choice: name, number, payload } => {
                Operation::Case { tag: tag(choice(name), number), payload: index(*payload) }
            }
            Form::Analysis { subject, choice: name, branches, otherwise } => {
                let choice = choice(name);
                let mut branches: Box<[Branch]> = branches
                    .iter()
                    .map(|branch| Branch {
                        tag: tag(choice, &branch.number),
                        body: index(branch.body),
                        slot: index(branch.slot),
                    })
                    .collect();
                branches.sort_by_key(|branch| branch.tag);
                Operation::Analysis(Analysis {
                    subject: index(*subject),
                    choice: index(choice.0),
                    branches,
                    otherwise: otherwise.map(index),
                })
            }
            Form::Primitive(primitive, [left, right]) => {
                Operation::Primitive(*primitive, [index(*left), index(*right)])
            }
            Form::Length(subject) => Operation::Length(index(*subject)),
        });
        let operations = operations.collect();

        let mut pattern = |pattern: &crate::document::Pattern<'t>| Pattern {
            tags: pattern.constructors.iter().map(|(name, case)| tag(choice(name), case)).collect(),
            slot: match pattern.inside {
                Inside::Variable { slot, .. } => Some(index(slot)),
                Inside::Nothing => None,
            },
        };
        let definitions = start.definitions.iter().map(|definition| Procedure {
            slots: definition.slots,
            body: match &definition.body {
                Body::Root(root) => Entrance::Root(index(*root)),
                Body::Rules(rules) => Entrance::Rules(
                    rules
                        .iter()
                        .map(|rule| Rule {
                            head: rule.head.iter().map(&mut pattern).collect(),
                            body: index(rule.body),
                        })
                        .collect(),
                ),
            },
        });
        let definitions = definitions.collect();

        let mut needed = vec![false; start.pool.len()];
        needed[input] = true;
        for site in &start.sites {
            if let Form::Literal(entry) = site.form {
                needed[entry] = true;
            }
        }
        for &entry in start.pool_order.iter().rev() {
            if needed[entry] {
                for &part in start.pool[entry].content.parts() {
                    needed[part] = true;
                }
            }
        }
        let mut constants: Vec<Option<Value>> = vec![None; start.pool.len()];
        for &entry in &start.pool_order {
            if needed[entry] {
                let part = |part: &usize| constants[*part].clone().expect("parts come first");
                constants[entry] = Some(match &start.pool[entry].content {
                    Content::Natural(number) => Value::Natural(number.clone()),
                    Content::Tuple(fields) => Value::tuple(fields.iter().map(part).collect()),
                    Content::Case { choice: name, number, payload, .. } => {
                        Value::case(tag(choice(name), number), part(payload))
                    }
                });
            }
        }

        let empty = Value::tuple(Box::new([]));
        let none = Value::case(tags.number(OPTION, "option", &Nat::ZERO), empty.clone());
        let orders = [0, 1, 2]
            .map(|case| Value::case(tags.number(ORDER, "order", &Nat::Small(case)), empty.clone()));
        Code {
            operations,
            definitions,
            input: constants[input].clone().expect("the input is needed"),
            constants,
            tags: tags.tags,
            entry: index(start.entry),
            empty,
            none,
            orders,
        }
    }
}
