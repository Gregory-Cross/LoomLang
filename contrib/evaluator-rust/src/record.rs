//! The event record of a start (EDITION.md E3-d, E3-e and E3-h): a line of JSON for each event and
//! a last one for the result, or a single line for the report of a start that is not entered.
//!
//! A line names every value that it speaks of and says which event supplied it. The plain run in
//! `machine.rs` keeps none of that, so the record has a run of its own here.
//!
//! So far this run knows three events: the entry, the read of a parameter and the read of a
//! literal. A start that needs more gives `Missing` and no line at all, never a part of a record.

use crate::admission::{Choices, Report};
use crate::code::Code;
use crate::document::{After, Body, Content, Form, Interruption, Profile, Rule, Start, Target};
use crate::machine::Pair;
use crate::nat::Nat;
use crate::output::{pair, Members, Out};
use crate::value::Tag;
use std::io::{self, Write};

/// How many bytes a record may have.
const LONGEST: usize = 1 << 30;

#[derive(Clone, Copy, PartialEq)]
pub enum Observer {
    Ordinary,
    LinkedExact,
}

impl Observer {
    pub fn from_name(name: &str) -> Option<Observer> {
        [Observer::Ordinary, Observer::LinkedExact].into_iter().find(|o| o.name() == name)
    }

    fn name(self) -> &'static str {
        match self {
            Observer::Ordinary => "ordinary",
            Observer::LinkedExact => "linked-exact",
        }
    }
}

/// What this program cannot write yet.
pub struct Missing(pub String);

fn missing<T>(what: impl Into<String>) -> Result<T, Missing> {
    Err(Missing(what.into()))
}

/// The record of a start with one ground against its entry.
pub fn report(start: &Start, observer: Observer, report: &Report) -> Result<Vec<u8>, Missing> {
    let mut lines = Lines { start, observer, tags: &[], bytes: Vec::new() };
    lines.add("pre-entry", vec![("report", report.to_out(start.program))])?;
    Ok(lines.bytes)
}

/// The record of a run.
pub fn run(start: &Start, choices: &Choices, observer: Observer) -> Result<Vec<u8>, Missing> {
    let (Some(work), Some(construction), Some(input)) =
        (&start.work, &start.construction, start.input)
    else {
        unreachable!("a missing limit or an unadmitted handle is a ground")
    };
    let code = Code::new(start, choices, input);
    let grant = (work.clone(), construction.clone());
    let mut context = Vec::new();
    let written = start_context(start, choices, input, &grant).write(&mut context, &[]);
    written.expect("a list of bytes takes everything");
    let mut run = Run {
        start,
        context: String::from_utf8(context).expect("the document is UTF-8"),
        selected: if observer == Observer::LinkedExact { start.selected() } else { None },
        lines: Lines { start, observer, tags: &code.tags, bytes: Vec::new() },
        available: grant.clone(),
        paid: (Nat::ZERO, Nat::ZERO),
        grant,
        commits: 0,
        visits: vec![0; start.sites.len() + 1],
        sample: None,
    };

    let entry = &start.definitions[start.entry];
    let Body::Root(root) = entry.body else { unreachable!("the entry is not defined by rules") };
    let parameter = format!("{}.{}", entry.name, entry.parameters[0]);
    // The Commit of the entry, the first one, binds the parameter.
    let bound = || {
        vec![
            ("binder", Out::Text(&parameter)),
            ("bound_by_commit", Out::Number(Nat::Small(1))),
            ("reference", reference(start, input)),
        ]
    };
    run.event(Event {
        number: start.top_entry(),
        name: "entry",
        activation: None,
        source: vec![
            ("binder", Out::Text(&parameter)),
            ("handle", Out::Text(start.handle)),
            ("reference", reference(start, input)),
        ],
        stage: vec![
            ("activation", Out::Number(Nat::Small(1))),
            ("definition", Out::Text(entry.name)),
            ("bindings", Out::List(vec![Out::Object(bound())])),
        ],
    })?;
    let (name, source, value) = match start.sites[root].form {
        // Nothing but the parameter is in scope here.
        Form::Local { .. } => ("local", bound(), input),
        Form::Literal(value) => {
            let label = Out::Text(start.pool[value].label);
            ("literal", vec![("literal", label), ("reference", reference(start, value))], value)
        }
        _ => {
            let (definition, occurrence) = start.names(root);
            return missing(format!("the site {definition}.{occurrence} is no local or literal"));
        }
    };
    run.event(Event {
        number: root,
        name,
        activation: Some(1),
        source,
        stage: vec![("reference", reference(start, value))],
    })?;
    let result = code.constants[value].as_ref().expect("the input and the literals are roots");
    run.project("result", Out::Content(result), accesses(start, observer, value))?;
    Ok(run.lines.bytes)
}

