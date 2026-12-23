//! The run that a record tells: in which order the sites are evaluated, and what each event has
//! in its line (EDITION.md E3-b and E3-h).
//!
//! The run keeps its own list of what is waiting, so neither the depth of the program nor the
//! depth of its calls uses the process stack.

use super::ledger::{number, site_object, Event, Ledger, Paid};
use super::values::Values;
use super::{missing, Missing};
use crate::document::{Body, Form, Start};
use crate::output::{list, Members, Out};
use std::io::Write;
use std::rc::Rc;

pub struct Run<'a, 't> {
    start: &'a Start<'t>,
    values: Values<'a, 't>,
    ledger: Ledger<'a, 't>,
    activation: Activation,
    /// How many activations there have been.
    activations: u64,
    /// What the values still to come are for, innermost last.
    waiting: Vec<Waiting>,
}

/// One invocation of a definition.
struct Activation {
    number: u64,
    /// The Commit that made it and bound its parameters.
    bound_by_commit: u64,
    parameters: Vec<usize>,
}

/// What a value is waited for.
enum Waiting {
    /// It is the next operand of this site.
    Operand(Frame),
    /// It is the value of a call, which has paid for it, and goes back to this activation.
    Caller { caller: Activation, paid: Paid },
}

/// A site with the operands that it has so far. While it waits for more of them, it is an open
/// frame.
struct Frame {
    site: usize,
    activation: u64,
    completed: Vec<Supplied>,
}

/// A value and the event that has paid for it.
struct Supplied {
    value: usize,
    paid: Paid,
}

/// What comes next.
enum Next {
    /// This site has to be evaluated.
    Site(usize),
    /// This is the value of the last site.
    Value(Supplied),
}

impl<'a, 't> Run<'a, 't> {
    pub fn new(start: &'a Start<'t>, values: Values<'a, 't>, ledger: Ledger<'a, 't>) -> Self {
        let activation = Activation { number: 0, bound_by_commit: 0, parameters: Vec::new() };
        Run { start, values, ledger, activation, activations: 0, waiting: Vec::new() }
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

    fn evaluate(&mut self, root: usize) -> Result<usize, Missing> {
        let mut next = Next::Site(root);
        loop {
            let frame = match next {
                Next::Site(site) => {
                    Frame { site, activation: self.activation.number, completed: Vec::new() }
                }
                Next::Value(supplied) => match self.waiting.pop() {
                    None => return Ok(supplied.value),
                    Some(Waiting::Caller { caller, paid }) => {
                        self.activation = caller;
                        next = Next::Value(Supplied { paid, ..supplied });
                        continue;
                    }
                    Some(Waiting::Operand(mut frame)) => {
                        frame.completed.push(supplied);
                        frame
                    }
                },
            };
            let operands = self.start.sites[frame.site].form.operands();
            next = match operands.get(frame.completed.len()) {
                Some(operand) => {
                    self.waiting.push(Waiting::Operand(frame));
                    Next::Site(*operand)
                }
                None => self.perform(frame)?,
            };
        }
    }

    /// The event of a site whose operands are all there.
    fn perform(&mut self, frame: Frame) -> Result<Next, Missing> {
        let (event, value) = match &self.start.sites[frame.site].form {
            Form::Local { binder, slot } => {
                let value = self.activation.parameters[*slot];
                let source = vec![
                    ("binder", Out::Text(binder)),
                    ("bound_by_commit", number(self.activation.bound_by_commit)),
                ];
                (self.read("local", source, value), value)
            }
            Form::Literal(value) => {
                let source = vec![("literal", Out::Text(self.start.pool[*value].label))];
                (self.read("literal", source, *value), *value)
            }
            Form::Call { target, .. } => return self.call(frame, *target),
            _ => {
                let (definition, occurrence) = self.start.names(frame.site);
                return missing(format!("the event of the site {definition}.{occurrence}"));
            }
        };
        let paid = self.pay(&frame, event)?;
        Ok(Next::Value(Supplied { value, paid }))
    }

    fn pay(&mut self, frame: &Frame, event: Event) -> Result<Paid, Missing> {
        let pending = self.pending();
        self.ledger.pay(frame.site, Some(frame.activation), event, pending)
    }

    /// The read of a parameter or of a literal.
    fn read(&self, name: &'static str, mut source: Members<'t>, value: usize) -> Event<'t> {
        let reference = ("reference", self.values.name(value));
        source.push(reference.clone());
        Event { name, source, quote: vec![], stage: vec![reference] }
    }

