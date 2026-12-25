//! From a start document to a resolved program.
//!
//! The rules are EDITION.md E3-a and E3-e and PROGRAM-INPUT.md, lines 14 to 56 and 112 to 137.
//! A breach found here is a document error. It comes before any ground is counted.
//!
//! Words. A *site* is a written expression in a definition. A *binder* is a parameter, a let, a
//! branch of an analysis, or a variable of a rule. Every binder gets a *slot*, a position in the
//! list of values that one activation holds. Two binders share a slot only if they are never in
//! scope together. Definitions, sites and pool entries are numbered in written order.

use crate::json::{Node, ReadError};
use crate::nat::Nat;
use std::collections::{HashMap, HashSet};
use std::fmt::{self, Display};
use std::ops::Range;

/// Why a start neither runs nor has a report. The process then exits with code 2.
pub enum Refusal {
    Reader(ReadError),
    Document {
        place: String,
        what: String,
    },
    /// A walk over the roots passes its bound.
    Walk(&'static str),
    /// Several independent grounds, with their exact number.
    Grounds(usize),
    /// An operand of a primitive is an analysis (B14).
    Operand {
        place: String,
    },
}

impl Display for Refusal {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Refusal::Reader(ReadError { byte, pointer, what }) => {
                write!(f, "reader: {what} at byte {byte}, pointer \"{pointer}\"")
            }
            Refusal::Document { place, what } => write!(f, "document: {what} at {place}"),
            Refusal::Walk(what) => write!(f, "walk: {what}"),
            Refusal::Grounds(count) => write!(f, "grounds: {count} independent grounds"),
            Refusal::Operand { place } => {
                write!(f, "operand: an analysis is a live operand of the primitive at {place}")
            }
        }
    }
}

pub type Checked<T> = Result<T, Refusal>;

fn wrong<T>(place: impl Display, what: impl Into<String>) -> Checked<T> {
    Err(Refusal::Document { place: place.to_string(), what: what.into() })
}

/// The place of a site, for diagnostics.
pub struct SitePlace<'t>(pub &'t str, pub &'t str);

impl Display for SitePlace<'_> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "/program/definitions/{}/sites/{}", self.0, self.1)
    }
}

#[derive(Clone, Copy, PartialEq)]
pub enum Profile {
    A3a,
    A3b,
}

impl Profile {
    pub fn name(self) -> &'static str {
        match self {
            Profile::A3a => "a3a-pair",
            Profile::A3b => "a3b-pair",
        }
    }
}

/// A start document whose names are resolved.
pub struct Start<'t> {
    pub batch: &'t str,
    /// The member `start` of the document.
    pub name: &'t str,
    pub program: &'t str,
    pub build: &'t str,
    pub export: &'t str,
    pub admission: &'t str,
    pub admission_map: &'t str,
    pub profile: Profile,
    pub interruption: Option<Interruption<'t>>,
    pub work: Option<Nat>,
    pub construction: Option<Nat>,
    pub handle: &'t str,
    /// The pool entry of the offered handle, if the handle is admitted.
    pub input: Option<usize>,
    pub selection: (&'t str, &'t str, Nat),
    pub declarations: Vec<(&'t str, Nat)>,
    pub pool: Vec<Entry<'t>>,
    /// The pool entries with every entry after its fields or payload.
    pub pool_order: Vec<usize>,
    pub reserved: Vec<usize>,
    pub definitions: Vec<Definition<'t>>,
    pub sites: Vec<Site<'t>>,
    pub entry: usize,
    definition_names: HashMap<&'t str, usize>,
    site_names: HashMap<(usize, &'t str), usize>,
}

pub struct Entry<'t> {
    pub label: &'t str,
    pub content: Content<'t>,
}

#[derive(PartialEq, Eq, Hash)]
pub enum Content<'t> {
    Natural(Nat),
    Tuple(Vec<usize>),
    Case { choice: &'t str, count: Nat, number: Nat, payload: usize },
}

impl Content<'_> {
    /// The fields of a tuple or the payload of a case.
    pub fn parts(&self) -> &[usize] {
        match self {
            Content::Natural(_) => &[],
            Content::Tuple(fields) => fields,
            Content::Case { payload, .. } => std::slice::from_ref(payload),
        }
    }
}

pub struct Definition<'t> {
    pub name: &'t str,
    pub parameters: Vec<&'t str>,
    pub sites: Range<usize>,
    pub body: Body<'t>,
    /// How many slots an activation needs.
    pub slots: usize,
}

pub enum Body<'t> {
    Root(usize),
    Rules(Vec<Rule<'t>>),
}

pub struct Rule<'t> {
    pub head: Vec<Pattern<'t>>,
    pub body: usize,
}

/// A pattern: constructors around each other, outermost first, and what stands inside them.
pub struct Pattern<'t> {
    pub constructors: Vec<(&'t str, Nat)>,
    pub inside: Inside<'t>,
}

