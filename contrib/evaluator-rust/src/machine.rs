//! The run (EDITION.md E3-b, E3-c and E3-e).
//!
//! The machine keeps its own lists of what is waiting, so neither the depth of the program nor
//! the depth of its calls uses the process stack. A call whose value is the whole value of its
//! activation replaces that activation, so a loop written with such calls runs in constant
//! memory.
//!
//! An *event* is one reached, priced step. Its order is: count the visit, stop if the schedule
//! says before-quote, test work, test construction, stop if it says hold, pay, take the
//! linked-exact sample, stop if it says commit.

use crate::code::{Analysis, Code, Entrance, Operation};
use crate::document::{After, Primitive};
use crate::memory;
use crate::nat::Nat;
use crate::prices;
use crate::value::Value;

/// How a run ended.
pub enum End {
    Returned(Value),
    /// No rule of this definition matches these arguments.
    Failed { definition: u32, arguments: Vec<Value> },
    /// The grant does not cover the next event.
    Cut(Axis),
    /// The schedule stopped the run.
    Interrupted,
    /// This program stopped by itself, before memory ran out. The run has no answer.
    OutOfMemory,
}

#[derive(Clone, Copy)]
pub enum Axis {
    Work,
    Construction,
}

/// Work and construction.
pub type Pair = (Nat, Nat);

pub struct Outcome {
    pub end: End,
    /// What is left of the grant.
    pub available: Pair,
    /// The debit of the selected event and what was left right after it, if it was paid.
    pub sample: Option<(Pair, Pair)>,
}

/// An event, by its number and visit.
pub struct Target {
    pub event: usize,
    pub visit: Nat,
}

/// Which events need more than their price.
pub struct Watch {
    selected: Option<Watched>,
    scheduled: Option<(Watched, After)>,
    /// For every event, whether it is one of the two above.
    watched: Box<[bool]>,
}

struct Watched {
    event: usize,
    /// None for a visit from 2^64 on, which no run reaches.
    visit: Option<u64>,
    seen: u64,
}

impl Watched {
    fn new(target: Target) -> Watched {
        Watched { event: target.event, visit: target.visit.as_u64(), seen: 0 }
    }

    /// Counts this event if it is the watched one. Says whether this is the watched visit.
    fn arrive(&mut self, event: usize) -> bool {
        if event != self.event {
            return false;
        }
        self.seen += 1;
        Some(self.seen) == self.visit
    }
}

impl Watch {
    pub fn new(
        code: &Code,
        selected: Option<Target>,
        scheduled: Option<(Target, After)>,
    ) -> Watch {
        let mut watched = vec![false; code.operations.len() + 1].into_boxed_slice();
        for target in selected.iter().chain(scheduled.iter().map(|(target, _)| target)) {
            watched[target.event] = true;
        }
        Watch {
            selected: selected.map(Watched::new),
            scheduled: scheduled.map(|(target, after)| (Watched::new(target), after)),
            watched,
        }
    }
}

/// What a value is waited for.
enum Waiting<'c> {
    /// The operands of `site` before number `next` are done.
    Operand { site: u32, next: u32 },
    /// The value goes to the slot, then the body is evaluated.
    LetBody { body: u32, slot: u32 },
    Subject(&'c Analysis),
    /// The value goes back to the activation whose slots start here.
    Caller { base: usize },
}

pub struct Machine<'c> {
    code: &'c Code,
    watch: Watch,
    work: Nat,
    construction: Nat,
    sample: Option<(Pair, Pair)>,
    /// What the values still to come are for, innermost last.
    waiting: Vec<Waiting<'c>>,
    /// The finished operands of the operations that wait for more, innermost last.
    operands: Vec<Value>,
    /// The slots of all activations, innermost last. The current ones start at `base`.
    slots: Vec<Value>,
    base: usize,
    memory_limit: usize,
}

impl<'c> Machine<'c> {
    pub fn run(code: &'c Code, watch: Watch, grant: Pair, memory_limit: usize) -> Outcome {
        let (work, construction) = grant;
        let mut machine = Machine {
            code,
            watch,
            work,
            construction,
            sample: None,
            waiting: Vec::new(),
            operands: Vec::new(),
            slots: Vec::new(),
            base: 0,
            memory_limit,
        };
        let end = match machine.evaluate() {
            Ok(value) => End::Returned(value),
            Err(end) => end,
        };
        Outcome { end, available: (machine.work, machine.construction), sample: machine.sample }
    }

