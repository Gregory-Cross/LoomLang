//! The event record of a start (EDITION.md E3-d, E3-e and E3-h): a line of JSON for each event and
//! a last one for the result, or a single line for the report of a start that is not entered.
//!
//! A line names every value that it speaks of and says which event supplied it. The plain run in
//! `machine.rs` keeps none of that, so the record has a run of its own here. That run does not know
//! everything yet. A start that needs more gives `Missing` and no line at all, never a part of a
//! record.

mod ledger;
mod lines;
mod run;
mod sizing;
mod values;

use crate::admission::{Choices, Report};
use crate::document::{After, Body, Interruption, Profile, Rule, Start};
use crate::machine::Pair;
use crate::nat::Nat;
use crate::output::Out;
use ledger::Ledger;
use lines::Lines;
use run::Run;
use values::Values;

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

fn missing<T, E: From<Missing>>(what: impl Into<String>) -> Result<T, E> {
    Err(Missing(what.into()).into())
}

/// The record of a start with one ground against its entry.
pub fn report(start: &Start, observer: Observer, report: &Report) -> Result<Vec<u8>, Missing> {
    let mut lines = Lines::new(start, observer);
    lines.add("pre-entry", vec![("report", report.to_out(start.program))])?;
    Ok(lines.into_bytes())
}

/// The record of a run.
pub fn run(start: &Start, choices: &Choices, observer: Observer) -> Result<Vec<u8>, Missing> {
    let (Some(work), Some(construction), Some(input)) =
        (&start.work, &start.construction, start.input)
    else {
        unreachable!("a missing limit or an unadmitted handle is a ground")
    };
    let grant = (work.clone(), construction.clone());
    let values = Values::new(start);
    let context = start_context(start, choices, &values, input, &grant);
    let ledger = Ledger::new(start, observer, &context, grant);
    Run::new(start, choices, values, ledger).record(input)
}

/// An event by its place and its visit, as a document writes it.
fn triple<'t>((definition, occurrence): (&'t str, &'t str), visit: &Nat) -> Out<'t> {
    Out::List(vec![Out::Text(definition), Out::Text(occurrence), Out::Number(visit.clone())])
}

/// What every event line repeats: the context of the document, and what E3-e puts beside it.
fn start_context<'t>(
    start: &'t Start,
    choices: &Choices<'t>,
    values: &Values<'_, 't>,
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
        ("admitted_input", values.name(input)),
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
    if let Some(zero) = (0..start.pool.len()).find(|value| values.is_zero(*value)) {
        context.push(("canonical_zero", values.name(zero)));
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