pub enum Inside<'t> {
    Variable {
        name: &'t str,
        slot: usize,
    },
    /// The innermost constructor has no subpattern, so its case holds the empty tuple.
    Nothing,
}

impl Rule<'_> {
    /// Whether every pattern of the head is a variable.
    pub fn is_unconditional(&self) -> bool {
        self.head.iter().all(|p| p.constructors.is_empty())
    }
}

pub struct Site<'t> {
    pub name: &'t str,
    pub definition: usize,
    pub form: Form<'t>,
}

pub enum Form<'t> {
    Local { binder: &'t str, slot: usize },
    Literal(usize),
    Let { initializer: usize, body: usize, slot: usize },
    Call { target: usize, arguments: Vec<usize> },
    Tuple(Vec<usize>),
    Case { choice: &'t str, number: Nat, payload: usize },
    Analysis { subject: usize, choice: &'t str, branches: Vec<Branch>, otherwise: Option<usize> },
    Primitive(Primitive, [usize; 2]),
    Length(usize),
}

impl Form<'_> {
    /// The sites whose values the event of this form needs, in written order.
    pub fn operands(&self) -> &[usize] {
        match self {
            Form::Call { arguments: sites, .. } | Form::Tuple(sites) => sites,
            Form::Case { payload: site, .. } | Form::Length(site) => std::slice::from_ref(site),
            Form::Primitive(_, sites) => sites,
            Form::Local { .. } | Form::Literal(_) | Form::Let { .. } | Form::Analysis { .. } => &[],
        }
    }
}

pub struct Branch {
    pub number: Nat,
    pub body: usize,
    pub slot: usize,
}

#[derive(Clone, Copy, PartialEq)]
pub enum Primitive {
    Add,
    Sub,
    Compare,
    Get,
}

/// An event, by its number and visit.
#[derive(Clone)]
pub struct Target {
    pub event: usize,
    pub visit: Nat,
}

pub struct Interruption<'t> {
    pub target: Target,
    pub after: After,
    pub cause: &'t str,
}

#[derive(Clone, Copy, PartialEq)]
pub enum After {
    BeforeQuote,
    Hold,
    Commit,
}

impl After {
    pub fn name(self) -> &'static str {
        match self {
            After::BeforeQuote => "before-quote",
            After::Hold => "hold",
            After::Commit => "commit",
        }
    }
}

/// What a definition and an occurrence name together.
pub enum Named {
    /// A priced event, by number.
    Event(usize),
    /// A let, an analysis, or the entry of a definition that is not the program's entry.
    Structural,
    Unknown,
}

impl<'t> Start<'t> {
    /// The event number of the top entry. The other events have the number of their site.
    pub fn top_entry(&self) -> usize {
        self.sites.len()
    }

    /// The definition and the occurrence of an event.
    pub fn names(&self, event: usize) -> (&'t str, &'t str) {
        match self.sites.get(event) {
            Some(site) => (self.definitions[site.definition].name, site.name),
            None => (self.definitions[self.entry].name, "entry"),
        }
    }

