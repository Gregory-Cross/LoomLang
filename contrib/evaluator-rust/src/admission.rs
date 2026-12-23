//! What is decided before entry (EDITION.md E3-d).
//!
//! A *ground* is one independent reason not to enter. All grounds are counted. Several give a
//! refusal with their exact number, one gives its located report, and none leads to the last
//! screen: no live operand of a primitive may be an analysis (B14).

use crate::document::{
    Body, Checked, Content, Definition, Form, Inside, Named, Profile, Refusal, Start,
};
use crate::nat::Nat;
use crate::output::{Members, Out};
use std::collections::{HashMap, HashSet};

/// The bound of each of the three counts over the roots.
const WALK_LIMIT: usize = 100_000;

/// What a choice name denotes in this program. A name that the program declares twice, or
/// declares although it is built in, denotes no single choice.
pub enum Choice {
    One { number: usize, count: Nat },
    Several,
}

pub struct Choices<'t>(HashMap<&'t str, Choice>);

const BUILT_IN: [(&str, u64); 3] = [("option", 2), ("order", 3), ("truth", 2)];
pub const OPTION: usize = 0;
pub const ORDER: usize = 1;

impl<'t> Choices<'t> {
    fn new(declarations: &[(&'t str, Nat)]) -> Choices<'t> {
        let built_in = BUILT_IN.iter().map(|(name, count)| (*name, Nat::Small(*count)));
        let mut names = HashMap::new();
        for (number, (name, count)) in built_in.chain(declarations.iter().cloned()).enumerate() {
            let single = !names.contains_key(name);
            names
                .insert(name, if single { Choice::One { number, count } } else { Choice::Several });
        }
        Choices(names)
    }

    pub fn get(&self, name: &str) -> Option<&Choice> {
        self.0.get(name)
    }

    /// Every choice with its count, once the program is known to have no ground.
    pub fn counts(&self) -> impl Iterator<Item = (&'t str, &Nat)> {
        self.0.iter().map(|(name, choice)| match choice {
            Choice::One { count, .. } => (*name, count),
            Choice::Several => unreachable!("an admitted program declares each choice once"),
        })
    }

    /// The number of a choice, once the program is known to have no ground.
    pub fn number(&self, name: &str) -> usize {
        match self.0.get(name) {
            Some(Choice::One { number, .. }) => *number,
            _ => unreachable!("an admitted program names only its own choices"),
        }
    }

    /// The count of a choice, once the program is known to have no ground.
    pub fn count(&self, name: &str) -> &Nat {
        match self.0.get(name) {
            Some(Choice::One { count, .. }) => count,
            _ => unreachable!("an admitted program names only its own choices"),
        }
    }
}

pub struct Report<'t> {
    category: &'static str,
    cause: &'static str,
    /// The kind of the locus, and its fields.
    locus: (&'static str, Members<'t>),
    extras: Members<'t>,
}

impl<'t> Report<'t> {
    pub fn to_out(&self, program: &'t str) -> Out<'t> {
        let mut locus = self.locus.1.clone();
        locus.push(("kind", Out::Text(self.locus.0)));
        let subject = vec![("kind", Out::Text("program")), ("program", Out::Text(program))];
        let mut report = vec![
            ("category", Out::Text(self.category)),
            ("cause", Out::Text(self.cause)),
            ("detail", Out::Text(self.cause)),
            ("phase", Out::Text("pre-entry")),
            ("subject", Out::Object(subject)),
            ("locus", Out::Object(locus)),
        ];
        report.extend(self.extras.iter().cloned());
        Out::Object(report)
    }
}

/// The number of grounds, and the report of the first one.
#[derive(Default)]
struct Grounds<'t> {
    count: usize,
    first: Option<Report<'t>>,
}

impl<'t> Grounds<'t> {
    fn add(
        &mut self,
        category: &'static str,
        cause: &'static str,
        details: impl FnOnce() -> (&'static str, Members<'t>, Members<'t>),
    ) {
        self.count += 1;
        if self.first.is_none() {
            let (kind, locus, extras) = details();
            self.first = Some(Report { category, cause, locus: (kind, locus), extras });
        }
    }
}

pub enum Decision<'t> {
    Enter(Choices<'t>),
    Report(Report<'t>),
}

pub fn decide<'t>(start: &Start<'t>, linked_exact: bool) -> Checked<Decision<'t>> {
    let choices = Choices::new(&start.declarations);
    let mut grounds = Grounds::default();
    judge_start(start, linked_exact, &mut grounds);
    judge_roots(start, &choices, &mut grounds)?;
    judge_program(start, &choices, &mut grounds);
    match grounds {
        Grounds { count: 1, first: Some(report) } => Ok(Decision::Report(report)),
        Grounds { count: 0, .. } => match analysis_operand(start) {
            Some(site) => Err(Refusal::Operand { place: start.place(site).to_string() }),
            None => Ok(Decision::Enter(choices)),
        },
        Grounds { count, .. } => Err(Refusal::Grounds(count)),
    }
}

/// The grant, the selection, the offered handle and the declarations.
fn judge_start<'t>(start: &Start<'t>, linked_exact: bool, grounds: &mut Grounds<'t>) {
    if start.work.is_none() || start.construction.is_none() {
        grounds.add("configuration", "missing-required-grant", || {
            ("export", vec![("export", Out::Text(start.export))], vec![])
        });
    }
    if linked_exact {
        let (definition, occurrence, visit) = &start.selection;
        let locus = || {
            let selection =
                vec![Out::Text(definition), Out::Text(occurrence), Out::Number(visit.clone())];
            ("selection", vec![("selection", Out::List(selection))], vec![])
        };
        if *visit == Nat::ZERO {
            grounds.add("configuration", "visit-zero", locus);
        }
        match start.find(definition, occurrence) {
            Named::Event(_) => {}
            Named::Unknown => grounds.add("configuration", "unknown-occurrence", locus),
            Named::Structural => grounds.add("admission", "structural-selection", locus),
        }
    }
    if start.input.is_none() {
        grounds.add("admission", "unadmitted-handle", || {
            let offered = Out::List(vec![Out::Text(start.handle)]);
            let map = Out::Text(start.admission_map);
            ("handle", vec![("admission_map", map), ("offered", offered)], vec![])
        });
    }
    let mut earlier = HashSet::new();
    for (position, (name, _)) in start.declarations.iter().enumerate() {
        let details = || {
            let locus = vec![("declaration_position", Out::Number(position.into()))];
            ("declaration", locus, vec![("choice", Out::Text(name))])
        };
        // The two causes are counted separately, so one declaration can give both.
        if BUILT_IN.iter().any(|(built_in, _)| built_in == name) {
            grounds.add("admission", "built-in-choice-redeclared", details);
        }
        if !earlier.insert(*name) {
            grounds.add("admission", "duplicate-choice-declaration", details);
        }
    }
}

const OUTSIDE: &str = "choice-descriptor-outside-program";
const OUT_OF_RANGE: &str = "root-case-number-out-of-range";

/// The faults of one catalogue entry, apart from those of its parts.
fn faults(content: &Content, choices: &Choices) -> impl Iterator<Item = &'static str> {
    let (mut outside, mut out_of_range) = (false, false);
    if let Content::Case { choice, count, number, .. } = content {
        outside = match choices.get(choice) {
            None => true,
            Some(Choice::One { count: declared, .. }) => declared != count,
            Some(Choice::Several) => false,
        };
        out_of_range = number >= count;
    }
    outside.then_some(OUTSIDE).into_iter().chain(out_of_range.then_some(OUT_OF_RANGE))
}