fn is_zero(start: &Start, value: usize) -> bool {
    matches!(start.pool[value].content, Content::Natural(Nat::Small(0)))
}

/// The name of a catalogue value (E3-c).
fn reference<'t>(start: &Start<'t>, value: usize) -> Out<'t> {
    match is_zero(start, value) {
        true => Out::List(vec![Out::Text("canonical"), Out::Text("natural-zero")]),
        false => Out::Text(start.pool[value].label),
    }
}

/// An event by its place and its visit, as a document writes it.
fn triple<'t>((definition, occurrence): (&'t str, &'t str), visit: &Nat) -> Out<'t> {
    Out::List(vec![Out::Text(definition), Out::Text(occurrence), Out::Number(visit.clone())])
}

/// What every event line repeats: the context of the document, and what E3-e puts beside it.
fn start_context<'t>(
    start: &'t Start,
    choices: &Choices<'t>,
    input: usize,
    (work, construction): &Pair,
) -> Out<'t> {
    let (definition, occurrence, visit) = &start.selection;
    let schedule = match &start.interruption {
        None => Out::Text("no-external-interruption"),
        Some(Interruption { target, after, cause }) => {
            let after = match after {
                After::BeforeQuote => "before-quote",
                After::Hold => "hold",
                After::Commit => "commit",
            };
            Out::Object(vec![
                ("selection", triple(start.names(target.event), &target.visit)),
                ("after", Out::Text(after)),
                ("cause", Out::Text(cause)),
            ])
        }
    };
    let grant = vec![("W", Out::Number(work.clone())), ("C", Out::Number(construction.clone()))];
    let descriptors = vec![
        ("canonical", Out::Text("K0")),
        ("hash", Out::Text("H0")),
        ("profile", Out::Text(start.profile.name())),
    ];
    let counts = choices.counts().map(|(name, count)| (name, Out::Number(count.clone())));
    let mut context = vec![
        ("admission", Out::Text(start.admission)),
        ("admission_map", Out::Text(start.admission_map)),
        ("admitted_input", reference(start, input)),
        ("build", Out::Text(start.build)),
        ("choices", Out::Object(counts.collect())),
        ("descriptors", Out::Object(descriptors)),
        ("entry", Out::Text(start.definitions[start.entry].name)),
        ("export", Out::Text(start.export)),
        ("grant", Out::Object(grant)),
        ("offered", Out::List(vec![Out::Text(start.handle)])),
        ("program", Out::Text(start.program)),
        ("schedule", schedule),
        ("scope", Out::Text("serial-root")),
        ("selection", triple((definition, occurrence), visit)),
    ];
    // Every natural of the catalogue is seeded, whether a root reaches it or not (E3-c).
    if let Some(zero) = (0..start.pool.len()).find(|value| is_zero(start, *value)) {
        context.push(("canonical_zero", reference(start, zero)));
    }
    if start.profile == Profile::A3b {
        let mut effects = Vec::new();
        let mut coverage = Vec::new();
        for definition in &start.definitions {
            let Body::Rules(rules) = &definition.body else { continue };
            if rules.iter().any(Rule::is_unconditional) {
                coverage.push((definition.name, Out::Text("all-variable-head")));
            } else {
                coverage.push((definition.name, Out::Text("coverage-unestablished")));
                effects = vec![Out::Text("unmatched-call")];
            }
        }
        let manifest = vec![
            ("head_coverage", Out::Object(coverage)),
            ("possible_effects", Out::List(effects)),
        ];
        context.push(("meaning_manifest", Out::Object(manifest)));
    }
    Out::Object(context)
}