    /// The entries of the pool that the run is given: every literal and the input.
    pub fn roots(&self) -> impl Iterator<Item = usize> + '_ {
        let literals = self.sites.iter().filter_map(|site| match site.form {
            Form::Literal(entry) => Some(entry),
            _ => None,
        });
        literals.chain(self.input)
    }

    /// Marks these entries of the pool and everything in them.
    pub fn reached(&self, roots: impl Iterator<Item = usize>) -> Vec<bool> {
        let mut reached = vec![false; self.pool.len()];
        for root in roots {
            reached[root] = true;
        }
        for &entry in self.pool_order.iter().rev() {
            if reached[entry] {
                for &part in self.pool[entry].content.parts() {
                    reached[part] = true;
                }
            }
        }
        reached
    }

    pub fn find(&self, definition: &str, occurrence: &str) -> Named {
        let Some(&definition) = self.definition_names.get(definition) else {
            return Named::Unknown;
        };
        if occurrence == "entry" {
            return if definition == self.entry {
                Named::Event(self.top_entry())
            } else {
                Named::Structural
            };
        }
        match self.site_names.get(&(definition, occurrence)) {
            None => Named::Unknown,
            Some(&site) => match self.sites[site].form {
                Form::Let { .. } | Form::Analysis { .. } => Named::Structural,
                _ => Named::Event(site),
            },
        }
    }

    /// The selected event, for an observer that has one.
    pub fn selected(&self) -> Option<Target> {
        let (definition, occurrence, visit) = &self.selection;
        match self.find(definition, occurrence) {
            Named::Event(event) => Some(Target { event, visit: visit.clone() }),
            _ => None,
        }
    }

    pub fn place(&self, site: usize) -> SitePlace<'t> {
        let site = &self.sites[site];
        SitePlace(self.definitions[site.definition].name, site.name)
    }

    pub fn read(root: Node<'t>) -> Checked<Start<'t>> {
        let [admissions, batch, builtin_pool, context, declarations, grant, offered, pool, program, selection, start] =
            members(
                root,
                "/",
                [
                    "admissions",
                    "batch",
                    "builtin_pool",
                    "context",
                    "declarations",
                    "grant",
                    "offered",
                    "pool",
                    "program",
                    "selection",
                    "start",
                ],
            )?;
        let batch = string(batch, "/batch")?;
        let name = string(start, "/start")?;

        let [admission, admission_map, build, descriptors, export, program_name, schedule, scope] =
            members(
                context,
                "/context",
                [
                    "admission",
                    "admission_map",
                    "build",
                    "descriptors",
                    "export",
                    "program",
                    "schedule",
                    "scope",
                ],
            )?;
        let [canonical, hash, profile] =
            members(descriptors, "/context/descriptors", ["canonical", "hash", "profile"])?;
        let admission = string(admission, "/context/admission")?;
        let build = string(build, "/context/build")?;
        for (member, place, only) in [
            (canonical, "/context/descriptors/canonical", "K0"),
            (hash, "/context/descriptors/hash", "H0"),
            (scope, "/context/scope", "serial-root"),
            (export, "/context/export", "b"),
        ] {
            if string(member, place)? != only {
                return wrong(place, format!("edition 3 allows only {only} here"));
            }
        }
        let profile = match string(profile, "/context/descriptors/profile")? {
            "a3a-pair" => Profile::A3a,
            "a3b-pair" => Profile::A3b,
            _ => return wrong("/context/descriptors/profile", "not a profile of edition 3"),
        };

        let (mut work, mut construction) = (None, None);
        let Some(limits) = grant.object() else {
            return wrong("/grant", "an object was expected");
        };
        for (name, limit) in limits {
            match name {
                "W" => work = Some(natural(limit, "/grant/W")?),
                "C" => construction = Some(natural(limit, "/grant/C")?),
                _ => return wrong("/grant", format!("unknown member {name:?}")),
            }
        }

        let (pool, labels) = read_pool(pool)?;
        let pool_order = check_pool(&pool)?;
        let label = |node: Node<'t>, place: &str| match labels.get(string(node, place)?) {
            Some(&entry) => Ok(entry),
            None => wrong(place, "a label is not in the pool"),
        };
        let mut map = HashMap::new();
        let Some(admitted) = admissions.object() else {
            return wrong("/admissions", "an object was expected");
        };
        for (handle, node) in admitted {
            map.insert(handle, label(node, "/admissions")?);
        }
        let Some([handle]) = offered.items() else {
            return wrong("/offered", "a list of one handle was expected");
        };
        let handle = string(handle, "/offered/0")?;
        let Some(reserved) = builtin_pool.list() else {
            return wrong("/builtin_pool", "a list of labels was expected");
        };
        let reserved =
            reserved.map(|node| label(node, "/builtin_pool")).collect::<Checked<Vec<_>>>()?;

        let [entry, definitions] = members(program, "/program", ["entry", "definitions"])?;
        let entry = string(entry, "/program/entry")?;
        let program = Program::read(definitions, &labels)?;
        let entry = match program.definition_names.get(entry) {
            Some(&entry) => entry,
            None => return wrong("/program/entry", "the entry is not a definition"),
        };
        if program.definitions[entry].parameters.len() != 1 {
            return wrong("/program/entry", "the entry does not have one parameter");
        }
        if matches!(program.definitions[entry].body, Body::Rules(_)) {
            return wrong("/program/entry", "the entry is defined by rules");
        }

        let mut start = Start {
            batch,
            name,
            program: string(program_name, "/context/program")?,
            build,
            export: "b",
            admission,
            admission_map: string(admission_map, "/context/admission_map")?,
            profile,
            interruption: None,
            work,
            construction,
            handle,
            input: map.get(handle).copied(),
            selection: read_event(selection, "/selection")?,
            declarations: read_declarations(declarations)?,
            pool,
            pool_order,
            reserved,
            definitions: program.definitions,
            sites: program.sites,
            entry,
            definition_names: program.definition_names,
            site_names: program.site_names,
        };
        start.interruption = start.read_schedule(schedule)?;
        Ok(start)
    }

    /// A schedule names a priced event and a positive visit. Anything else is a document error.
    fn read_schedule(&self, schedule: Node<'t>) -> Checked<Option<Interruption<'t>>> {
        let place = "/context/schedule";
        if let Some(text) = schedule.text() {
            return match text {
                "no-external-interruption" => Ok(None),
                _ => wrong(place, "unknown schedule"),
            };
        }
        let [selection, after, cause] = members(schedule, place, ["selection", "after", "cause"])?;
        let (definition, occurrence, visit) = read_event(selection, place)?;
        let Named::Event(event) = self.find(definition, occurrence) else {
            return wrong(place, "the target is not a priced event of the program");
        };
        if visit == Nat::ZERO {
            return wrong(place, "the target has visit zero");
        }
        let after = match string(after, place)? {
            "before-quote" => After::BeforeQuote,
            "hold" => After::Hold,
            "commit" => After::Commit,
            _ => return wrong(place, "unknown boundary"),
        };
        let target = Target { event, visit };
        Ok(Some(Interruption { target, after, cause: string(cause, place)? }))
    }
}