    fn evaluate(&mut self) -> Result<Value, End> {
        let code = self.code;
        self.pay(code.operations.len(), 1, 0)?;
        self.operands.push(code.input.clone());
        let mut site = self.enter(code.entry, 1)?;
        loop {
            let mut value = match &code.operations[site as usize] {
                Operation::Local(slot) => {
                    self.pay(site as usize, 1, 0)?;
                    self.slots[self.base + *slot as usize].clone()
                }
                Operation::Literal(entry) => {
                    self.pay(site as usize, 1, 0)?;
                    code.constants[*entry as usize].clone().expect("a literal is a root")
                }
                Operation::Let { initializer, body, slot } => {
                    self.waiting.push(Waiting::LetBody { body: *body, slot: *slot });
                    site = *initializer;
                    continue;
                }
                Operation::Analysis(analysis) => {
                    self.waiting.push(Waiting::Subject(analysis));
                    site = analysis.subject;
                    continue;
                }
                operation => match operation.operands().first() {
                    Some(first) => {
                        self.waiting.push(Waiting::Operand { site, next: 1 });
                        site = *first;
                        continue;
                    }
                    None => {
                        let (work, construction) = prices::tuple(0, 0);
                        self.pay(site as usize, work, construction)?;
                        code.empty.clone()
                    }
                },
            };
            // Hand the value on until some other site has to be evaluated.
            site = loop {
                match self.waiting.pop() {
                    None => return Ok(value),
                    Some(Waiting::Caller { base }) => {
                        self.slots.truncate(self.base);
                        self.base = base;
                    }
                    Some(Waiting::LetBody { body, slot }) => {
                        self.slots[self.base + slot as usize] = value;
                        break body;
                    }
                    Some(Waiting::Subject(analysis)) => match self.select(analysis, &value) {
                        Some(body) => break body,
                        None => value = code.none.clone(),
                    },
                    Some(Waiting::Operand { site, next }) => {
                        let operation = &code.operations[site as usize];
                        self.operands.push(value);
                        if let Some(operand) = operation.operands().get(next as usize) {
                            self.waiting.push(Waiting::Operand { site, next: next + 1 });
                            break *operand;
                        }
                        if let Operation::Call { target, arguments } = operation {
                            self.pay(site as usize, 1, 0)?;
                            break self.enter(*target, arguments.len())?;
                        }
                        value = self.perform(site as usize, operation)?;
                    }
                }
            };
        }
    }

    /// One event. Nothing is paid unless the whole price is.
    #[inline(always)]
    fn event<T>(
        &mut self,
        event: usize,
        work: u128,
        build: impl FnOnce() -> (u64, T),
    ) -> Result<T, End> {
        if memory::used() > self.memory_limit {
            return Err(End::OutOfMemory);
        }
        let (mut selected, mut stop) = (false, None);
        if self.watch.watched[event] {
            selected = self.watch.selected.as_mut().is_some_and(|w| w.arrive(event));
            if let Some((watched, after)) = &mut self.watch.scheduled {
                stop = watched.arrive(event).then_some(*after);
            }
        }
        if stop == Some(After::BeforeQuote) {
            return Err(End::Interrupted);
        }
        if !self.work.covers(work) {
            return Err(End::Cut(Axis::Work));
        }
        let (construction, built) = build();
        if !self.construction.covers(construction.into()) {
            return Err(End::Cut(Axis::Construction));
        }
        if stop == Some(After::Hold) {
            return Err(End::Interrupted);
        }
        self.work.take(work);
        self.construction.take(construction.into());
        if selected {
            let debit = (Nat::from(work), Nat::Small(construction));
            self.sample = Some((debit, (self.work.clone(), self.construction.clone())));
        }
        if stop == Some(After::Commit) {
            return Err(End::Interrupted);
        }
        Ok(built)
    }

    #[inline(always)]
    fn pay(&mut self, event: usize, work: u128, construction: u64) -> Result<(), End> {
        self.event(event, work, || (construction, ()))
    }

    /// The event of an operation other than a read or a call. Its operands are the last ones.
    fn perform(&mut self, site: usize, operation: &Operation) -> Result<Value, End> {
        let code = self.code;
        let mut operand = || self.operands.pop().expect("the operands are done");
        match operation {
            Operation::Primitive(primitive, _) => {
                let right = operand();
                let left = operand();
                self.primitive(site, *primitive, &left, &right)
            }
            Operation::Length(_) => match operand() {
                Value::Tuple(tuple) => {
                    let fields = tuple.fields.len() as u64;
                    let (work, construction) = prices::length(fields);
                    self.pay(site, work, construction)?;
                    Ok(Value::Natural(Nat::Small(fields)))
                }
                subject => {
                    self.pay(site, prices::length_wrong_kind(subject.contribution()), 0)?;
                    Ok(code.none.clone())
                }
            },
            Operation::Case { tag, .. } => {
                let payload = operand();
                let (work, construction) = prices::case(payload.contribution());
                self.pay(site, work, construction)?;
                Ok(Value::case(*tag, payload))
            }
            Operation::Tuple(sites) => {
                let first = self.operands.len() - sites.len();
                let sum = self.operands[first..].iter().map(|v| u128::from(v.contribution())).sum();
                let (work, construction) = prices::tuple(sum, sites.len() as u64);
                self.pay(site, work, construction)?;
                Ok(Value::tuple(self.operands.drain(first..).collect()))
            }
            Operation::Local(_)
            | Operation::Literal(_)
            | Operation::Let { .. }
            | Operation::Analysis(_)
            | Operation::Call { .. } => unreachable!("handled where the site is evaluated"),
        }
    }

