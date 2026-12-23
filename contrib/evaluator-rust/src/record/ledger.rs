//! What a recorded run pays, and the lines that say so (EDITION.md E3-e and E3-h).

use super::lines::Lines;
use super::{missing, Missing, Observer};
use crate::document::{Start, Target};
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
    /// The digits read to measure the construction, if the quote does not know it.
    pub size_reads: Option<Out<'a>>,
    /// The test of an index, for a get of a tuple by a natural.
    pub position_check: Option<Members<'a>>,
    /// What its Stage has, and so its publication.
    pub stage: Members<'a>,
    /// The member `primitive` of its line.
    pub primitive: Option<Out<'a>>,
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
            size_reads: None,
            position_check: None,
            stage: vec![],
            primitive: None,
        }
    }
}

pub struct Ledger<'a, 't> {
    start: &'a Start<'t>,
    /// The start_context as JSON, the same in every line.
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
            paid: (Nat::ZERO, Nat::ZERO),
            grant,
            commits: 0,
            visits: vec![0; start.sites.len() + 1],
            sample: None,
        }
    }

    pub fn observer(&self) -> Observer {
        self.lines.observer
    }

    /// The number of the next Commit.
    pub fn next_commit(&self) -> u64 {
        self.commits + 1
    }

    /// Pays the event of a site, or the top entry, and writes its line. It stands in this
    /// activation, and the entry comes before all of them. `pending` are the open frames.
    pub fn pay(
        &mut self,
        name: &'static str,
        site: usize,
        activation: Option<u64>,
        event: Event,
        pending: Members,
    ) -> Result<Paid, Missing> {
        self.visits[site] += 1;
        let visit = self.visits[site];
        let reached = |target: &Target| target.event == site && target.visit == Nat::Small(visit);
        if self.start.interruption.as_ref().is_some_and(|i| reached(&i.target)) {
            return missing("the schedule stops this run");
        }
        let (work, construction) = (event.price.0, u128::from(event.price.1));
        if !self.available.0.covers(work) || !self.available.1.covers(construction) {
            return missing("the grant cuts this run");
        }
        let debit = (Nat::from(work), Nat::from(construction));
        let before = self.available.clone();
        self.available.0.take(work);
        self.available.1.take(construction);
        self.paid = (self.paid.0.add(&debit.0), self.paid.1.add(&debit.1));
        self.commits += 1;
        if self.selected.as_ref().is_some_and(reached) {
            self.sample = Some((debit.clone(), self.available.clone()));
        }

        // The Commit of the entry makes activation 1.
        let paid =
            Paid { event: site, visit, activation: activation.unwrap_or(1), commit: self.commits };
        let check = match event.check {
            Check::Work => fragment("WorkCheck", vec![("affordable", Out::Truth(true))]),
            Check::Pair => {
                let yes = [("work_affordable", true), ("construction_affordable", true)];
                fragment("PairCheck", yes.map(|(name, yes)| (name, Out::Truth(yes))).to_vec())
            }
        };
        let mut quote = event.quote;
        let mut requested = pair(&debit);
        let mut hold = vec![("pair", pair(&debit)), ("unreserved", pair(&self.available))];
        let mut holds = vec![pair(&debit)];
        let mut sizing = vec![];
        if let Some(reads) = event.size_reads {
            let [work, construction] = [&debit.0, &debit.1].map(|part| Out::Number(part.clone()));
            requested = Out::List(vec![work, Out::Null]);
            let first = pair(&(debit.0.clone(), Nat::ZERO));
            let unreserved = pair(&(self.available.0.clone(), before.1.clone()));
            hold.push(("replaces", first.clone()));
            holds.insert(0, first.clone());
            let first = vec![("pair", first), ("unreserved", unreserved)];
            sizing.push(fragment("WorkHold", first));
            let size = vec![("construction", construction), ("digit_reads", reads)];
            sizing.push(fragment("SizePass", size));
        }
        quote.push(("requested", requested));
        let commit = vec![
            ("debit", pair(&debit)),
            ("paid_event", paid.to_out(self.start)),
            ("publication", Out::Object(event.stage.clone())),
        ];
        let mut fragments = vec![fragment("Quote", quote), check];
        fragments.extend(sizing);
        fragments.push(fragment("FullHold", hold));
        fragments.extend(event.position_check.map(|members| fragment("PositionCheck", members)));
        fragments.push(fragment("Stage", event.stage));
        fragments.push(fragment("Commit", commit));

        let nothing = || Out::List(vec![]);
        let zero = || pair(&(Nat::ZERO, Nat::ZERO));
        let mut members = site_object(self.start, site);
        members.extend([
            ("start_context", Out::Written(&self.context)),
            ("visit", number(visit)),
            ("activation", activation.map_or(Out::Null, number)),
            ("event", Out::Text(name)),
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
            ("holds_reached", Out::List(holds)),
            ("holds_released", nothing()),
            ("holds_consumed", Out::List(vec![pair(&debit)])),
            ("outstanding", zero()),
            ("held_account", nothing()),
            ("request_prefix", nothing()),
            ("trail_prefix", nothing()),
            ("phase", Out::Text("Commit")),
            ("terminal", Out::Object(vec![("commit", paid.to_out(self.start))])),
        ]);
        members.extend(pending);
        members.extend(event.primitive.map(|primitive| ("primitive", primitive)));
        self.lines.add("private-event", members)?;
        Ok(paid)
    }

    /// Writes the last line, which says how the run ended and which reads show it. Gives the
    /// whole record.
    pub fn close(mut self, end: (&'static str, Out), reads: Out) -> Result<Vec<u8>, Missing> {
        let mut projection = vec![
            end,
            ("public_actions", Out::List(vec![])),
            ("later_readable_state", Out::Object(vec![])),
        ];
        if self.observer() == Observer::LinkedExact {
            let unpaid = ((Nat::ZERO, Nat::ZERO), self.available.clone());
            let (debit, available) = self.sample.as_ref().unwrap_or(&unpaid);
            projection.push(("selected_debit", pair(debit)));
            projection.push(("available", pair(available)));
        }
        let members =
            vec![("projection", Out::Object(projection)), ("private_projection_accesses", reads)];
        self.lines.add("public-projection", members)?;
        Ok(self.lines.into_bytes())
    }
}

/// A phase of an event with its members.
fn fragment<'a>(phase: &'static str, mut members: Members<'a>) -> Out<'a> {
    members.push(("phase", Out::Text(phase)));
    Out::Object(members)
}