fn members<'t, const N: usize>(
    node: Node<'t>,
    place: impl Display,
    names: [&str; N],
) -> Checked<[Node<'t>; N]> {
    let Some(object) = node.object() else {
        return wrong(place, "an object was expected");
    };
    let mut found = [None; N];
    for (name, value) in object {
        match names.iter().position(|known| *known == name) {
            Some(i) => found[i] = Some(value),
            None => return wrong(place, format!("unknown member {name:?}")),
        }
    }
    if let Some(i) = found.iter().position(Option::is_none) {
        return wrong(place, format!("no member {:?}", names[i]));
    }
    Ok(found.map(|value| value.expect("every member was found")))
}

fn string<'t>(node: Node<'t>, place: impl Display) -> Checked<&'t str> {
    match node.text() {
        Some(text) => Ok(text),
        None => wrong(place, "a string was expected"),
    }
}

fn natural(node: Node, place: impl Display) -> Checked<Nat> {
    match node.number() {
        Some(number) => Ok(number),
        None => wrong(place, "a natural was expected"),
    }
}

/// [definition, occurrence, visit]
fn read_event<'t>(node: Node<'t>, place: &str) -> Checked<(&'t str, &'t str, Nat)> {
    let Some([definition, occurrence, visit]) = node.items() else {
        return wrong(place, "a definition, an occurrence and a visit were expected");
    };
    Ok((string(definition, place)?, string(occurrence, place)?, natural(visit, place)?))
}

/// An object from names to counts, or a list of [name, count] pairs, which can repeat a name.
fn read_declarations<'t>(node: Node<'t>) -> Checked<Vec<(&'t str, Nat)>> {
    let place = "/declarations";
    let mut declarations = Vec::new();
    if let Some(object) = node.object() {
        for (name, count) in object {
            declarations.push((name, natural(count, place)?));
        }
    } else if let Some(list) = node.list() {
        for pair in list {
            let Some([name, count]) = pair.items() else {
                return wrong(place, "a name and a count were expected");
            };
            declarations.push((string(name, place)?, natural(count, place)?));
        }
    } else {
        return wrong(place, "an object or a list was expected");
    }
    for (name, _) in &declarations {
        if name.contains(['.', '(', ')', ',', '⟨', '⟩']) {
            return wrong(
                place,
                format!("the choice name {name:?} has a mark of the printed form"),
            );
        }
    }
    Ok(declarations)
}

fn read_pool<'t>(node: Node<'t>) -> Checked<(Vec<Entry<'t>>, HashMap<&'t str, usize>)> {
    let Some(entries) = node.object() else {
        return wrong("/pool", "an object was expected");
    };
    let written: Vec<_> = entries.collect();
    let labels: HashMap<_, _> = written.iter().enumerate().map(|(i, (l, _))| (*l, i)).collect();
    let mut pool = Vec::with_capacity(written.len());
    for (label, node) in written {
        let content =
            read_content(node, &labels).or_else(|what| wrong(format!("/pool/{label}"), what))?;
        pool.push(Entry { label, content });
    }
    Ok((pool, labels))
}

fn read_content<'t>(
    node: Node<'t>,
    labels: &HashMap<&str, usize>,
) -> Result<Content<'t>, &'static str> {
    const SHAPE: &str = "not a natural, a tuple or a case";
    const DANGLING: &str = "a reference is not in the pool";
    if let Some(number) = node.number() {
        return Ok(Content::Natural(number));
    }
    let reference = |node: Node| match node.text() {
        Some(label) => labels.get(label).copied().ok_or(DANGLING),
        None => Err(SHAPE),
    };
    let kind = node.list().and_then(|mut items| items.next()).and_then(Node::text);
    match kind.ok_or(SHAPE)? {
        "natural" => {
            let [_, width, digits] = node.items().ok_or(SHAPE)?;
            let (width, digits) = (width.number().ok_or(SHAPE)?, digits.text().ok_or(SHAPE)?);
            let digits = digits.as_bytes();
            if digits.is_empty() || digits.iter().any(|d| !matches!(d, b'0' | b'1')) {
                return Err("the digits of a natural are not a positive number of 0 and 1");
            }
            if width != Nat::from(digits.len()) {
                return Err("the width of a natural is not its number of digits");
            }
            if digits.len() > 1 && digits.last() == Some(&b'0') {
                return Err("the top digit of a natural is 0");
            }
            Ok(Content::Natural(Nat::from_binary(digits.iter().map(|d| *d == b'1'))))
        }
        "tuple" => {
            let [_, fields] = node.items().ok_or(SHAPE)?;
            let fields = fields.list().ok_or(SHAPE)?.map(reference).collect::<Result<_, _>>()?;
            Ok(Content::Tuple(fields))
        }
        "case" => {
            let [_, choice, count, number, payload] = node.items().ok_or(SHAPE)?;
            Ok(Content::Case {
                choice: choice.text().ok_or(SHAPE)?,
                count: count.number().ok_or(SHAPE)?,
                number: number.number().ok_or(SHAPE)?,
                payload: reference(payload)?,
            })
        }
        _ => Err(SHAPE),
    }
}

