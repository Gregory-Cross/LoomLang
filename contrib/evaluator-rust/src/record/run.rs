//! The run that a record tells: in which order the sites are evaluated, and what each event has
//! in its line (EDITION.md E3-b and E3-h).
//!
//! The run keeps its own lists of the open frames and calls, so neither the depth of the program nor
//! the depth of its calls uses the process stack.

mod primitives;

use super::ledger::{number, site_object, Check, Event, Halt, Ledger, Paid, Pending};
use super::values::Values;
use super::{missing, Missing};
use crate::admission::Choices;
use crate::document::{Body, Content, Form, Primitive, Start};
use crate::output::{list, Members, Out};
use crate::prices;
use std::io::Write;
use std::rc::Rc;

pub struct Run<'a, 't> {
    start: &'a Start<'t>,
    choices: &'a Choices<'t>,
    values: Values<'a, 't>,
    ledger: Ledger<'a, 't>,
    activation: Activation,
    /// How many activations there have been.
    activations: u64,
    /// The sites that wait for an operand, the innermost last.
    frames: Vec<Frame>,
    /// The calls that wait for the value of their body, the innermost last.
    calls: Vec<Call>,
}

/// One invocation of a definition.
struct Activation {
    number: u64,
    /// The Commit that made it and bound its parameters.
    bound_by_commit: u64,
    parameters: Vec<usize>,
}

/// A call whose body runs.
struct Call {
    caller: Activation,
    /// The event of the call, which pays for its value.
    paid: Paid,
    /// How many frames were open before its body. They are the only ones when the body has a value.
    frames: usize,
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

/// The name of the event of a site.
fn event_name(form: &Form) -> &'static str {
    match form {
        Form::Local { .. } => "local",
        Form::Literal(_) => "literal",
        Form::Call { .. } => "call",
        Form::Tuple(_) => "tuple",
        Form::Case { .. } => "case",
        Form::Primitive(Primitive::Add, _) => "add",
        Form::Primitive(Primitive::Sub, _) => "sub",
        Form::Primitive(Primitive::Compare, _) => "compare",
        Form::Primitive(Primitive::Get, _) => "get",
        Form::Length(_) => "length",
        Form::Let { .. } | Form::Analysis { .. } => unreachable!("they have no event"),
    }
}

/// The member that says which operand it is, from one.
fn position(index: usize) -> (&'static str, Out<'static>) {
    ("position", Out::Number((index + 1).into()))
}

impl<'a, 't> Run<'a, 't> {
    pub fn new(
        start: &'a Start<'t>,
        choices: &'a Choices<'t>,
        values: Values<'a, 't>,
        ledger: Ledger<'a, 't>,
    ) -> Self {
        let activation = Activation { number: 0, bound_by_commit: 0, parameters: Vec::new() };
        Run {
            start,
            choices,
            values,
            ledger,
            activation,
            activations: 0,
            frames: vec![],
            calls: vec![],
        }
    }

    /// Runs the entry on its input and gives the whole record.
    pub fn record(mut self, input: usize) -> Result<Vec<u8>, Missing> {
        let value = match self.entry(input).and_then(|root| self.evaluate(root)) {
            Ok(value) => value,
            Err(Halt::Cut(axis)) => return self.stopped("axis", axis),
            Err(Halt::Interrupted(cause)) => return self.stopped("cause", cause),
            Err(Halt::Missing(missing)) => return Err(missing),
        };
        let (values, observer) = (&self.values, self.ledger.observer());
        let shown = move |out: &mut dyn Write| values.show(value, out);
        let reads = move |out: &mut dyn Write| list(out, values.reads(value, observer));
        self.ledger.close(("result", Out::Lazy(Rc::new(shown))), Out::Lazy(Rc::new(reads)))
    }

    /// The whole record of a run that has no value, for this reason.
    fn stopped(self, name: &'static str, reason: &str) -> Result<Vec<u8>, Missing> {
        let stop = Out::Object(vec![(name, Out::Text(reason))]);
        self.ledger.close(("stop", stop), Out::List(vec![]))
    }

