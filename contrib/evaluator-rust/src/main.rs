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
mod record;
mod value;

use admission::Decision;
use code::Code;
use document::{Refusal, Start};
use json::Document;
use machine::{Axis, End, Machine, Outcome, Watch};
use nat::Nat;
use output::{pair, Members, Out};
use record::{Observer, TooLong};
use std::cmp::Ordering;
use std::ffi::OsString;
use std::io::{self, BufWriter, Read, Write};
use std::process::ExitCode;
use value::{Tag, Value};

const USAGE: &str = "usage: loom-e3 [options] [FILE]
       loom-e3 KEY OBSERVER program-stdin BYTES

Runs the start document in FILE, or on standard input, and prints one line of JSON.

  --linked-exact        use the linked-exact observer: check the selected event, and print what
                        it paid and what was available right after it (default: ordinary)
  --memory-limit MIB    stop the run when it holds this much memory (default: 4096)
  --result-limit MIB    leave out a result whose text is longer than this (default: 1024)

The second form is that of the tests of edition 3. It prints the event record of the document on
standard input, which has exactly BYTES bytes. OBSERVER is ordinary or linked-exact, and KEY is
not used. A record that is longer than 1024 MiB is not printed, not even a part of it.

Standard output has to be open for writing. If a write to it fails midway, a part of the answer or
of the record can be left there, with exit code 1.

Exit codes: 0 the run ended or has a report before entry, 1 the command, a file or a write failed,
2 the document is refused, or BYTES is not its number of bytes in plain digits, 3 one of the three
limits was reached, or the memory was too small for the record.";

struct Options {
    linked_exact: bool,
    memory_limit: usize,
    result_limit: u64,
    file: Option<OsString>,
}

enum Failure {
    /// The command line, a file or a stream.
    Command(String),
    Refused(String),
    /// The record is not printed, because it is too long.
    TooLong,
}

impl From<io::Error> for Failure {
    fn from(error: io::Error) -> Failure {
        Failure::Command(error.to_string())
    }
}

impl From<Refusal> for Failure {
    fn from(refusal: Refusal) -> Failure {
        Failure::Refused(refusal.to_string())
    }
}

impl From<TooLong> for Failure {
    fn from(_: TooLong) -> Failure {
        Failure::TooLong
    }
}

fn main() -> ExitCode {
    if std::env::args_os().any(|argument| argument == "--help") {
        let _ = writeln!(io::stdout(), "{USAGE}");
        return ExitCode::SUCCESS;
    }
    let done = match record_options() {
        Some((observer, bytes)) => record(observer, &bytes).map(|()| true),
        None => options().and_then(|options| run(&options)),
    };
    let (code, message) = match done {
        Ok(true) => return ExitCode::SUCCESS,
        Ok(false) => return ExitCode::from(3),
        Err(Failure::Command(message)) => (1, message),
        Err(Failure::Refused(message)) => (2, message),
        Err(Failure::TooLong) => {
            (3, format!("no record: it would have more than {} bytes", record::LONGEST))
        }
    };
    // Nobody may be listening, and the exit code says the same.
    let _ = writeln!(io::stderr(), "{message}");
    ExitCode::from(code)
}

/// The observer and the number of bytes, if the command line asks for the event record.
fn record_options() -> Option<(Observer, String)> {
    let arguments: Vec<_> = std::env::args_os().skip(1).collect();
    let [_, observer, way, bytes] = &arguments[..] else { return None };
    let observer = Observer::from_name(observer.to_str()?)?;
    (way == "program-stdin").then(|| (observer, bytes.to_string_lossy().into_owned()))
}

/// Standard output. Rust's own says nothing when it is only open for reading.
#[cfg(unix)]
fn output() -> io::Result<impl Write> {
    use std::os::fd::AsFd;
    Ok(std::fs::File::from(io::stdout().as_fd().try_clone_to_owned()?))
}

/// Standard output as Rust has it. Without that a Windows console does not show signs like ⟨.
#[cfg(not(unix))]
fn output() -> io::Result<impl Write> {
    Ok(io::stdout().lock())
}

/// The bytes of standard input, if there are as many as BYTES says.
fn exactly(bytes: &str) -> Result<Vec<u8>, Failure> {
    // Rust also reads a number with a plus or with zeros in front, but it does not write one so.
    let Some(wanted) = bytes.parse().ok().filter(|wanted: &u64| wanted.to_string() == bytes) else {
        let message = format!("BYTES has to be a plain number below 2^64, not \"{bytes}\"");
        return Err(Failure::Refused(message));
    };
    let mut text = Vec::new();
    // One more shows that there are too many. The input may be endless.
    let found = io::stdin().take(wanted.saturating_add(1)).read_to_end(&mut text)? as u64;
    match found.cmp(&wanted) {
        Ordering::Equal => Ok(text),
        Ordering::Less => {
            Err(Failure::Refused(format!("{found} bytes on standard input, not {wanted}")))
        }
        Ordering::Greater => {
            Err(Failure::Refused(format!("more than {wanted} bytes on standard input")))
        }
    }
}