/// Refuses a cycle and equal contents. Gives the entries with each one after its parts.
fn check_pool(pool: &[Entry]) -> Checked<Vec<usize>> {
    #[derive(Clone, Copy, PartialEq)]
    enum Mark {
        New,
        Open,
        Done,
    }
    let mut marks = vec![Mark::New; pool.len()];
    let mut order = Vec::with_capacity(pool.len());
    for root in 0..pool.len() {
        if marks[root] != Mark::New {
            continue;
        }
        marks[root] = Mark::Open;
        // Entries whose parts are being visited, each with the number of parts seen.
        let mut path = vec![(root, 0)];
        while let Some((entry, seen)) = path.last_mut() {
            let entry = *entry;
            match pool[entry].content.parts().get(*seen) {
                None => {
                    marks[entry] = Mark::Done;
                    order.push(entry);
                    path.pop();
                }
                Some(&part) => {
                    *seen += 1;
                    match marks[part] {
                        Mark::Done => {}
                        Mark::Open => {
                            return wrong(
                                format!("/pool/{}", pool[part].label),
                                "the pool has a cycle",
                            )
                        }
                        Mark::New => {
                            marks[part] = Mark::Open;
                            path.push((part, 0));
                        }
                    }
                }
            }
        }
    }
    // Entries are compared by the labels of their parts. That is enough: of two different labels
    // with one content, some pair at the lowest level already has the same parts.
    let mut contents = HashSet::with_capacity(pool.len());
    for entry in pool {
        if !contents.insert(&entry.content) {
            return wrong(format!("/pool/{}", entry.label), "the content has another label too");
        }
    }
    Ok(order)
}

struct Program<'t> {
    definitions: Vec<Definition<'t>>,
    sites: Vec<Site<'t>>,
    definition_names: HashMap<&'t str, usize>,
    site_names: HashMap<(usize, &'t str), usize>,
}

/// Names are not empty and have no dot, which separates the parts of a binder.
fn check_name(name: &str, place: impl Display) -> Checked<()> {
    if name.is_empty() || name.contains('.') {
        return wrong(place, format!("the name {name:?} is empty or has a dot"));
    }
    Ok(())
}