    fn evaluate(&mut self, root: usize) -> Result<usize, Halt<'t>> {
        let mut next = Next::Site(root);
        loop {
            let frame = match next {
                Next::Site(site) => {
                    Frame { site, activation: self.activation.number, completed: Vec::new() }
                }
                Next::Value(supplied) => {
                    let open = self.frames.len();
                    if let Some(call) = self.calls.pop_if(|call| call.frames == open) {
                        self.activation = call.caller;
                        next = Next::Value(Supplied { paid: call.paid, ..supplied });
                        continue;
                    }
                    let Some(mut frame) = self.frames.pop() else { return Ok(supplied.value) };
                    frame.completed.push(supplied);
                    frame
                }
            };
            next = match self.children(frame.site).get(frame.completed.len()) {
                Some(child) => {
                    self.frames.push(frame);
                    Next::Site(*child)
                }
                None => self.perform(frame)?,
            };
        }
    }

    /// The sites that a site waits for. A let waits for its value too, but it has no event, so it
    /// is no open frame.
    fn children(&self, site: usize) -> &'a [usize] {
        match &self.start.sites[site].form {
            Form::Let { initializer, .. } => std::slice::from_ref(initializer),
            form => form.operands(),
        }
    }

    /// The event of a site whose operands are all there.
    fn perform(&mut self, frame: Frame) -> Result<Next, Halt<'t>> {
        let (event, value) = match &self.start.sites[frame.site].form {
            Form::Local { binder, slot } => {
                let source = vec![
                    ("binder", Out::Text(binder)),
                    ("bound_by_commit", number(self.activation.bound_by_commit)),
                ];
                self.read(source, self.activation.parameters[*slot])
            }
            Form::Literal(value) => {
                let label = Out::Text(self.start.pool[*value].label);
                self.read(vec![("literal", label)], *value)
            }
            Form::Call { target, .. } => return self.call(frame, *target),
            Form::Tuple(_) => {
                let fields: Vec<usize> = frame.completed.iter().map(|field| field.value).collect();
                let reads = fields.iter().map(|field| u128::from(self.values.contribution(*field)));
                let price = prices::tuple(reads.sum(), fields.len() as u64);
                self.form(&frame, price, Content::Tuple(fields))
            }
            Form::Case { choice, number, .. } => {
                let payload = frame.completed[0].value;
                let price = prices::case(self.values.contribution(payload));
                let (count, number) = (self.choices.count(choice).clone(), number.clone());
                self.form(&frame, price, Content::Case { choice, count, number, payload })
            }
            Form::Primitive(primitive @ (Primitive::Add | Primitive::Sub), _) => {
                self.add_or_sub(&frame, *primitive)
            }
            Form::Primitive(Primitive::Compare, _) => self.compare(&frame),
            Form::Primitive(Primitive::Get, _) => self.get(&frame),
            Form::Length(_) => self.length(&frame),
            Form::Let { .. } | Form::Analysis { .. } => {
                let (definition, occurrence) = self.start.names(frame.site);
                return missing(format!("a line for the site {definition}.{occurrence}"));
            }
        };
        let paid = self.pay(&frame, event)?;
        Ok(Next::Value(Supplied { value, paid }))
    }

    fn pay(&mut self, frame: &Frame, event: Event) -> Result<Paid, Halt<'t>> {
        let name = event_name(&self.start.sites[frame.site].form);
        let pending = self.pending();
        self.ledger.pay(name, frame.site, Some(frame.activation), event, pending)
    }

    fn read(&self, mut source: Members<'t>, value: usize) -> (Event<'t>, usize) {
        let reference = ("reference", self.values.name(value));
        source.push(reference.clone());
        (Event { source, stage: vec![reference], ..Event::default() }, value)
    }

    /// A tuple or a case.
    fn form(
        &mut self,
        frame: &Frame,
        price: (u128, u64),
        content: Content<'t>,
    ) -> (Event<'t>, usize) {
        let value = self.values.form(content);
        let mut source = self.values.tag(value);
        source.push(("operands", self.completed(frame)));
        let event = Event {
            price,
            check: Check::Pair,
            source,
            quote: vec![
                ("arity", Out::Number(frame.completed.len().into())),
                ("contribution_reads", self.contributions(frame)),
            ],
            stage: self.values.made(value),
            ..Event::default()
        };
        (event, value)
    }

    /// The top entry. Gives the root of its definition.
    fn entry(&mut self, input: usize) -> Result<usize, Halt<'t>> {
        let entry = &self.start.definitions[self.start.entry];
        let Body::Root(root) = entry.body else {
            unreachable!("the entry is not defined by rules")
        };
        let source = vec![
            ("binder", Out::Name(format!("{}.{}", entry.name, entry.parameters[0]))),
            ("handle", Out::Text(self.start.handle)),
            ("reference", self.values.name(input)),
        ];
        let (activation, stage) = self.activate(self.start.entry, vec![input]);
        let event = Event { source, stage, ..Event::default() };
        let pending = self.pending();
        self.ledger.pay("entry", self.start.top_entry(), None, event, pending)?;
        self.activation = activation;
        Ok(root)
    }

    fn call(&mut self, frame: Frame, target: usize) -> Result<Next, Halt<'t>> {
        let definition = &self.start.definitions[target];
        let sites = self.start.sites[frame.site].form.operands().iter();
        let sites = sites.map(|site| Out::Text(self.start.names(*site).1));
        let source = vec![
            ("target", Out::Text(definition.name)),
            ("child_sites", Out::List(sites.collect())),
            ("formals", Out::List(self.binders(target).map(Out::Name).collect())),
        ];
        let quote = vec![("prepayment", self.completed(&frame))];
        let parameters = frame.completed.iter().map(|argument| argument.value).collect();
        let (activation, stage) = self.activate(target, parameters);
        let paid = self.pay(&frame, Event { source, quote, stage, ..Event::default() });
        let Body::Root(root) = definition.body else {
            // After a stop by the schedule no line about the rules follows.
            return match paid {
                Err(Halt::Interrupted(cause)) => Err(Halt::Interrupted(cause)),
                _ => missing(format!("a call of {}, which has rules", definition.name)),
            };
        };
        let paid = paid?;
        let caller = std::mem::replace(&mut self.activation, activation);
        self.calls.push(Call { caller, paid, frames: self.frames.len() });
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

    /// The operands of a site that have returned. Those of a call stand without their sites.
    fn completed(&self, frame: &Frame) -> Out<'t> {
        let form = &self.start.sites[frame.site].form;
        let operands = frame.completed.iter().zip(form.operands()).enumerate();
        let operands = operands.map(|(i, (operand, site))| {
            let mut members = vec![
                position(i),
                ("reference", self.values.name(operand.value)),
                ("paid_event", operand.paid.to_out(self.start)),
            ];
            if !matches!(form, Form::Call { .. }) {
                members.push(("site", Out::Object(site_object(self.start, *site))));
            }
            Out::Object(members)
        });
        Out::List(operands.collect())
    }

    /// What a tuple or a case has read of its operands. It reads each one when it returns.
    fn contributions(&self, frame: &Frame) -> Out<'t> {
        let reads = frame.completed.iter().enumerate().map(|(i, operand)| {
            Out::Object(vec![
                ("access", Out::Text("argument-contribution")),
                ("phase", Out::Text("OperandObtained")),
                position(i),
                ("reference", self.values.name(operand.value)),
                ("contribution", number(self.values.contribution(operand.value))),
            ])
        });
        Out::List(reads.collect())
    }

    fn pending(&self) -> Pending<'t> {
        let mut pending = Pending::default();
        for frame in &self.frames {
            let form = &self.start.sites[frame.site].form;
            if let Form::Let { .. } = form {
                continue;
            }
            let done = frame.completed.len();
            let mut members = site_object(self.start, frame.site);
            members.extend([
                ("activation", number(frame.activation)),
                position(done),
                ("child", Out::Text(self.start.names(form.operands()[done]).1)),
                ("completed", self.completed(frame)),
            ]);
            if let Form::Call { target, .. } = form {
                members.push(("target", Out::Text(self.start.definitions[*target].name)));
                pending.arguments.push(Out::Object(members));
                continue;
            }
            members.push(("event", Out::Text(event_name(form))));
            if let Form::Tuple(_) | Form::Case { .. } = form {
                members.push(("contribution_reads", self.contributions(frame)));
                pending.construction.push(Out::Object(members));
            } else {
                pending.primitives.push(Out::Object(members));
            }
        }
        pending
    }
}