/// The reads that show a value in full: its text from left to right, a shared part each time.
fn accesses<'t>(start: &Start<'t>, observer: Observer, value: usize) -> Vec<Out<'t>> {
    let access = |access: &'static str, value: usize, more: Members<'t>| {
        let mut members = vec![
            ("access", Out::Text(access)),
            ("phase", Out::Text("Projection")),
            ("observer", Out::Text(observer.name())),
            ("reference", reference(start, value)),
        ];
        members.extend(more);
        Out::Object(members)
    };
    let mut reads = Vec::new();
    // The values from the outermost to the one being read, with the slots of each still to come.
    let mut open = Vec::new();
    let mut next = Some(value);
    loop {
        if let Some(value) = next {
            let content = &start.pool[value].content;
            let header = match content {
                Content::Natural(_) => "natural-payload",
                Content::Tuple(_) | Content::Case { .. } => "construction-header",
            };
            reads.push(access(header, value, vec![]));
            open.push((value, content.parts().iter().enumerate()));
        }
        let Some((holder, slots)) = open.last_mut() else { return reads };
        next = slots.next().map(|(i, part)| {
            let slot = vec![
                ("position", Out::Number((i + 1).into())),
                ("obtained_reference", reference(start, *part)),
            ];
            reads.push(access("construction-slot", *holder, slot));
            *part
        });
        if next.is_none() {
            open.pop();
        }
    }
}

/// An event that costs one work and nothing else.
struct Event<'a> {
    /// The number of its site, or the one of the top entry.
    number: usize,
    name: &'static str,
    /// The activation in which it stands. The entry comes before all of them.
    activation: Option<u64>,
    source: Members<'a>,
    /// What its Stage has, and so its publication.
    stage: Members<'a>,
}

struct Run<'a, 't> {
    start: &'a Start<'t>,
    /// The start_context, the same in every line.
    context: String,
    /// The event that linked-exact samples.
    selected: Option<Target>,
    lines: Lines<'a, 't>,
    grant: Pair,
    available: Pair,
    paid: Pair,
    /// How many events have paid.
    commits: u64,
    /// How often each event was reached.
    visits: Vec<u64>,
    /// The debit of the selected event and what was left right after it.
    sample: Option<(Pair, Pair)>,
}