impl<'t> Program<'t> {
    fn read(node: Node<'t>, labels: &HashMap<&str, usize>) -> Checked<Program<'t>> {
        let Some(written) = node.object() else {
            return wrong("/program/definitions", "an object was expected");
        };
        let written: Vec<_> = written.collect();
        let mut program = Program {
            definitions: Vec::with_capacity(written.len()),
            sites: Vec::new(),
            definition_names: written.iter().enumerate().map(|(i, (n, _))| (*n, i)).collect(),
            site_names: HashMap::new(),
        };
        for (name, node) in written {
            program.read_definition(name, node, labels)?;
        }
        // Calls can now be checked, since every definition's parameters are known.
        for site in &program.sites {
            if let Form::Call { target, arguments } = &site.form {
                if program.definitions[*target].parameters.len() != arguments.len() {
                    let place = SitePlace(program.definitions[site.definition].name, site.name);
                    return wrong(place, "a call does not have one argument per parameter");
                }
            }
        }
        for definition in 0..program.definitions.len() {
            Scopes::check(&mut program, definition)?;
        }
        Ok(program)
    }

    fn read_definition(
        &mut self,
        name: &'t str,
        node: Node<'t>,
        labels: &HashMap<&str, usize>,
    ) -> Checked<()> {
        let place = format!("/program/definitions/{name}");
        check_name(name, &place)?;
        let ruled = node.object().is_some_and(|mut m| m.any(|(member, _)| member == "rules"));
        let [parameters, sites, body] =
            members(node, &place, ["parameters", "sites", if ruled { "rules" } else { "root" }])?;

        let definition = self.definitions.len();
        let first = self.sites.len();
        let Some(written) = sites.object() else {
            return wrong(format!("{place}/sites"), "an object was expected");
        };
        let written: Vec<_> = written.collect();
        for (i, (site, _)) in written.iter().enumerate() {
            check_name(site, SitePlace(name, site))?;
            if *site == "entry" {
                return wrong(SitePlace(name, site), "a site is named entry");
            }
            self.site_names.insert((definition, site), first + i);
        }
        for (site, node) in written {
            let form = self
                .read_form(definition, node, labels)
                .or_else(|what| wrong(SitePlace(name, site), what))?;
            self.sites.push(Site { name: site, definition, form });
        }

        let Some(list) = parameters.list() else {
            return wrong(format!("{place}/parameters"), "a list was expected");
        };
        let mut parameters = Vec::with_capacity(list.len());
        let mut distinct = HashSet::new();
        for parameter in list {
            let place = format!("{place}/parameters");
            let parameter = string(parameter, &place)?;
            check_name(parameter, &place)?;
            if parameter == "entry" {
                return wrong(place, "a parameter is named entry");
            }
            if !distinct.insert(parameter) {
                return wrong(place, format!("two parameters are named {parameter:?}"));
            }
            if self.site_names.contains_key(&(definition, parameter)) {
                return wrong(place, format!("a parameter and a site are named {parameter:?}"));
            }
            parameters.push(parameter);
        }

        let child = |node: Node<'t>, place: String| {
            let site = string(node, &place)?;
            match self.site_names.get(&(definition, site)) {
                Some(&site) => Ok(site),
                None => wrong(place, format!("{site:?} is not a site of the definition")),
            }
        };
        let body = if ruled {
            let Some(list) = body.list() else {
                return wrong(format!("{place}/rules"), "a list was expected");
            };
            let mut rules = Vec::with_capacity(list.len());
            for (i, rule) in list.enumerate() {
                let place = format!("{place}/rules/{i}");
                let [patterns, body] = members(rule, &place, ["patterns", "body"])?;
                let head = read_head(patterns).or_else(|what| wrong(&place, what))?;
                rules.push(Rule { head, body: child(body, place)? });
            }
            Body::Rules(rules)
        } else {
            Body::Root(child(body, format!("{place}/root"))?)
        };
        let sites = first..self.sites.len();
        self.definitions.push(Definition { name, parameters, sites, body, slots: 0 });
        Ok(())
    }

    fn read_form(
        &self,
        definition: usize,
        node: Node<'t>,
        labels: &HashMap<&str, usize>,
    ) -> Result<Form<'t>, String> {
        let shape = || "not a form of edition 3".to_string();
        let text = |node: Node<'t>| node.text().ok_or_else(shape);
        let number = |node: Node| node.number().ok_or_else(shape);
        let child = |node: Node<'t>| {
            let name = text(node)?;
            let site = self.site_names.get(&(definition, name)).copied();
            site.ok_or_else(|| format!("{name:?} is not a site of the definition"))
        };
        let children = |node: Node<'t>| -> Result<Vec<usize>, String> {
            node.list().ok_or_else(shape)?.map(child).collect()
        };
        let kind = node.list().and_then(|mut items| items.next()).and_then(Node::text);
        Ok(match kind.ok_or_else(shape)? {
            "local" => {
                let [_, binder] = node.items().ok_or_else(shape)?;
                Form::Local { binder: text(binder)?, slot: 0 }
            }
            "literal" => {
                let [_, label] = node.items().ok_or_else(shape)?;
                let label = text(label)?;
                let entry = labels.get(label).copied();
                Form::Literal(entry.ok_or_else(|| format!("{label:?} is not in the pool"))?)
            }
            "let" => {
                let [_, initializer, body] = node.items().ok_or_else(shape)?;
                Form::Let { initializer: child(initializer)?, body: child(body)?, slot: 0 }
            }
            "call" => {
                let [_, target, arguments] = node.items().ok_or_else(shape)?;
                let name = text(target)?;
                let target = self.definition_names.get(name).copied();
                let target = target.ok_or_else(|| format!("{name:?} is not a definition"))?;
                let arguments = children(arguments)?;
                if arguments.is_empty() {
                    return Err("a call has no arguments".to_string());
                }
                Form::Call { target, arguments }
            }
            "tuple" => {
                let [_, fields] = node.items().ok_or_else(shape)?;
                Form::Tuple(children(fields)?)
            }
            "case" => {
                let [_, choice, j, payload] = node.items().ok_or_else(shape)?;
                Form::Case { choice: text(choice)?, number: number(j)?, payload: child(payload)? }
            }
            "case_of" => {
                let [_, subject, choice, branches, otherwise] = node.items().ok_or_else(shape)?;
                let branch = |node: Node<'t>| {
                    let [j, body] = node.items().ok_or_else(shape)?;
                    Ok::<_, String>(Branch { number: number(j)?, body: child(body)?, slot: 0 })
                };
                Form::Analysis {
                    subject: child(subject)?,
                    choice: text(choice)?,
                    branches: branches
                        .list()
                        .ok_or_else(shape)?
                        .map(branch)
                        .collect::<Result<_, _>>()?,
                    otherwise: match otherwise.is_null() {
                        true => None,
                        false => Some(child(otherwise)?),
                    },
                }
            }
            "prim" => {
                let [_, operation, operands] = node.items().ok_or_else(shape)?;
                let operation = match text(operation)? {
                    "add" => Primitive::Add,
                    "sub" => Primitive::Sub,
                    "compare" => Primitive::Compare,
                    _ => return Err(shape()),
                };
                let [left, right] = operands.items().ok_or_else(shape)?;
                Form::Primitive(operation, [child(left)?, child(right)?])
            }
            "get" => {
                let [_, subject, index] = node.items().ok_or_else(shape)?;
                Form::Primitive(Primitive::Get, [child(subject)?, child(index)?])
            }
            "length" => {
                let [_, subject] = node.items().ok_or_else(shape)?;
                Form::Length(child(subject)?)
            }
            _ => return Err(shape()),
        })
    }
}