/// The report fields for a fault at the end of `path`, which starts at a root.
fn fault_details<'t>(start: &Start<'t>, path: &[usize]) -> Members<'t> {
    let entry = &start.pool[path[path.len() - 1]];
    let mut extras = vec![
        ("catalogue_reference", Out::Text(entry.label)),
        ("path", Out::List(path.iter().map(|e| Out::Text(start.pool[*e].label)).collect())),
    ];
    if let Content::Case { choice, count, number, .. } = &entry.content {
        extras.push(("alternative", Out::Number(number.clone())));
        extras.push(("choice", Out::Text(choice)));
        extras.push(("count", Out::Number(count.clone())));
    }
    extras
}

/// Every case on every path from the offered input, a literal or a reserved label (A04).
fn judge_roots<'t>(start: &Start<'t>, choices: &Choices, grounds: &mut Grounds<'t>) -> Checked<()> {
    // The offered input and the literals share one walk. Each visit counts.
    let mut visits = 0;
    let literals = start.sites.iter().enumerate().filter_map(|(i, site)| match site.form {
        Form::Literal(entry) => Some((Some(i), entry)),
        _ => None,
    });
    for (literal, root) in start.input.map(|entry| (None, entry)).into_iter().chain(literals) {
        let locus = || {
            let reference = ("reference", Out::Text(start.pool[root].label));
            match literal {
                None => ("input", vec![("handle", Out::Text(start.handle)), reference]),
                Some(site) => {
                    let site = &start.sites[site];
                    let definition = start.definitions[site.definition].name;
                    let joined = Out::Name(format!("{definition}.{}", site.name));
                    let fields = vec![
                        ("definition", Out::Text(definition)),
                        ("occurrence", Out::Text(site.name)),
                        ("site", joined),
                        reference,
                    ];
                    ("literal", fields)
                }
            }
        };
        // The entries from the root to the one being visited, and how many parts of each are done.
        let mut path = vec![root];
        let mut done = vec![0];
        let mut arrived = true;
        while let Some(&entry) = path.last() {
            if arrived {
                visits += 1;
                if visits > WALK_LIMIT {
                    return Err(Refusal::Walk(
                        "over 100000 visits from the input and the literals",
                    ));
                }
                for cause in faults(&start.pool[entry].content, choices) {
                    grounds.add("admission", cause, || {
                        let (kind, fields) = locus();
                        (kind, fields, fault_details(start, &path))
                    });
                }
            }
            let depth = done.len() - 1;
            match start.pool[entry].content.parts().get(done[depth]) {
                Some(&part) => {
                    done[depth] += 1;
                    path.push(part);
                    done.push(0);
                    arrived = true;
                }
                None => {
                    path.pop();
                    done.pop();
                    arrived = false;
                }
            }
        }
    }

    // The reserved labels have their own walk. It visits each label once and gives the grounds
    // below it once per path.
    let mut reached = vec![false; start.pool.len()];
    for &root in &start.reserved {
        reached[root] = true;
    }
    for &entry in start.pool_order.iter().rev() {
        if reached[entry] {
            for &part in start.pool[entry].content.parts() {
                reached[part] = true;
            }
        }
    }
    if reached.iter().filter(|reached| **reached).count() > WALK_LIMIT {
        return Err(Refusal::Walk("over 100000 labels from builtin_pool"));
    }
    let capped = |total: usize, more: usize| (total + more).min(WALK_LIMIT + 1);
    let mut below = vec![0; start.pool.len()];
    for &entry in start.pool_order.iter().filter(|entry| reached[**entry]) {
        let content = &start.pool[entry].content;
        let own = faults(content, choices).count();
        below[entry] = content.parts().iter().map(|part| below[*part]).fold(own, capped);
    }
    let total = start.reserved.iter().map(|root| below[*root]).fold(0, capped);
    if total > WALK_LIMIT {
        return Err(Refusal::Walk("over 100000 grounds from builtin_pool"));
    }
    // Follow the first fault down from its root. It is reported if it is the only ground.
    let faulty = |entries: &[usize]| entries.iter().copied().find(|entry| below[*entry] > 0);
    let Some(root) = faulty(&start.reserved) else { return Ok(()) };
    let mut path = vec![root];
    let cause = loop {
        let content = &start.pool[path[path.len() - 1]].content;
        if let Some(cause) = faults(content, choices).next() {
            break cause;
        }
        path.push(faulty(content.parts()).expect("the fault is here or below"));
    };
    grounds.add("admission", cause, || {
        let locus = vec![("reference", Out::Text(start.pool[path[0]].label))];
        ("builtin", locus, fault_details(start, &path))
    });
    grounds.count += total - 1;
    Ok(())
}

