//! The run that a record tells: in which order the sites are evaluated, and what each event has
//! in its line (EDITION.md E3-b and E3-h).
//!
//! The run keeps its own list of what waits for a value, so neither the depth of the program nor the
//! depth of its calls uses the process stack.

mod between;
mod primitives;
mod rules;

use super::ledger::{number, site_object, Check, Event, Halt, Ledger, Paid, Pending};
use super::values::Values;
use super::{Parts, TooLong};
use crate::admission::Choices;
use crate::document::{Body, Content, Form, Primitive, Start};
use crate::output::{list, Members, Out};
use crate::prices;
use between::{Binder, Binding, Entered};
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
    /// What the values still to come are for, the innermost last.
    waiting: Vec<Waiting>,
    /// The sites that wait for an operand, the innermost last.
    frames: Vec<Frame>,
}

/// One invocation of a definition.
struct Activation {
    number: u64,
    /// The Commit that made it and bound its parameters.
    bound_by_commit: u64,
    /// What the binders in scope hold, by their slots.
    slots: Vec<Binding>,
}

impl Activation {
    /// Fills a slot. Those before it are full, and those after it are out of scope.
    fn bind(&mut self, slot: usize, binding: Binding) {
        self.slots.truncate(slot);
        self.slots.push(binding);
    }
}

/// What a value is waited for.
enum Waiting {
    /// It is the next operand of the innermost open frame.
    Operand,
    /// This let binds it.
    Initializer { site: usize },
    /// It is the subject of this analysis.
    Subject(Entered),
    /// It is the value of a call. The event of the call pays for it, and its caller goes on.
    Return { caller: Activation, paid: Paid },
}

/// A site with the operands that it has so far. While it waits for more of them, it is an open
/// frame.
struct Frame {
    site: usize,
    activation: u64,
    completed: Vec<Supplied>,
}