/// The patterns of one rule. Equal variables of a head are one binder and share a slot.
fn read_head<'t>(node: Node<'t>) -> Result<Vec<Pattern<'t>>, String> {
    let shape = || "not a list of patterns".to_string();
    let mut slots: HashMap<&str, usize> = HashMap::new();
    let mut head = Vec::new();
    for mut node in node.list().ok_or_else(shape)? {
        let mut constructors = Vec::new();
        let inside = loop {
            let kind = node.list().and_then(|mut items| items.next()).and_then(Node::text);
            if kind == Some("var") {
                let [_, name] = node.items().ok_or_else(shape)?;
                let name = name.text().ok_or_else(shape)?;
                if name.is_empty() || name.contains('.') {
                    return Err(format!("the variable name {name:?} is empty or has a dot"));
                }
                let next = slots.len();
                break Inside::Variable { name, slot: *slots.entry(name).or_insert(next) };
            }
            if kind != Some("con") {
                return Err(shape());
            }
            let [_, choice, number, children] = node.items().ok_or_else(shape)?;
            constructors
                .push((choice.text().ok_or_else(shape)?, number.number().ok_or_else(shape)?));
            let mut children = children.list().ok_or_else(shape)?;
            match (children.next(), children.next()) {
                (None, _) => break Inside::Nothing,
                (Some(child), None) => node = child,
                _ => return Err("a constructor pattern has several subpatterns".to_string()),
            }
        };
        head.push(Pattern { constructors, inside });
    }
    Ok(head)
}

/// Checks that the sites of a definition form a tree under its root, or one tree per rule body,
/// and finds the slot that every local reads.
struct Scopes<'a, 't> {
    definition: usize,
    name: &'t str,
    first: usize,
    sites: &'a mut [Site<'t>],
    site_names: &'a HashMap<(usize, &'t str), usize>,
    visited: Vec<bool>,
    /// For a let or an analysis whose binder is in scope, the written position of the branch
    /// (0 for a let) and the slot.
    open: Vec<Option<(usize, usize)>>,
    /// The parameters of a definition with a root, or the variables of the rule being checked.
    outermost: HashMap<&'t str, usize>,
    rule: Option<usize>,
    /// How many slots are in use, and the most there have been.
    used: usize,
    most: usize,
}

enum Step {
    Visit(usize),
    /// The binder of this let, or of this branch of this analysis, comes into scope.
    Bind(usize, usize),
    Unbind(usize),
}

impl<'a, 't> Scopes<'a, 't> {
    fn check(program: &'a mut Program<'t>, number: usize) -> Checked<()> {
        let definition = &mut program.definitions[number];
        let count = definition.sites.len();
        let mut scopes = Scopes {
            definition: number,
            name: definition.name,
            first: definition.sites.start,
            sites: &mut program.sites[definition.sites.clone()],
            site_names: &program.site_names,
            visited: vec![false; count],
            open: vec![None; count],
            outermost: HashMap::new(),
            rule: None,
            used: 0,
            most: 0,
        };
        match &definition.body {
            Body::Root(root) => {
                let parameters = definition.parameters.iter().enumerate();
                scopes.outermost = parameters.map(|(i, name)| (*name, i)).collect();
                scopes.tree(*root)?;
            }
            Body::Rules(rules) => {
                for (i, rule) in rules.iter().enumerate() {
                    scopes.rule = Some(i);
                    scopes.outermost.clear();
                    for pattern in &rule.head {
                        if let Inside::Variable { name, slot } = pattern.inside {
                            scopes.outermost.insert(name, slot);
                        }
                    }
                    scopes.tree(rule.body)?;
                }
            }
        }
        if let Some(i) = scopes.visited.iter().position(|visited| !visited) {
            return wrong(SitePlace(definition.name, scopes.sites[i].name), "no path leads here");
        }
        definition.slots = scopes.most;
        Ok(())
    }

