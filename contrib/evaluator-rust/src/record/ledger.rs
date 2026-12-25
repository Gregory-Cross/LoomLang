//! What a recorded run pays, and the lines that say so (EDITION.md E3-e and E3-h).

use super::lines::{Lines, Parts};
use super::sizing::Sizing;
use super::{Observer, TooLong};
use crate::document::{After, Interruption, Start, Target};
use crate::machine::Pair;
use crate::nat::Nat;
use crate::output::{pair, Members, Out};

pub fn number(number: u64) -> Out<'static> {
    Out::Number(Nat::Small(number))
}

/// The members that name a site, or the top entry.
pub fn site_object<'t>(start: &Start<'t>, event: usize) -> Members<'t> {
    let (definition, occurrence) = start.names(event);
    vec![
        ("definition", Out::Text(definition)),
        ("occurrence", Out::Text(occurrence)),
        ("site", Out::Name(format!("{definition}.{occurrence}"))),
    ]
}

/// Why a run goes no further, with the stop object of its last event, if that has one.
pub enum Halt<'t> {
    /// The grant has too little of this, which is work or construction.
    Cut(&'static str, Out<'t>),
    /// The schedule stops it for this cause.
    Interrupted(&'t str, Out<'t>),
    /// No rule of this definition matches these arguments.
    Failed {
        definition: usize,
        arguments: Vec<usize>,
    },
    TooLong,
}

impl From<TooLong> for Halt<'_> {
    fn from(_: TooLong) -> Self {
        Halt::TooLong
    }
}

/// The open frames, each list from the outermost to the innermost.
#[derive(Default)]
pub struct Pending<'a> {
    /// Those of calls.
    pub arguments: Vec<Out<'a>>,
    /// Those of Add, Sub, Compare, get and length.
    pub primitives: Vec<Out<'a>>,
    /// Those of tuples and cases.
    pub construction: Vec<Out<'a>>,
}

/// An event that has paid.
#[derive(Clone, Copy)]
pub struct Paid {
    /// The number of its site, or the one of the top entry.
    event: usize,
    visit: u64,
    activation: u64,
    /// Its number among the Commits, from one.
    commit: u64,
}

impl Paid {
    pub fn to_out<'t>(self, start: &Start<'t>) -> Out<'t> {
        let mut members = site_object(start, self.event);
        members.push(("visit", number(self.visit)));
        members.push(("activation", number(self.activation)));
        members.push(("commit_ordinal", number(self.commit)));
        Out::Object(members)
    }
}

/// What an event has of its own. The rest of its line follows from the account.
pub struct Event<'a> {
    /// Work and construction.
    pub price: (u128, u64),
    pub check: Check,
    pub source: Members<'a>,
    /// What its Quote has beside the request.
    pub quote: Members<'a>,
    /// For an Add or a Sub of two naturals.
    pub sizing: Option<Sizing<'a>>,
    /// The test of an index, for a get of a tuple by a natural.
    pub position_check: Option<Members<'a>>,
    /// What its Stage has, and so its publication.
    pub stage: Members<'a>,
    /// The route of an Add, a Sub or a Compare, and where its result comes from.
    pub primitive: Option<(&'static str, Out<'a>)>,
}

/// What is tested before the hold: the work alone, or both parts of the price.
pub enum Check {
    Work,
    Pair,
}

impl Default for Event<'_> {
    /// An event that costs one work.
    fn default() -> Self {
        Event {
            price: (1, 0),
            check: Check::Work,
            source: vec![],
            quote: vec![],
            sizing: None,
            position_check: None,
            stage: vec![],
            primitive: None,
        }
    }
}

/// What the line of an event says of the phases that it reaches.
struct Phases<'a> {
    fragments: Vec<Out<'a>>,
    requested: Out<'a>,
    deficits: Out<'a>,
    holds_reached: Vec<Out<'a>>,
    holds_released: Vec<Out<'a>>,
    end: End,
}

/// How far an event comes.
#[derive(Clone, Copy, PartialEq)]
enum End {
    Commit,
    /// This check finds too little of this.
    Refusal {
        axis: &'static str,
        check: &'static str,
    },
    /// The schedule stops it earlier.
    HostStop,
}

impl End {
    /// The phase that the line names.
    fn phase(self) -> &'static str {
        match self {
            End::Commit => "Commit",
            End::Refusal { check, .. } => check,
            End::HostStop => "HostStop",
        }
    }
}

impl<'a> Phases<'a> {
    /// Gives a hold back.
    fn release(&mut self, hold: Out<'a>) {
        self.fragments.push(fragment("Release", vec![("pair", hold.clone())]));
        self.holds_released.push(hold);
    }
}