/// Prints the event record of the document on standard input. It begins only when the record is whole,
/// but a write that fails midway leaves a part.
fn record(observer: Observer, bytes: &str) -> Result<(), Failure> {
    // First the output, since the exit after a failed allocation asks for the buffer of Rust's own.
    let mut out = output()?;
    memory::end_when_exhausted();
    let text = exactly(bytes)?;
    let document = Document::read(&text).map_err(Refusal::Reader)?;
    let start = Start::read(document.root())?;
    let parts = match admission::decide(&start, observer == Observer::LinkedExact)? {
        Decision::Report(report) => record::report(&start, observer, &report)?,
        Decision::Enter(choices) => record::run(&start, &choices, observer)?,
    };
    for part in &parts {
        out.write_all(part)?;
    }
    Ok(out.flush()?)
}

fn options() -> Result<Options, Failure> {
    let mut options = Options {
        linked_exact: false,
        memory_limit: 4096 << 20,
        result_limit: 1024 << 20,
        file: None,
    };
    let mut arguments = std::env::args_os().skip(1);
    while let Some(argument) = arguments.next() {
        // An argument that is not Unicode can only be the name of a file.
        let name = argument.to_str().unwrap_or_default();
        let mut mebibytes = || {
            let number = arguments.next().and_then(|number| number.to_str()?.parse::<u32>().ok());
            number.ok_or(Failure::Command(format!("{name} needs a number of MiB")))
        };
        match name {
            "--linked-exact" => options.linked_exact = true,
            "--memory-limit" => options.memory_limit = (mebibytes()? as usize) << 20,
            "--result-limit" => options.result_limit = u64::from(mebibytes()?) << 20,
            _ if name.starts_with("--") || options.file.is_some() => {
                return Err(Failure::Command(USAGE.to_string()))
            }
            _ => options.file = Some(argument),
        }
    }
    Ok(options)
}

/// Prints the answer. Says whether it is the whole answer.
fn run(options: &Options) -> Result<bool, Failure> {
    let mut bytes = Vec::new();
    match &options.file {
        Some(file) => bytes = std::fs::read(file)?,
        None => _ = io::stdin().read_to_end(&mut bytes)?,
    }
    let document = Document::read(&bytes).map_err(Refusal::Reader)?;
    let start = Start::read(document.root())?;
    let choices = match admission::decide(&start, options.linked_exact)? {
        Decision::Enter(choices) => choices,
        Decision::Report(report) => {
            let report = report.to_out(start.program);
            print(vec![("end", Out::Text("pre-entry")), ("report", report)], &[])?;
            return Ok(true);
        }
    };
    let (Some(work), Some(construction), Some(input)) =
        (&start.work, &start.construction, start.input)
    else {
        unreachable!("a missing limit or an unadmitted handle is a ground")
    };
    let code = Code::new(&start, &choices, input);
    let grant = (work.clone(), construction.clone());
    let selected = if options.linked_exact { start.selected() } else { None };
    let scheduled = start.interruption.as_ref().map(|i| (i.target.clone(), i.after));
    let watch = Watch::new(&code, selected, scheduled);
    let outcome = Machine::run(&code, watch, grant, options.memory_limit);

    let mut members = Vec::new();
    let (work_left, construction_left) = &outcome.available;
    let paid = vec![
        ("work", Out::Number(work.monus(work_left))),
        ("construction", Out::Number(construction.monus(construction_left))),
    ];
    members.push(("paid", Out::Object(paid)));
    if options.linked_exact {
        let nothing = (Nat::ZERO, Nat::ZERO);
        let unpaid = (nothing, outcome.available.clone());
        let (debit, available) = outcome.sample.as_ref().unwrap_or(&unpaid);
        members.push(("selected_debit", pair(debit)));
        members.push(("available", pair(available)));
    }
    let complete = add_end(&mut members, &outcome, &start, &code, options.result_limit);
    if !complete {
        members.push(("incomplete", Out::Text("this program reached a limit of its own")));
    }
    print(members, &code.tags)?;
    Ok(complete)
}

/// Adds how the run ended and what belongs to that end. Says whether everything is there.
fn add_end<'a>(
    members: &mut Members<'a>,
    outcome: &'a Outcome,
    start: &'a Start,
    code: &'a Code<'a>,
    result_limit: u64,
) -> bool {
    let mut room = result_limit;
    let mut fits = |value: &Value| value.fits(&mut room, &code.tags).is_ok();
    let mut complete = true;
    let end = match &outcome.end {
        End::Returned(value) => {
            complete = fits(value);
            if complete {
                members.push(("result", Out::Content(value)));
            }
            "returned"
        }
        End::Failed { definition, arguments } => {
            complete = arguments.iter().all(fits);
            if complete {
                let payload = vec![
                    ("definition", Out::Text(start.definitions[*definition as usize].name)),
                    ("arguments", Out::List(arguments.iter().map(Out::Content).collect())),
                ];
                let failure = vec![("held", Out::List(vec![])), ("payload", Out::Object(payload))];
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
    members.push(("end", Out::Text(end)));
    complete
}

fn print(members: Members, tags: &[Tag]) -> io::Result<()> {
    let mut out = BufWriter::new(output()?);
    Out::Object(members).write(&mut out, tags)?;
    out.write_all(b"\n")?;
    out.flush()
}