/// Every written constructor, analysis and rule, also where no run can come.
fn judge_program<'t>(start: &Start<'t>, choices: &Choices, grounds: &mut Grounds<'t>) {
    let row = |operation| {
        vec![("operation", Out::Text(operation)), ("profile", Out::Text(start.profile.name()))]
    };
    for site in &start.sites {
        let place = || {
            vec![
                ("definition", Out::Text(start.definitions[site.definition].name)),
                ("occurrence", Out::Text(site.name)),
            ]
        };
        match &site.form {
            Form::Case { choice, number, .. } => {
                let tag = || {
                    vec![
                        ("choice", Out::Text(choice)),
                        ("alternative", Out::Number(number.clone())),
                    ]
                };
                match choices.get(choice) {
                    None => grounds
                        .add("admission", "undeclared-choice", || ("constructor", place(), tag())),
                    Some(Choice::One { count, .. }) if number >= count => {
                        grounds.add("admission", "case-number-out-of-range", || {
                            let mut extras = tag();
                            extras.push(("count", Out::Number(count.clone())));
                            ("constructor", place(), extras)
                        });
                    }
                    Some(_) => {}
                }
            }
            Form::Analysis { choice, branches, otherwise, .. } => {
                if start.profile == Profile::A3a {
                    grounds.add("profile", "missing-operation-row", || {
                        ("occurrence", place(), row("analysis"))
                    });
                }
                let count = match choices.get(choice) {
                    None => {
                        grounds.add("admission", "undeclared-analysis-choice", || {
                            ("occurrence", place(), vec![("choice", Out::Text(choice))])
                        });
                        None
                    }
                    Some(Choice::One { count, .. }) => Some(count),
                    Some(Choice::Several) => None,
                };
                let mut covered = HashSet::new();
                for (position, branch) in branches.iter().enumerate() {
                    let details = || {
                        let mut extras = vec![
                            ("choice", Out::Text(choice)),
                            ("position", Out::Number(position.into())),
                            ("alternative", Out::Number(branch.number.clone())),
                        ];
                        extras.extend(count.map(|count| ("count", Out::Number(count.clone()))));
                        ("occurrence", place(), extras)
                    };
                    if !covered.insert(&branch.number) {
                        grounds.add("admission", "duplicate-branch-number", details);
                    }
                    if count.is_some_and(|count| branch.number >= *count) {
                        grounds.add("admission", "branch-number-out-of-range", details);
                    }
                }
                if let (Some(count), None) = (count, otherwise) {
                    covered.retain(|number| *number < count);
                    if Nat::from(covered.len()) != *count {
                        grounds.add("admission", "incomplete-case-coverage", || {
                            ("occurrence", place(), vec![])
                        });
                    }
                }
            }
            _ => {}
        }
    }
    for definition in &start.definitions {
        let Body::Rules(rules) = &definition.body else { continue };
        let place = || ("definition", vec![("definition", Out::Text(definition.name))]);
        if start.profile == Profile::A3a {
            grounds.add("profile", "missing-operation-row", || {
                (place().0, place().1, row("rule-selection"))
            });
        }
        if rules.is_empty() {
            grounds.add("admission", "empty-rule-definition", || (place().0, place().1, vec![]));
        }
        for (position, rule) in rules.iter().enumerate() {
            let head = || {
                vec![
                    ("definition", Out::Text(definition.name)),
                    ("rule", Out::Number(position.into())),
                ]
            };
            let (expected, observed) = (definition.parameters.len(), rule.head.len());
            if expected != observed {
                grounds.add("admission", "rule-head-arity", || {
                    let extras = vec![
                        ("expected", Out::Number(expected.into())),
                        ("observed", Out::Number(observed.into())),
                    ];
                    ("rule-head", head(), extras)
                });
            }
            let mut variables = HashSet::new();
            for (i, pattern) in rule.head.iter().enumerate() {
                let locus = |depth: usize| {
                    let mut fields = head();
                    fields.push(("parameter_position", Out::Number((i + 1).into())));
                    fields.push(("payload_depth", Out::Number(depth.into())));
                    fields
                };
                for (depth, (choice, number)) in pattern.constructors.iter().enumerate() {
                    match choices.get(choice) {
                        None => grounds.add("admission", "undeclared-pattern-choice", || {
                            ("rule-head", locus(depth), vec![("choice", Out::Text(choice))])
                        }),
                        Some(Choice::One { count, .. }) if number >= count => {
                            grounds.add("admission", "pattern-alternative-out-of-range", || {
                                let extras = vec![
                                    ("choice", Out::Text(choice)),
                                    ("alternative", Out::Number(number.clone())),
                                    ("count", Out::Number(count.clone())),
                                ];
                                ("rule-head", locus(depth), extras)
                            });
                        }
                        Some(_) => {}
                    }
                }
                if let Inside::Variable { name, .. } = pattern.inside {
                    if !variables.insert(name) {
                        grounds.add("admission", "duplicate-pattern-variable", || {
                            let depth = pattern.constructors.len();
                            ("rule-head", locus(depth), vec![("variable", Out::Text(name))])
                        });
                    }
                }
            }
        }
    }
}