/// A value and where it comes from.
#[derive(Clone, Copy)]
struct Supplied {
    value: usize,
    /// The event that has paid for it. A none without a payment of its own has the one that has
    /// paid for the subject of its analysis.
    paid: Paid,
    /// The analysis that gave a none without a payment. The pages call such a none bare.
    origin: Option<Entered>,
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
        let activation = Activation { number: 0, bound_by_commit: 0, slots: vec![] };
        Run {
            start,
            choices,
            values,
            ledger,
            activation,
            activations: 0,
            waiting: vec![],
            frames: vec![],
        }
    }

    /// Runs the entry on its input and gives the whole record.
    pub fn record(mut self, input: usize) -> Result<Parts, TooLong> {
        let value = match self.entry(input).and_then(|root| self.evaluate(root)) {
            Ok(value) => value,
            Err(Halt::Cut(axis, stop)) => return self.stopped(("axis", axis), stop),
            Err(Halt::Interrupted(cause, stop)) => return self.stopped(("cause", cause), stop),
            Err(Halt::Failed { definition, arguments }) => {
                return self.failed(definition, &arguments)
            }
            Err(Halt::TooLong) => return Err(TooLong),
        };
        let (values, observer) = (&self.values, self.ledger.observer());
        let reads = move |out: &mut dyn Write| list(out, values.reads(value, observer, None));
        self.ledger.close(("result", values.shown(value)), Out::Lazy(Rc::new(reads)))
    }

    /// The whole record of a run that fails, since no rule of a definition matches its arguments.
    fn failed(self, definition: usize, arguments: &[usize]) -> Result<Parts, TooLong> {
        let (values, observer) = (&self.values, self.ledger.observer());
        let shown = arguments.iter().map(|argument| values.shown(*argument));
        let payload = vec![
            ("definition", Out::Text(self.start.definitions[definition].name)),
            ("arguments", Out::List(shown.collect())),
        ];
        let failure = vec![("held", Out::List(vec![])), ("payload", Out::Object(payload))];
        let reads = move |out: &mut dyn Write| {
            let arguments = arguments.iter().enumerate();
            let reads =
                arguments.flat_map(|(i, value)| values.reads(*value, observer, Some(i + 1)));
            list(out, reads)
        };
        self.ledger.close(("failure", Out::Object(failure)), Out::Lazy(Rc::new(reads)))
    }

    /// The whole record of a run that has no value, for this reason and with this stop object of
    /// its last event. Every analysis that waits for its subject has a line.
    fn stopped(mut self, reason: (&str, &str), stop: Out<'t>) -> Result<Parts, TooLong> {
        while let Some(waiting) = self.waiting.pop() {
            if let Waiting::Subject(analysis) = waiting {
                self.cut_subject(&analysis, stop.clone())?;
            }
        }
        let (name, reason) = reason;
        let stop = Out::Object(vec![(name, Out::Text(reason))]);
        self.ledger.close(("stop", stop), Out::List(vec![]))
    }

    fn evaluate(&mut self, root: usize) -> Result<usize, Halt<'t>> {
        let mut next = Next::Site(root);
        loop {
            next = match next {
                Next::Site(site) => self.reach(site)?,
                Next::Value(supplied) => match self.waiting.pop() {
                    None => return Ok(supplied.value),
                    Some(Waiting::Operand) => {
                        let mut frame = self.frames.pop().expect("an open frame waits for it");
                        frame.completed.push(supplied);
                        self.go_on(frame)?
                    }
                    Some(Waiting::Initializer { site }) => self.extend(site, supplied)?,
                    Some(Waiting::Subject(analysis)) => self.select(analysis, supplied)?,
                    Some(Waiting::Return { caller, paid }) => {
                        self.activation = caller;
                        Next::Value(Supplied { value: supplied.value, paid, origin: None })
                    }
                },
            };
        }
    }

    /// Begins with a site.
    fn reach(&mut self, site: usize) -> Result<Next, Halt<'t>> {
        match &self.start.sites[site].form {
            Form::Let { initializer, .. } => {
                self.waiting.push(Waiting::Initializer { site });
                Ok(Next::Site(*initializer))
            }
            Form::Analysis { subject, .. } => {
                let analysis = self.enter(site)?;
                self.waiting.push(Waiting::Subject(analysis));
                Ok(Next::Site(*subject))
            }
            _ => self.go_on(Frame { site, activation: self.activation.number, completed: vec![] }),
        }
    }

    /// Goes on with a site: to its next operand or, when all are there, to its event.
    fn go_on(&mut self, frame: Frame) -> Result<Next, Halt<'t>> {
        let operands = self.start.sites[frame.site].form.operands();
        let Some(operand) = operands.get(frame.completed.len()) else {
            return self.perform(frame);
        };
        self.frames.push(frame);
        self.waiting.push(Waiting::Operand);
        Ok(Next::Site(*operand))
    }

    /// The event of a site whose operands are all there.
    fn perform(&mut self, frame: Frame) -> Result<Next, Halt<'t>> {
        let (event, value) = match &self.start.sites[frame.site].form {
            Form::Local { binder, slot } => {
                let binding = &self.activation.slots[*slot];
                let source = self.bound(Out::Text(binder), binding, &self.activation);
                self.read(source, binding.value)
            }
            Form::Literal(value) => {
                let label = Out::Text(self.start.pool[*value].label);
                self.read(vec![("literal", label), ("reference", self.values.name(*value))], *value)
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
            Form::Let { .. } | Form::Analysis { .. } => unreachable!("they have no event"),
        };
        let paid = self.pay(&frame, event)?;
        Ok(Next::Value(Supplied { value, paid, origin: None }))
    }

    fn pay(&mut self, frame: &Frame, event: Event) -> Result<Paid, Halt<'t>> {
        let name = event_name(&self.start.sites[frame.site].form);
        let pending = self.pending();
        self.ledger.pay(name, frame.site, Some(frame.activation), event, pending)
    }

    fn read(&self, source: Members<'t>, value: usize) -> (Event<'t>, usize) {
        let stage = vec![("reference", self.values.name(value))];
        (Event { source, stage, ..Event::default() }, value)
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
        let quote = vec![("prepayment", self.ready_arguments(&frame))];
        let parameters = frame.completed.iter().map(|argument| argument.value).collect();
        let (mut callee, stage) = self.activate(target, parameters);
        let paid = self.pay(&frame, Event { source, quote, stage, ..Event::default() });
        // After a stop by the schedule no line about the rules follows.
        if let (Err(Halt::Cut(..)), Body::Rules(_)) = (&paid, &definition.body) {
            self.leave_rules(&frame, target)?;
        }
        let paid = paid?;
        let body = match &definition.body {
            Body::Root(root) => *root,
            Body::Rules(rules) => self.choose_rule(&frame, target, rules, &mut callee)?,
        };
        let caller = std::mem::replace(&mut self.activation, callee);
        self.waiting.push(Waiting::Return { caller, paid });
        Ok(Next::Site(body))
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
        let slots = parameters.into_iter().map(|value| Binding { value, by: Binder::Parameter });
        let slots = slots.collect();
        (Activation { number: self.activations, bound_by_commit, slots }, stage)
    }

    /// The arguments of a call when all have returned. A bare none names its origin beside the
    /// event that stands for its payment.
    fn ready_arguments(&self, frame: &Frame) -> Out<'t> {
        let arguments = frame.completed.iter().enumerate().map(|(i, argument)| {
            let mut members = vec![
                position(i),
                ("reference", self.values.name(argument.value)),
                ("paid_event", argument.paid.to_out(self.start)),
            ];
            members.extend(argument.origin.map(|analysis| ("origin", self.origin(&analysis))));
            Out::Object(members)
        });
        Out::List(arguments.collect())
    }

    /// The operands of a site that have returned. Those of a call stand without their sites.
    fn completed(&self, frame: &Frame) -> Out<'t> {
        let form = &self.start.sites[frame.site].form;
        let operands = frame.completed.iter().zip(form.operands()).enumerate();
        let operands = operands.map(|(i, (operand, site))| {
            let mut members = vec![
                position(i),
                ("reference", self.values.name(operand.value)),
                self.supplier(operand, "paid_event", "origin"),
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
