//! An evaluator for edition 3 of Loom. It takes a start document and prints how the run ended,
//! the result, and what was paid in work and in construction.

#![deny(unsafe_code)]

mod admission;
mod code;
mod document;
mod json;
mod machine;
mod memory;
mod nat;
mod output;
mod prices;
mod value;

use admission::Decision;
use code::Code;
use document::{Refusal, Start};
use json::Document;
use machine::{Axis, End, Machine, Pair, Target, Watch};
use nat::Nat;
use output::Out;
use std::io::{self, Read, Write};
use std::process::ExitCode;
use value::{Tag, Value};

const USAGE: &str = "usage: loom-e3 [options] [FILE]

Runs the start document in FILE, or on standard input, and prints one line of JSON.

  --linked-exact        use the linked-exact observer: check the selected event, and print what
                        it paid and what was available right after it (default: ordinary)
  --memory-limit MIB    stop the run when it holds this much memory (default: 4096)
  --result-limit MIB    leave out a result whose text is longer than this (default: 1024)

Exit codes: 0 the run ended or has a report before entry, 1 the command or a file failed,
2 the document is refused, 3 one of the two limits was reached.";

struct Options {
    linked_exact: bool,
    memory_limit: usize,
    result_limit: u64,
    file: Option<String>,
}

fn options() -> Result<Options, String> {
    let mut options =
        Options { linked_exact: false, memory_limit: 4096 << 20, result_limit: 1024 << 20, file: None };
    let mut arguments = std::env::args().skip(1);
    while let Some(argument) = arguments.next() {
        let mut mebibytes = || {
            let number = arguments.next().and_then(|n| n.parse::<u32>().ok());
            number.ok_or(format!("{argument} needs a number of MiB"))
        };
        match argument.as_str() {
            "--linked-exact" => options.linked_exact = true,
            "--memory-limit" => options.memory_limit = (mebibytes()? as usize) << 20,
            "--result-limit" => options.result_limit = u64::from(mebibytes()?) << 20,
            "--help" => return Err(USAGE.to_string()),
            _ if argument.starts_with("--") || options.file.is_some() => {
                return Err(format!("unexpected argument {argument}\n{USAGE}"))
            }
            _ => options.file = Some(argument),
        }
    }
    Ok(options)
}

fn main() -> ExitCode {
    let options = match options() {
        Ok(options) => options,
        Err(message) => {
            eprintln!("{message}");
            return ExitCode::from(1);
        }
    };
    let mut bytes = Vec::new();
    let read = match &options.file {
        Some(file) => std::fs::read(file).map(|read| bytes = read),
        None => io::stdin().read_to_end(&mut bytes).map(|_| ()),
    };
    let done = read.and_then(|()| match evaluate(&bytes, &options) {
        Ok((complete, line)) => {
            io::stdout().write_all(&line)?;
            io::stdout().flush()?;
            Ok(if complete { 0 } else { 3 })
        }
        Err(refusal) => {
            eprintln!("{refusal}");
            Ok(2)
        }
    });
    ExitCode::from(done.unwrap_or_else(|error| {
        eprintln!("{error}");
        1
    }))
}

/// The line to print, and whether it is the whole answer.
fn evaluate(bytes: &[u8], options: &Options) -> Result<(bool, Vec<u8>), Refusal> {
    let document = Document::read(bytes)
        .map_err(|error| Refusal::Reader { byte: error.byte, what: error.what })?;
    let start = Start::read(document.root())?;
    let choices = match admission::decide(&start, options.linked_exact)? {
        Decision::Enter(choices) => choices,
        Decision::Report(report) => {
            let report = report.to_out(start.program);
            return Ok((true, line(vec![("end", Out::Text("pre-entry")), ("report", report)], &[])));
        }
    };
    let (Some(work), Some(construction), Some(input)) =
        (start.work.clone(), start.construction.clone(), start.input)
    else {
        unreachable!("a missing limit or an unadmitted handle is a ground")
    };
    let code = Code::new(&start, &choices, input);
    let selected = options.linked_exact.then(|| start.selected()).flatten();
    let scheduled = start.interruption.as_ref().map(|interruption| {
        let target = Target { event: interruption.event, visit: interruption.visit.clone() };
        (target, interruption.after)
    });
    let watch = Watch::new(&code, selected, scheduled);
    let grant = (work.clone(), construction.clone());
    let outcome = Machine::run(&code, watch, grant, options.memory_limit);

    let (work_left, construction_left) = &outcome.available;
    let paid = (work.monus(work_left), construction.monus(construction_left));
    let mut members = vec![(
        "paid",
        Out::Object(vec![
            ("work", Out::Number(paid.0)),
            ("construction", Out::Number(paid.1)),
        ]),
    )];
    if options.linked_exact {
        let zero = (Nat::ZERO, Nat::ZERO);
        let (debit, available) = match &outcome.sample {
            Some((debit, available)) => (debit, available),
            None => (&zero, &outcome.available),
        };
        members.push(("selected_debit", pair(debit)));
        members.push(("available", pair(available)));
    }
    let mut room = options.result_limit;
    let mut fits = |values: &[Value]| values.iter().all(|v| v.fits(&mut room, &code.tags).is_ok());
    let mut complete = true;
    let end = match &outcome.end {
        End::Returned(value) => {
            complete = fits(std::slice::from_ref(value));
            if complete {
                members.push(("result", Out::Content(value)));
            }
            "returned"
        }
        End::Failed { definition, arguments } => {
            complete = fits(arguments);
            if complete {
                let payload = Out::Object(vec![
                    ("definition", Out::Text(start.definitions[*definition as usize].name)),
                    ("arguments", Out::List(arguments.iter().map(Out::Content).collect())),
                ]);
                let failure = vec![("held", Out::List(vec![])), ("payload", payload)];
                members.push(("failure", Out::Object(failure)));
            }
            "failed"
        }
        End::Cut(axis) => {
            let axis = match axis {
                Axis::Work => "work",
                Axis::Construction => "construction",
            };
            members.push(("stop", Out::Object(vec![("axis", Out::Text(axis))])));
            "cut"
        }
        End::Interrupted => {
            let cause = start.interruption.as_ref().map_or("", |interruption| interruption.cause);
            members.push(("stop", Out::Object(vec![("cause", Out::Text(cause))])));
            "interrupted"
        }
        End::OutOfMemory => {
            complete = false;
            "memory-limit"
        }
    };
    if !complete {
        members.push(("incomplete", Out::Text(INCOMPLETE)));
    }
    members.push(("end", Out::Text(end)));
    Ok((complete, line(members, &code.tags)))
}

const INCOMPLETE: &str = "a limit of this program was reached, see the options";

fn line(members: Vec<(&'static str, Out)>, tags: &[Tag]) -> Vec<u8> {
    let mut line = Vec::new();
    let written = Out::Object(members).write(&mut line, tags);
    written.expect("writing to memory does not fail");
    line.push(b'\n');
    line
}

fn pair((work, construction): &Pair) -> Out<'static> {
    Out::List(vec![Out::Number(work.clone()), Out::Number(construction.clone())])
}
