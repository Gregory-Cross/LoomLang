//! The run that a record tells: in which order the sites are evaluated, and what each event has
//! in its line (EDITION.md E3-b and E3-h).

use super::ledger::{number, Event, Ledger};
use super::values::Values;
use super::{missing, Missing};
use crate::document::{Body, Form, Start};
use crate::output::{list, Out};
use std::io::Write;
use std::rc::Rc;

pub struct Run<'a, 't> {
    start: &'a Start<'t>,
    values: Values<'a, 't>,
    ledger: Ledger<'a, 't>,
    activation: Activation,
}

/// One invocation of a definition.
struct Activation {
    number: u64,
    /// The Commit that made it and bound its parameters.
    bound_by_commit: u64,
    parameters: Vec<usize>,
}

impl<'a, 't> Run<'a, 't> {
    pub fn new(start: &'a Start<'t>, values: Values<'a, 't>, ledger: Ledger<'a, 't>) -> Self {
        let activation = Activation { number: 0, bound_by_commit: 0, parameters: Vec::new() };
        Run { start, values, ledger, activation }
    }

    /// Runs the entry on its input and gives the whole record.
    pub fn record(mut self, input: usize) -> Result<Vec<u8>, Missing> {
        let root = self.entry(input)?;
        let value = self.evaluate(root)?;
        let (values, observer) = (&self.values, self.ledger.observer());
        let shown = move |out: &mut dyn Write| values.show(value, out);
        let reads = move |out: &mut dyn Write| list(out, values.reads(value, observer));
        self.ledger.close(("result", Out::Lazy(Rc::new(shown))), Out::Lazy(Rc::new(reads)))
    }

    /// The top entry. Gives the root of its definition.
    fn entry(&mut self, input: usize) -> Result<usize, Missing> {
        let entry = &self.start.definitions[self.start.entry];
        let Body::Root(root) = entry.body else {
            unreachable!("the entry is not defined by rules")
        };
        let bound_by_commit = self.ledger.next_commit();
        let binder = || Out::Name(format!("{}.{}", entry.name, entry.parameters[0]));
        let binding = vec![
            ("binder", binder()),
            ("bound_by_commit", number(bound_by_commit)),
            ("reference", self.values.name(input)),
        ];
        let event = Event {
            name: "entry",
            source: vec![
                ("binder", binder()),
                ("handle", Out::Text(self.start.handle)),
                ("reference", self.values.name(input)),
            ],
            stage: vec![
                ("activation", number(1)),
                ("definition", Out::Text(entry.name)),
                ("bindings", Out::List(vec![Out::Object(binding)])),
            ],
        };
        self.ledger.pay(self.start.top_entry(), None, event)?;
        self.activation = Activation { number: 1, bound_by_commit, parameters: vec![input] };
        Ok(root)
    }

    fn evaluate(&mut self, site: usize) -> Result<usize, Missing> {
        let (name, source, value) = match self.start.sites[site].form {
            Form::Local { binder, slot } => {
                let value = self.activation.parameters[slot];
                let source = vec![
                    ("binder", Out::Text(binder)),
                    ("bound_by_commit", number(self.activation.bound_by_commit)),
                    ("reference", self.values.name(value)),
                ];
                ("local", source, value)
            }
            Form::Literal(value) => {
                let label = Out::Text(self.start.pool[value].label);
                let source = vec![("literal", label), ("reference", self.values.name(value))];
                ("literal", source, value)
            }
            _ => {
                let (definition, occurrence) = self.start.names(site);
                return missing(format!(
                    "the site {definition}.{occurrence} is no local or literal"
                ));
            }
        };
        let event = Event { name, source, stage: vec![("reference", self.values.name(value))] };
        self.ledger.pay(site, Some(self.activation.number), event)?;
        Ok(value)
    }
}