/// The first live primitive, in the order of this search, that has an analysis as an operand,
/// directly or as the body of lets (B14).
fn analysis_operand(start: &Start) -> Option<usize> {
    let mut reached = vec![false; start.definitions.len()];
    reached[start.entry] = true;
    let mut definitions = vec![start.entry];
    while let Some(definition) = definitions.pop() {
        let mut sites = live_roots(&start.definitions[definition]);
        while let Some(site) = sites.pop() {
            let operands: &[usize] = match &start.sites[site].form {
                Form::Primitive(_, operands) => operands,
                Form::Length(subject) => std::slice::from_ref(subject),
                _ => &[],
            };
            if operands.iter().any(|operand| is_analysis(start, *operand)) {
                return Some(site);
            }
            match &start.sites[site].form {
                Form::Local { .. } | Form::Literal(_) => {}
                Form::Let { initializer, body, .. } => sites.extend([*initializer, *body]),
                Form::Call { target, arguments } => {
                    sites.extend(arguments);
                    if !std::mem::replace(&mut reached[*target], true) {
                        definitions.push(*target);
                    }
                }
                Form::Tuple(fields) => sites.extend(fields),
                Form::Case { payload, .. } => sites.push(*payload),
                Form::Analysis { subject, branches, otherwise, .. } => {
                    sites.push(*subject);
                    sites.extend(branches.iter().map(|branch| branch.body));
                    sites.extend(otherwise);
                }
                // One child in both positions is one written site.
                Form::Primitive(_, [left, right]) => {
                    sites.push(*left);
                    sites.extend((left != right).then_some(*right));
                }
                Form::Length(subject) => sites.push(*subject),
            }
        }
    }
    None
}

/// The root, or the rule bodies through the first head that consists of variables.
fn live_roots(definition: &Definition) -> Vec<usize> {
    match &definition.body {
        Body::Root(root) => vec![*root],
        Body::Rules(rules) => {
            let last = rules.iter().position(|rule| rule.is_unconditional());
            rules[..last.map_or(rules.len(), |i| i + 1)].iter().map(|rule| rule.body).collect()
        }
    }
}

fn is_analysis(start: &Start, mut site: usize) -> bool {
    while let Form::Let { body, .. } = start.sites[site].form {
        site = body;
    }
    matches!(start.sites[site].form, Form::Analysis { .. })
}