    /// The top entry. Gives the root of its definition.
    fn entry(&mut self, input: usize) -> Result<usize, Missing> {
        let entry = &self.start.definitions[self.start.entry];
        let source = vec![
            ("binder", Out::Name(format!("{}.{}", entry.name, entry.parameters[0]))),
            ("handle", Out::Text(self.start.handle)),
            ("reference", self.values.name(input)),
        ];
        let (activation, stage) = self.activate(self.start.entry, vec![input]);
        let event = Event { name: "entry", source, quote: vec![], stage };
        let pending = self.pending();
        self.ledger.pay(self.start.top_entry(), None, event, pending)?;
        self.activation = activation;
        let Body::Root(root) = entry.body else {
            unreachable!("the entry is not defined by rules")
        };
        Ok(root)
    }

    fn call(&mut self, frame: Frame, target: usize) -> Result<Next, Missing> {
        let definition = &self.start.definitions[target];
        let Body::Root(root) = definition.body else {
            return missing(format!("a call of {}, which has rules", definition.name));
        };
        let sites = self.start.sites[frame.site].form.operands().iter();
        let source = vec![
            ("target", Out::Text(definition.name)),
            (
                "child_sites",
                Out::List(sites.map(|site| Out::Text(self.start.names(*site).1)).collect()),
            ),
            ("formals", Out::List(self.binders(target).map(Out::Name).collect())),
        ];
        let quote = vec![("prepayment", self.arguments(&frame))];
        let parameters = frame.completed.iter().map(|argument| argument.value).collect();
        let (activation, stage) = self.activate(target, parameters);
        let paid = self.pay(&frame, Event { name: "call", source, quote, stage })?;
        let caller = std::mem::replace(&mut self.activation, activation);
        self.waiting.push(Waiting::Caller { caller, paid });
        Ok(Next::Site(root))
    }

    /// The parameters of a definition as binders.
    fn binders(&self, definition: usize) -> impl Iterator<Item = String> + 'a {
        let definition = &self.start.definitions[definition];
        definition.parameters.iter().map(|name| format!("{}.{name}", definition.name))
    }

    /// The activation that the next Commit makes, and the Stage of that event.
    fn activate(&mut self, target: usize, parameters: Vec<usize>) -> (Activation, Members<'t>) {
        self.activations += 1;
        let bound_by_commit = self.ledger.next_commit();
        let bindings = self.binders(target).zip(&parameters).map(|(binder, value)| {
            Out::Object(vec![
                ("binder", Out::Name(binder)),
                ("bound_by_commit", number(bound_by_commit)),
                ("reference", self.values.name(*value)),
            ])
        });
        let stage = vec![
            ("activation", number(self.activations)),
            ("definition", Out::Text(self.start.definitions[target].name)),
            ("bindings", Out::List(bindings.collect())),
        ];
        (Activation { number: self.activations, bound_by_commit, parameters }, stage)
    }

    /// The arguments of a call that have returned.
    fn arguments(&self, frame: &Frame) -> Out<'t> {
        let arguments = frame.completed.iter().enumerate().map(|(i, argument)| {
            Out::Object(vec![
                ("position", Out::Number((i + 1).into())),
                ("reference", self.values.name(argument.value)),
                ("paid_event", argument.paid.to_out(self.start)),
            ])
        });
        Out::List(arguments.collect())
    }

    /// The lists of the open frames, from the outermost to the innermost.
    fn pending(&self) -> Members<'t> {
        let mut arguments = Vec::new();
        for waiting in &self.waiting {
            let Waiting::Operand(frame) = waiting else { continue };
            let form = &self.start.sites[frame.site].form;
            let done = frame.completed.len();
            let mut members = site_object(self.start, frame.site);
            members.push(("activation", number(frame.activation)));
            members.push(("position", Out::Number((done + 1).into())));
            members.push(("child", Out::Text(self.start.names(form.operands()[done]).1)));
            if let Form::Call { target, .. } = form {
                members.push(("target", Out::Text(self.start.definitions[*target].name)));
                members.push(("completed", self.arguments(frame)));
                arguments.push(Out::Object(members));
            }
        }
        vec![("pending_arguments", Out::List(arguments))]
    }
}