    fn tree(&mut self, root: usize) -> Checked<()> {
        self.used = self.outermost.len();
        self.most = self.most.max(self.used);
        let mut steps = vec![Step::Visit(root)];
        while let Some(step) = steps.pop() {
            match step {
                Step::Visit(site) => self.visit(site - self.first, &mut steps)?,
                Step::Bind(site, position) => {
                    let site = site - self.first;
                    let slot = self.used;
                    self.used += 1;
                    self.most = self.most.max(self.used);
                    self.open[site] = Some((position, slot));
                    match &mut self.sites[site].form {
                        Form::Let { slot: target, .. } => *target = slot,
                        Form::Analysis { branches, .. } => branches[position].slot = slot,
                        _ => unreachable!("only a let or an analysis binds"),
                    }
                }
                Step::Unbind(site) => {
                    self.open[site - self.first] = None;
                    self.used -= 1;
                }
            }
        }
        Ok(())
    }

    /// Adds what follows this site, last step first.
    fn visit(&mut self, site: usize, steps: &mut Vec<Step>) -> Checked<()> {
        let place = SitePlace(self.name, self.sites[site].name);
        if std::mem::replace(&mut self.visited[site], true) {
            return wrong(place, "two paths lead here");
        }
        let number = site + self.first;
        match &self.sites[site].form {
            Form::Local { binder, .. } => {
                let found = self.binder(binder).or_else(|what| wrong(place, what))?;
                if let Form::Local { slot, .. } = &mut self.sites[site].form {
                    *slot = found;
                }
            }
            Form::Literal(_) => {}
            Form::Let { initializer, body, .. } => steps.extend([
                Step::Unbind(number),
                Step::Visit(*body),
                Step::Bind(number, 0),
                Step::Visit(*initializer),
            ]),
            Form::Call { arguments: sites, .. } | Form::Tuple(sites) => {
                steps.extend(sites.iter().rev().map(|site| Step::Visit(*site)));
            }
            Form::Analysis { subject, branches, otherwise, .. } => {
                steps.extend(otherwise.map(Step::Visit));
                for (position, branch) in branches.iter().enumerate().rev() {
                    steps.extend([
                        Step::Unbind(number),
                        Step::Visit(branch.body),
                        Step::Bind(number, position),
                    ]);
                }
                steps.push(Step::Visit(*subject));
            }
            // The two positions of add, sub and compare may name one child. It is checked once.
            Form::Primitive(primitive, [left, right]) => {
                if *primitive == Primitive::Get || left != right {
                    steps.push(Step::Visit(*right));
                }
                steps.push(Step::Visit(*left));
            }
            Form::Case { payload: site, .. } | Form::Length(site) => {
                steps.push(Step::Visit(*site));
            }
        }
        Ok(())
    }

    /// The slot of the one binder in scope with this written name.
    fn binder(&self, written: &str) -> Result<usize, String> {
        let mut parts = written.split('.');
        let own = parts.next() == Some(self.name);
        let open = |site: &str| {
            let site = self.site_names.get(&(self.definition, site))?;
            self.open[site - self.first]
        };
        let (one, other) = match (parts.next(), parts.next(), parts.next()) {
            // A parameter or a let. A rule body sees no parameter, and a definition with a root
            // has no rule variable.
            (Some(name), None, None) if own => {
                let parameter = self.outermost.get(name).filter(|_| self.rule.is_none());
                let site = self.site_names.get(&(self.definition, name));
                let is_let = site.is_some_and(|site| {
                    matches!(self.sites[site - self.first].form, Form::Let { .. })
                });
                (parameter.copied(), open(name).filter(|_| is_let).map(|(_, slot)| slot))
            }
            // A branch, d.s.b0, or a variable of the rule, d.r0.x. The two can be written alike.
            (Some(middle), Some(last), None) if own => {
                let branch = open(middle).filter(|(position, _)| {
                    let site = self.site_names[&(self.definition, middle)] - self.first;
                    matches!(self.sites[site].form, Form::Analysis { .. })
                        && last == format!("b{position}")
                });
                let variable = self
                    .rule
                    .filter(|rule| middle == format!("r{rule}"))
                    .and_then(|_| self.outermost.get(last));
                (branch.map(|(_, slot)| slot), variable.copied())
            }
            _ => (None, None),
        };
        match (one, other) {
            (Some(slot), None) | (None, Some(slot)) => Ok(slot),
            (None, None) => Err(format!("no binder {written:?} is in scope")),
            (Some(_), Some(_)) => Err(format!("two binders {written:?} are in scope")),
        }
    }
}