impl Run<'_, '_> {
    /// Pays an event and writes its line.
    fn event(&mut self, event: Event) -> Result<(), Missing> {
        self.visits[event.number] += 1;
        let visit = self.visits[event.number];
        let reached =
            |target: &Target| target.event == event.number && target.visit == Nat::Small(visit);
        if self.start.interruption.as_ref().is_some_and(|i| reached(&i.target)) {
            return missing("the schedule stops this run");
        }
        if !self.available.0.covers(1) {
            return missing("the grant cuts this run");
        }
        let debit = (Nat::Small(1), Nat::ZERO);
        let before = self.available.clone();
        self.available.0.take(1);
        self.paid.0 = self.paid.0.add(&debit.0);
        self.commits += 1;
        if self.selected.as_ref().is_some_and(reached) {
            self.sample = Some((debit.clone(), self.available.clone()));
        }

        let number = |number: u64| Out::Number(Nat::Small(number));
        let (definition, occurrence) = self.start.names(event.number);
        let place = [
            ("definition", Out::Text(definition)),
            ("occurrence", Out::Text(occurrence)),
            ("site", Out::Name(format!("{definition}.{occurrence}"))),
            ("visit", number(visit)),
        ];
        let mut paid_event = place.to_vec();
        // The Commit of the entry makes activation 1.
        paid_event.push(("activation", number(event.activation.unwrap_or(1))));
        paid_event.push(("commit_ordinal", number(self.commits)));

        let hold = vec![("pair", pair(&debit)), ("unreserved", pair(&self.available))];
        let commit = vec![
            ("debit", pair(&debit)),
            ("paid_event", Out::Object(paid_event.clone())),
            ("publication", Out::Object(event.stage.clone())),
        ];
        let fragments = vec![
            fragment("Quote", vec![("requested", pair(&debit))]),
            fragment("WorkCheck", vec![("affordable", Out::Truth(true))]),
            fragment("FullHold", hold),
            fragment("Stage", event.stage),
            fragment("Commit", commit),
        ];

        let nothing = || Out::List(vec![]);
        let zero = || pair(&(Nat::ZERO, Nat::ZERO));
        let mut members = place.to_vec();
        members.extend([
            ("start_context", Out::Written(&self.context)),
            ("activation", event.activation.map_or(Out::Null, number)),
            ("event", Out::Text(event.name)),
            ("source", Out::Object(event.source)),
            ("initial", pair(&self.grant)),
            ("balances_before", pair(&before)),
            ("requested", pair(&debit)),
            ("deficits", zero()),
            ("settled", pair(&self.available)),
            ("attempted_debit", pair(&debit)),
            ("debit_attempted", Out::Truth(true)),
            ("event_debit", pair(&debit)),
            ("latest_debit", pair(&debit)),
            ("committed_prefix_before", number(self.commits - 1)),
            ("committed_prefix_after", number(self.commits)),
            ("committed_pair", pair(&self.paid)),
            ("fragments", Out::List(fragments)),
            ("holds_reached", Out::List(vec![pair(&debit)])),
            ("holds_released", nothing()),
            ("holds_consumed", Out::List(vec![pair(&debit)])),
            ("outstanding", zero()),
            ("held_account", nothing()),
            ("request_prefix", nothing()),
            ("trail_prefix", nothing()),
            ("pending_arguments", nothing()),
            ("phase", Out::Text("Commit")),
            ("terminal", Out::Object(vec![("commit", Out::Object(paid_event))])),
        ]);
        self.lines.add("private-event", members)
    }

    /// The last line: how the run ended, and the reads that show it.
    fn project(
        &mut self,
        end: &'static str,
        shown: Out,
        accesses: Vec<Out>,
    ) -> Result<(), Missing> {
        let mut projection = vec![
            (end, shown),
            ("public_actions", Out::List(vec![])),
            ("later_readable_state", Out::Object(vec![])),
        ];
        if self.lines.observer == Observer::LinkedExact {
            let unpaid = ((Nat::ZERO, Nat::ZERO), self.available.clone());
            let (debit, available) = self.sample.as_ref().unwrap_or(&unpaid);
            projection.push(("selected_debit", pair(debit)));
            projection.push(("available", pair(available)));
        }
        let members = vec![
            ("projection", Out::Object(projection)),
            ("private_projection_accesses", Out::List(accesses)),
        ];
        self.lines.add("public-projection", members)
    }
}

/// A phase of an event with its members.
fn fragment<'a>(phase: &'static str, mut members: Members<'a>) -> Out<'a> {
    members.push(("phase", Out::Text(phase)));
    Out::Object(members)
}

/// The lines so far. They are kept until the record is whole.
struct Lines<'a, 't> {
    start: &'a Start<'t>,
    observer: Observer,
    tags: &'a [Tag<'t>],
    bytes: Vec<u8>,
}

impl Lines<'_, '_> {
    fn add(&mut self, kind: &'static str, members: Members) -> Result<(), Missing> {
        let mut line = vec![
            ("batch", Out::Text(self.start.batch)),
            ("start", Out::Text(self.start.name)),
            ("observer", Out::Text(self.observer.name())),
            ("kind", Out::Text(kind)),
        ];
        line.extend(members);
        let mut end = Bounded(&mut self.bytes);
        match Out::Object(line).write(&mut end, self.tags).and_then(|()| end.write_all(b"\n")) {
            Ok(()) => Ok(()),
            Err(_) => missing(format!("the record has more than {LONGEST} bytes")),
        }
    }
}

/// Takes bytes until there are too many. A label can be long, and a line can repeat it often.
struct Bounded<'a>(&'a mut Vec<u8>);

impl Write for Bounded<'_> {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        if bytes.len() > LONGEST - self.0.len() {
            return Err(io::ErrorKind::WriteZero.into());
        }
        self.0.extend_from_slice(bytes);
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}