    fn primitive(
        &mut self,
        site: usize,
        primitive: Primitive,
        left: &Value,
        right: &Value,
    ) -> Result<Value, End> {
        let code = self.code;
        match (primitive, left, right) {
            (Primitive::Add, Value::Natural(x), Value::Natural(y)) => {
                let work = prices::add(x.bits(), y.bits());
                let sum = self.event(site, work, || {
                    let sum = x.add(y);
                    (sum.bits(), sum)
                })?;
                Ok(Value::Natural(sum))
            }
            (Primitive::Sub, Value::Natural(x), Value::Natural(y)) => {
                let work = prices::sub(x.bits(), y.bits());
                let difference = self.event(site, work, || {
                    let difference = x.monus(y);
                    (difference.bits(), difference)
                })?;
                Ok(Value::Natural(difference))
            }
            (Primitive::Compare, Value::Natural(x), Value::Natural(y)) => {
                let work = prices::compare(x.bits(), y.bits());
                self.pay(site, work, prices::COMPARE_CONSTRUCTION)?;
                Ok(code.orders[prices::order(x.cmp(y))].clone())
            }
            (Primitive::Get, Value::Tuple(tuple), Value::Natural(i)) => {
                let field = i.as_u64().and_then(|i| tuple.fields.get(usize::try_from(i).ok()?));
                let work = match field {
                    Some(_) => prices::get_inside(i.bits()),
                    None => prices::wrong_kind(left.contribution(), right.contribution()),
                };
                self.pay(site, work, 0)?;
                Ok(field.unwrap_or(&code.none).clone())
            }
            _ => {
                let work = prices::wrong_kind(left.contribution(), right.contribution());
                self.pay(site, work, 0)?;
                Ok(code.none.clone())
            }
        }
    }

    /// The continuation that an analysis selects, with its binder set. None when the subject is
    /// not a case of the choice, and then the analysis itself gives the built-in none.
    fn select(&mut self, analysis: &Analysis, subject: &Value) -> Option<u32> {
        let Value::Case(case) = subject else { return None };
        if self.code.tags[case.tag as usize].choice != analysis.choice {
            return None;
        }
        match analysis.branches.binary_search_by_key(&case.tag, |branch| branch.tag) {
            Ok(i) => {
                let branch = &analysis.branches[i];
                self.slots[self.base + branch.slot as usize] = case.payload.clone();
                Some(branch.body)
            }
            Err(_) => Some(analysis.otherwise.expect("without an else every case has a branch")),
        }
    }

    /// Starts the activation of a paid call on the last `count` operands. Gives its first site.
    fn enter(&mut self, target: u32, count: usize) -> Result<u32, End> {
        let definition = &self.code.definitions[target as usize];
        let first = self.operands.len() - count;
        let body = match &definition.body {
            Entrance::Root(root) => {
                self.open(definition.slots);
                for (i, argument) in self.operands.drain(first..).enumerate() {
                    self.slots[self.base + i] = argument;
                }
                *root
            }
            Entrance::Rules(rules) => {
                let arguments = &self.operands[first..];
                let matches = |rule: &&crate::code::Rule| {
                    rule.head.iter().zip(arguments).all(|(pattern, value)| pattern.matches(value))
                };
                let Some(rule) = rules.iter().find(matches) else {
                    let arguments = self.operands.split_off(first);
                    return Err(End::Failed { definition: target, arguments });
                };
                self.open(definition.slots);
                for (pattern, argument) in rule.head.iter().zip(self.operands.drain(first..)) {
                    if let Some(slot) = pattern.slot {
                        let held = pattern.inside(&argument).expect("the head matches").clone();
                        self.slots[self.base + slot as usize] = held;
                    }
                }
                rule.body
            }
        };
        Ok(body)
    }

    /// Makes room for a new activation. The current one ends here if nothing in it waits.
    fn open(&mut self, slots: usize) {
        match self.waiting.last() {
            None | Some(Waiting::Caller { .. }) => self.slots.truncate(self.base),
            Some(_) => {
                self.waiting.push(Waiting::Caller { base: self.base });
                self.base = self.slots.len();
            }
        }
        self.slots.resize(self.base + slots, Value::Natural(Nat::ZERO));
    }
}
