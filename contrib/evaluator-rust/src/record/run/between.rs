//! The lines of lets and analyses, and what binds a value (EDITION.md E3-b, E3-c, E3-e and E3-h).

use super::{Activation, Next, Run, Supplied};
use crate::document::{Content, Form};
use crate::output::{Members, Out};
use crate::record::ledger::{number, site_object, Halt};
use crate::record::TooLong;

pub struct Binding {
    pub value: usize,
    pub by: Binder,
}

/// What has bound a value.
pub enum Binder {
    /// The Commit that made the activation.
    Parameter,
    /// This let, after so many Commits.
    Let { site: usize, prefix: u64, initializer: Supplied },
    /// The branch at this written position, after so many Commits.
    Branch { analysis: Entered, position: usize, prefix: u64, subject: Supplied },
    /// The head of a rule, so deep inside the argument for this parameter. The two numbers count
    /// from zero.
    Rule { rule: usize, parameter: usize, depth: usize, argument: Supplied },
}

/// An analysis that has been entered.
#[derive(Clone, Copy)]
pub struct Entered {
    pub site: usize,
    visit: u64,
    activation: u64,
    /// How many Commits there were before it.
    prefix: u64,
}

impl<'t> Run<'_, 't> {
    /// Binds the value of the initializer of a let. The body comes next.
    pub(super) fn extend(&mut self, site: usize, initializer: Supplied) -> Result<Next, Halt<'t>> {
        let Form::Let { body, slot, .. } = self.start.sites[site].form else {
            unreachable!("only a let has an initializer")
        };
        let (definition, occurrence) = self.start.names(site);
        let binder = Out::Name(format!("{definition}.{occurrence}"));
        let by = Binder::Let { site, prefix: self.ledger.commits(), initializer };
        let binding = Binding { value: initializer.value, by };
        let members = self.bound(binder, &binding, &self.activation);
        self.ledger.between("let-extension", site, members)?;
        self.activation.bind(slot, binding);
        Ok(Next::Site(body))
    }

    pub(super) fn enter(&mut self, site: usize) -> Result<Entered, TooLong> {
        let prefix = self.ledger.commits();
        let visit = self.ledger.visit(site);
        let analysis = Entered { site, visit, activation: self.activation.number, prefix };
        self.ledger.between("analysis-enter", site, self.analysis(&analysis))?;
        Ok(analysis)
    }

    /// Chooses what follows the subject of an analysis: a branch, the else, or a none that nothing
    /// pays for.
    pub(super) fn select(
        &mut self,
        analysis: Entered,
        subject: Supplied,
    ) -> Result<Next, Halt<'t>> {
        let site = &self.start.sites[analysis.site];
        let Form::Analysis { choice, branches, otherwise, .. } = &site.form else {
            unreachable!("only an analysis has a subject")
        };
        // The number and the payload of a case of the choice.
        let case = match self.values.content(subject.value) {
            Content::Case { choice: found, number, payload, .. } if found == choice => {
                Some((number, *payload))
            }
            _ => None,
        };
        let branch = case.and_then(|(number, payload)| {
            let position = branches.iter().position(|branch| branch.number == *number)?;
            Some((position, payload))
        });

        let access = |access| {
            vec![
                ("access", Out::Text(access)),
                ("phase", Out::Text("AnalysisSelection")),
                ("reference", self.values.name(subject.value)),
            ]
        };
        let mut accesses = vec![Out::Object(access("subject-header"))];
        let body = |site| ("body", Out::Object(site_object(self.start, site)));
        let mut bound = None;
        let (next, selection) = if let Some((position, payload)) = branch {
            let mut payload_access = access("payload-reference");
            payload_access.push(("obtained_reference", self.values.name(payload)));
            accesses.push(Out::Object(payload_access));

            let by = Binder::Branch { analysis, position, prefix: self.ledger.commits(), subject };
            let binding = Binding { value: payload, by };
            let (definition, occurrence) = self.start.names(analysis.site);
            let binder = Out::Name(format!("{definition}.{occurrence}.b{position}"));
            let selection = vec![
                ("kind", Out::Text("branch")),
                ("position", Out::Number(position.into())),
                ("binding", Out::Object(self.bound(binder, &binding, &self.activation))),
                body(branches[position].body),
            ];
            bound = Some((branches[position].slot, binding));
            (Next::Site(branches[position].body), selection)
        } else if case.is_some() {
            let site = otherwise.expect("without an else every case has a branch");
            (Next::Site(site), vec![("kind", Out::Text("else")), body(site)])
        } else {
            let value = self.values.none;
            let none = Supplied { value, paid: subject.paid, origin: Some(analysis) };
            let reference = ("reference", self.values.name(value));
            (Next::Value(none), vec![("kind", Out::Text("Q-CaseNone")), reference])
        };

        let mut members = self.analysis(&analysis);
        members.extend([
            ("accesses", Out::List(accesses)),
            ("selection", Out::Object(selection)),
            ("subject_header", Out::Object(self.values.header(subject.value))),
            ("subject_reference", self.values.name(subject.value)),
            self.supplier(&subject, "subject_origin", "subject_origin"),
        ]);
        self.ledger.between("analysis-select", analysis.site, members)?;
        if let Some((slot, binding)) = bound {
            self.activation.bind(slot, binding);
        }
        Ok(next)
    }

    /// Leaves an analysis whose subject has no value because of this stop.
    pub(super) fn cut_subject(&mut self, analysis: &Entered, stop: Out<'t>) -> Result<(), TooLong> {
        let mut members = self.analysis(analysis);
        members.push(("stop", stop));
        self.ledger.between("analysis-subject-cut", analysis.site, members)
    }

    /// What every line of an analysis says.
    fn analysis(&self, analysis: &Entered) -> Members<'t> {
        let Form::Analysis { subject, choice, .. } = &self.start.sites[analysis.site].form else {
            unreachable!("only an analysis is entered")
        };
        let count = Out::Number(self.choices.count(choice).clone());
        vec![
            ("visit", number(analysis.visit)),
            ("activation", number(analysis.activation)),
            ("choice", Out::List(vec![Out::Text(choice), count])),
            ("subject_site", Out::Object(site_object(self.start, *subject))),
            ("subject_prefix_before", number(analysis.prefix)),
        ]
    }

    /// What the lines say of a binding in this activation.
    pub(super) fn bound(
        &self,
        binder: Out<'t>,
        binding: &Binding,
        activation: &Activation,
    ) -> Members<'t> {
        let mut members = vec![("binder", binder), ("reference", self.values.name(binding.value))];
        match &binding.by {
            Binder::Parameter => {
                members.push(("bound_by_commit", number(activation.bound_by_commit)));
            }
            Binder::Let { site, prefix, initializer } => members.extend([
                ("activation", number(activation.number)),
                ("bound_at_prefix", number(*prefix)),
                ("let_site", Out::Object(site_object(self.start, *site))),
                self.supplier(initializer, "initializer_paid_event", "initializer_origin"),
            ]),
            Binder::Branch { analysis, position, prefix, subject } => members.extend([
                ("activation", number(activation.number)),
                ("bound_at_prefix", number(*prefix)),
                ("analysis_site", Out::Object(site_object(self.start, analysis.site))),
                ("analysis_visit", number(analysis.visit)),
                ("branch_position", Out::Number((*position).into())),
                ("subject_reference", self.values.name(subject.value)),
                self.supplier(subject, "subject_origin", "subject_origin"),
            ]),
            Binder::Rule { rule, parameter, depth, argument } => {
                members.extend([
                    ("activation", number(activation.number)),
                    ("bound_at_prefix", number(activation.bound_by_commit)),
                    ("rule", Out::Number((*rule).into())),
                    ("parameter_position", Out::Number((parameter + 1).into())),
                    ("payload_depth", Out::Number((*depth).into())),
                    ("argument_reference", self.values.name(argument.value)),
                    ("argument_paid_event", argument.paid.to_out(self.start)),
                ]);
                let origin = |analysis| ("argument_origin", self.origin(&analysis));
                members.extend(argument.origin.map(origin));
            }
        }
        members
    }

    /// Where a value comes from: the event that has paid for it, or the origin of a none that
    /// nothing pays for. The member has a name for each of the two.
    pub(super) fn supplier(
        &self,
        supplied: &Supplied,
        paid_event: &'static str,
        origin: &'static str,
    ) -> (&'static str, Out<'t>) {
        match &supplied.origin {
            None => (paid_event, supplied.paid.to_out(self.start)),
            Some(analysis) => (origin, self.origin(analysis)),
        }
    }

    /// The origin of the none that this analysis gave.
    pub(super) fn origin(&self, analysis: &Entered) -> Out<'t> {
        let mut members = site_object(self.start, analysis.site);
        members.extend([
            ("visit", number(analysis.visit)),
            ("activation", number(analysis.activation)),
            ("origin", Out::Text("Q-CaseNone")),
        ]);
        Out::Object(members)
    }
}