pub struct Ledger<'a, 't> {
    start: &'a Start<'t>,
    /// The start_context as JSON, the same in every line but the last, which has none.
    context: String,
    /// The event that linked-exact samples.
    selected: Option<Target>,
    lines: Lines<'a, 't>,
    grant: Pair,
    available: Pair,
    paid: Pair,
    /// What the newest paid event has paid.
    latest: Pair,
    commits: u64,
    /// How often the entry, each priced site and each analysis was reached.
    visits: Vec<u64>,
    /// The debit of the selected event and what was left right after it.
    sample: Option<(Pair, Pair)>,
}

impl<'a, 't> Ledger<'a, 't> {
    pub fn new(start: &'a Start<'t>, observer: Observer, context: &Out, grant: Pair) -> Self {
        let mut written = Vec::new();
        context.write(&mut written, &[]).expect("a list of bytes takes everything");
        Ledger {
            start,
            context: String::from_utf8(written).expect("the document is UTF-8"),
            selected: if observer == Observer::LinkedExact { start.selected() } else { None },
            lines: Lines::new(start, observer),
            available: grant.clone(),
            paid: NOTHING,
            latest: NOTHING,
            grant,
            commits: 0,
            visits: vec![0; start.sites.len() + 1],
            sample: None,
        }
    }

    pub fn observer(&self) -> Observer {
        self.lines.observer
    }

    /// How many events have paid.
    pub fn commits(&self) -> u64 {
        self.commits
    }

    /// The number of the next Commit.
    pub fn next_commit(&self) -> u64 {
        self.commits + 1
    }

    /// How often a site was reached.
    pub fn visits(&self, site: usize) -> u64 {
        self.visits[site]
    }

    /// Counts a visit of a site or of the top entry, and gives its number.
    pub fn visit(&mut self, site: usize) -> u64 {
        self.visits[site] += 1;
        self.visits[site]
    }

    /// Writes a line that stands between two events. It belongs to this site, and its activation is
    /// one of the members.
    pub fn between(
        &mut self,
        transition: &'static str,
        site: usize,
        members: Members,
    ) -> Result<(), TooLong> {
        let mut line = site_object(self.start, site);
        line.extend([
            ("start_context", Out::Written(&self.context)),
            ("transition", Out::Text(transition)),
            ("available", pair(&self.available)),
            ("committed_prefix", number(self.commits)),
        ]);
        line.extend(members);
        self.lines.add("private-structure", line)
    }

    /// Takes an event as far as the grant and the schedule let it come, and writes its line. It is
    /// the event of a site or the top entry. It stands in this activation, and the entry comes
    /// before all of them.
    pub fn pay(
        &mut self,
        name: &'static str,
        site: usize,
        activation: Option<u64>,
        event: Event,
        pending: Pending,
    ) -> Result<Paid, Halt<'t>> {
        let visit = self.visit(site);
        let reached = |target: &Target| target.event == site && target.visit == Nat::Small(visit);
        let stop = self.start.interruption.as_ref().filter(|stop| reached(&stop.target));
        let mut place = site_object(self.start, site);
        place.push(("visit", number(visit)));
        let price = (Nat::from(event.price.0), Nat::Small(event.price.1));
        let before = self.available.clone();
        let mut phases = self.phases(&event, &price, &place, stop);

        let paid = phases.end == End::Commit;
        // The Commit of the entry makes activation 1.
        let paid_event = Paid {
            event: site,
            visit,
            activation: activation.unwrap_or(1),
            commit: self.next_commit(),
        };
        if paid {
            self.available = less(&before, &price);
            self.paid = (self.paid.0.add(&price.0), self.paid.1.add(&price.1));
            self.latest = price.clone();
            self.commits += 1;
            if self.selected.as_ref().is_some_and(reached) {
                self.sample = Some((price.clone(), self.available.clone()));
            }
            let commit = vec![
                ("debit", pair(&price)),
                ("paid_event", paid_event.to_out(self.start)),
                ("publication", Out::Object(event.stage)),
            ];
            phases.fragments.push(fragment("Commit", commit));
        }
        let mut terminal = vec![];
        if paid {
            terminal.push(("commit", paid_event.to_out(self.start)));
        }
        let halt = if let End::Refusal { axis, check } = phases.end {
            let mut limit = place.clone();
            limit.extend([
                ("axis", Out::Text(axis)),
                ("phase", Out::Text(check)),
                ("limiting_scope", Out::Text("serial-root")),
            ]);
            Some(Halt::Cut(axis, Out::Object(limit)))
        } else {
            stop.map(|stop| {
                let mut members = place.clone();
                members.extend(self.host_stop(stop, &price));
                Halt::Interrupted(stop.cause, Out::Object(members))
            })
        };
        if let Some(Halt::Cut(_, stop) | Halt::Interrupted(_, stop)) = &halt {
            terminal.push(("stop", stop.clone()));
        }

        // Before its quote an event has no fragments, and the line has more lists of frames.
        let is_quoted = !phases.fragments.is_empty();
        let nothing = || Out::List(vec![]);
        let mut members = place;
        members.extend([
            ("start_context", Out::Written(&self.context)),
            ("activation", activation.map_or(Out::Null, number)),
            ("event", Out::Text(name)),
            ("source", Out::Object(event.source)),
            ("initial", pair(&self.grant)),
            ("balances_before", pair(&before)),
            ("requested", phases.requested),
            ("deficits", phases.deficits),
            ("settled", pair(&self.available)),
            ("attempted_debit", if paid { pair(&price) } else { Out::Null }),
            ("debit_attempted", Out::Truth(paid)),
            ("event_debit", pair(if paid { &price } else { &NOTHING })),
            ("latest_debit", pair(&self.latest)),
            ("committed_prefix_before", number(self.commits - u64::from(paid))),
            ("committed_prefix_after", number(self.commits)),
            ("committed_pair", pair(&self.paid)),
            ("fragments", Out::List(phases.fragments)),
            ("holds_reached", Out::List(phases.holds_reached)),
            ("holds_released", Out::List(phases.holds_released)),
            ("holds_consumed", if paid { Out::List(vec![pair(&price)]) } else { nothing() }),
            ("outstanding", pair(&NOTHING)),
            ("held_account", nothing()),
            ("request_prefix", nothing()),
            ("trail_prefix", nothing()),
            ("phase", Out::Text(phases.end.phase())),
            ("terminal", Out::Object(terminal)),
            ("pending_arguments", Out::List(pending.arguments)),
        ]);
        if !is_quoted {
            members.push(("pending_loops", nothing()));
        }
        if !is_quoted || !pending.primitives.is_empty() {
            members.push(("pending_primitives", Out::List(pending.primitives)));
        }
        if !pending.construction.is_empty() {
            members.push(("pending_construction", Out::List(pending.construction)));
        }
        if let (true, Some((route, result_source))) = (is_quoted, event.primitive) {
            let unreached = || Out::Text("unreached");
            // Without a Commit only a sum or a difference that stops under the hold has a route (E3-h).
            // One that is refused for its construction has none, though its size is measured too.
            let is_settled = paid || phases.end == End::HostStop && event.sizing.is_some();
            let mut primitive = vec![
                ("route", if is_settled { Out::Text(route) } else { unreached() }),
                ("result_source", if paid { result_source } else { unreached() }),
            ];
            if !paid || route != "natural-compare" {
                primitive.push(("position_check", unreached()));
            }
            members.push(("primitive", Out::Object(primitive)));
        }
        self.lines.add("private-event", members)?;
        halt.map_or(Ok(paid_event), Err)
    }

    /// What the stop of an event with this price says beside the name of the event.
    fn host_stop(&self, stop: &Interruption<'t>, price: &Pair) -> Members<'t> {
        let (stage, outstanding) = match stop.after {
            After::BeforeQuote => (None, &NOTHING),
            After::Hold => (Some("after_full_hold"), price),
            After::Commit => (Some("after_commit"), &NOTHING),
        };
        let mut members = vec![
            ("after", Out::Text(stop.after.name())),
            ("phase", Out::Text("HostStop")),
            ("cause", Out::Text(stop.cause)),
            ("committed_prefix", number(self.commits)),
            ("committed_pair", pair(&self.paid)),
            ("outstanding_at_stop", pair(outstanding)),
        ];
        members.extend(stage.map(|stage| ("scheduled_stage", Out::Text(stage))));
        members
    }

    /// The phases of an event before its Commit. `place` are the members that name it, and `stop`
    /// is what the schedule has for it.
    fn phases<'e>(
        &self,
        event: &Event<'e>,
        price: &Pair,
        place: &Members<'e>,
        stop: Option<&Interruption<'e>>,
    ) -> Phases<'e> {
        let stops_at = |after| stop.filter(|stop| stop.after == after);
        let available = &self.available;
        let deficits = less(price, available);
        let [work, construction] = [&deficits.0, &deficits.1].map(|deficit| *deficit == Nat::ZERO);
        let mut phases = Phases {
            fragments: vec![],
            requested: Out::Null,
            deficits: Out::Null,
            holds_reached: vec![],
            holds_released: vec![],
            end: End::HostStop,
        };
        if stops_at(After::BeforeQuote).is_some() {
            return phases;
        }
        phases.requested = pair(price);
        phases.deficits = pair(&deficits);
        let mut quote = event.quote.clone();
        quote.push((
            "requested",
            match event.sizing {
                None => pair(price),
                Some(_) => Out::List(vec![Out::Number(price.0.clone()), Out::Null]),
            },
        ));
        phases.fragments.push(fragment("Quote", quote));

        let (name, mut check) = match event.check {
            Check::Work => ("WorkCheck", vec![("affordable", Out::Truth(work))]),
            Check::Pair => {
                let both = [("work_affordable", work), ("construction_affordable", construction)];
                ("PairCheck", both.map(|(name, enough)| (name, Out::Truth(enough))).to_vec())
            }
        };
        if let (false, Some(sizing)) = (work, &event.sizing) {
            let evidence = sizing.evidence(place, &available.1, self.start.profile.name());
            check.push(("size_pass", Out::Text("unreached")));
            check.push(("width_evidence", evidence));
            let construction = sizing.widths.deficits(&available.1).only();
            phases.requested = Out::List(vec![Out::Number(price.0.clone()), sizing.widths.only()]);
            phases.deficits = Out::List(vec![Out::Number(deficits.0), construction]);
        }
        phases.fragments.push(fragment(name, check));
        if !work {
            phases.end = End::Refusal { axis: "work", check: name };
            return phases;
        }
        if !construction && event.sizing.is_none() {
            phases.end = End::Refusal { axis: "construction", check: name };
            return phases;
        }

        let left = less(available, price);
        let mut hold = vec![("pair", pair(price)), ("unreserved", pair(&left))];
        if let Some(sizing) = &event.sizing {
            let first = pair(&(price.0.clone(), Nat::ZERO));
            let unreserved = pair(&(left.0, available.1.clone()));
            let size = vec![
                ("construction", Out::Number(price.1.clone())),
                ("digit_reads", sizing.digit_reads.clone()),
            ];
            phases.holds_reached.push(first.clone());
            phases.fragments.extend([
                fragment("WorkHold", vec![("pair", first.clone()), ("unreserved", unreserved)]),
                fragment("SizePass", size),
            ]);
            if !construction {
                let check =
                    vec![("affordable", Out::Truth(false)), ("deficit", Out::Number(deficits.1))];
                phases.fragments.push(fragment("ConstructionCheck", check));
                phases.release(first);
                phases.end = End::Refusal { axis: "construction", check: "ConstructionCheck" };
                return phases;
            }
            hold.push(("replaces", first));
        }
        phases.holds_reached.push(pair(price));
        phases.fragments.push(fragment("FullHold", hold));
        if let Some(stop) = stops_at(After::Hold) {
            let members = vec![
                ("after", Out::Text(stop.after.name())),
                ("cause", Out::Text(stop.cause)),
                ("outstanding", pair(price)),
            ];
            phases.fragments.push(fragment("HostStop", members));
            phases.release(pair(price));
            return phases;
        }
        let position_check = event.position_check.clone();
        phases.fragments.extend(position_check.map(|members| fragment("PositionCheck", members)));
        phases.fragments.push(fragment("Stage", event.stage.clone()));
        phases.end = End::Commit;
        phases
    }

    /// Writes the last line, which says how the run ended and which reads show it. Gives the
    /// whole record.
    pub fn close(mut self, end: (&'static str, Out), reads: Out) -> Result<Parts, TooLong> {
        let mut projection = vec![
            end,
            ("public_actions", Out::List(vec![])),
            ("later_readable_state", Out::Object(vec![])),
        ];
        if self.observer() == Observer::LinkedExact {
            let unpaid = (NOTHING, self.available.clone());
            let (debit, available) = self.sample.as_ref().unwrap_or(&unpaid);
            projection.push(("selected_debit", pair(debit)));
            projection.push(("available", pair(available)));
        }
        let members =
            vec![("projection", Out::Object(projection)), ("private_projection_accesses", reads)];
        self.lines.add("public-projection", members)?;
        Ok(self.lines.into_parts())
    }
}

const NOTHING: Pair = (Nat::ZERO, Nat::ZERO);

/// What is left of each part, or zero.
fn less(pair: &Pair, taken: &Pair) -> Pair {
    (pair.0.monus(&taken.0), pair.1.monus(&taken.1))
}

/// A phase of an event with its members.
fn fragment<'a>(phase: &'static str, mut members: Members<'a>) -> Out<'a> {
    members.push(("phase", Out::Text(phase)));
    Out::Object(members)
}
