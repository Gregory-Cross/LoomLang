//! The line that follows a call of a definition with rules (EDITION.md E3-b, E3-e and E3-h).

use super::between::{Binder, Binding};
use super::{Activation, Frame, Run};
use crate::document::{Content, Inside, Pattern, Rule};
use crate::nat::Nat;
use crate::output::{Members, Out};
use crate::record::ledger::{number, site_object, Halt};
use crate::record::TooLong;

impl<'t> Run<'_, 't> {
    /// Tries the rules of a called definition in their order, which costs nothing. Gives the body
    /// of the first one that matches, and puts what its head binds into the new activation.
    pub(super) fn choose_rule(
        &mut self,
        call: &Frame,
        target: usize,
        rules: &[Rule<'t>],
        callee: &mut Activation,
    ) -> Result<usize, Halt<'t>> {
        let definition = self.start.definitions[target].name;
        let mut rejected = vec![];
        let mut selected = None;
        for (i, rule) in rules.iter().enumerate() {
            let (accesses, tried) = self.try_rule((i, rule), definition, call, callee);
            let mut members = vec![("rule", Out::Number(i.into())), ("accesses", accesses)];
            match tried {
                Ok((bindings, rows)) => {
                    members.push(("substitution", rows));
                    members.push(("body", Out::Object(site_object(self.start, rule.body))));
                    selected = Some((rule.body, bindings, members));
                    break;
                }
                Err(failure) => {
                    members.extend(failure);
                    rejected.push(Out::Object(members));
                }
            }
        }

        let mut line = self.rules_line(call, target);
        line.extend([
            ("phase", Out::Text("RuleSelection")),
            ("callee_activation", number(callee.number)),
            ("call_commit_ordinal", number(callee.bound_by_commit)),
            ("rejected", Out::List(rejected)),
        ]);
        if let Some((body, bindings, selected)) = selected {
            line.push(("selection", Out::Text("matched")));
            line.push(("selected", Out::Object(selected)));
            self.ledger.between("rule-selection", call.site, line)?;
            callee.slots = bindings;
            return Ok(body);
        }
        let arguments: Vec<_> = call.completed.iter().map(|argument| argument.value).collect();
        let references = arguments.iter().map(|argument| self.values.name(*argument));
        let failure = vec![
            ("definition", Out::Text(definition)),
            ("argument_references", Out::List(references.collect())),
            ("held", Out::List(vec![])),
        ];
        line.push(("selection", Out::Text("unmatched")));
        line.push(("failure", Out::Object(failure)));
        self.ledger.between("rule-selection", call.site, line)?;
        Err(Halt::Failed { definition: target, arguments })
    }

    /// Tries the head of a rule on the arguments, from the first one on. Gives what was looked at,
    /// and then what the head binds, also as the line has it, or why it does not match.
    fn try_rule(
        &self,
        (number, rule): (usize, &Rule<'t>),
        definition: &str,
        call: &Frame,
        callee: &Activation,
    ) -> (Out<'t>, Result<(Vec<Binding>, Out<'t>), Members<'t>>) {
        let (mut accesses, mut bindings, mut rows) = (vec![], vec![], vec![]);
        for (parameter, (pattern, argument)) in rule.head.iter().zip(&call.completed).enumerate() {
            match self.try_pattern(pattern, parameter, argument.value, &mut accesses) {
                Ok(None) => {}
                Ok(Some((name, value))) => {
                    let depth = pattern.constructors.len();
                    let by = Binder::Rule { rule: number, parameter, depth, argument: *argument };
                    let binding = Binding { value, by };
                    let binder = Out::Name(format!("{definition}.r{number}.{name}"));
                    rows.push(Out::Object(self.bound(binder, &binding, callee)));
                    bindings.push(binding);
                }
                Err(failure) => {
                    let failed = vec![
                        ("failing_position", Out::Number((parameter + 1).into())),
                        ("discarded_bindings", Out::List(rows)),
                        ("failure", Out::Object(failure)),
                    ];
                    return (Out::List(accesses), Err(failed));
                }
            }
        }
        (Out::List(accesses), Ok((bindings, Out::List(rows))))
    }

    /// Follows a pattern into an argument. Gives the variable at its end, if it has one, with its
    /// value, or says why the argument does not match.
    fn try_pattern(
        &self,
        pattern: &Pattern<'t>,
        parameter: usize,
        argument: usize,
        accesses: &mut Vec<Out<'t>>,
    ) -> Result<Option<(&'t str, usize)>, Members<'t>> {
        let mut look = |access, depth: usize, value, found| {
            accesses.push(Out::Object(vec![
                ("access", Out::Text(access)),
                ("phase", Out::Text("RuleSelection")),
                ("parameter_position", Out::Number((parameter + 1).into())),
                ("payload_depth", Out::Number(depth.into())),
                ("reference", self.values.name(value)),
                found,
            ]));
        };
        let header = |value| ("header", Out::Object(self.values.header(value)));
        let failure = |depth: usize, reason| {
            vec![("payload_depth", Out::Number(depth.into())), ("reason", Out::Text(reason))]
        };
        let tag = |choice, count: &Nat, number: &Nat| {
            let (count, number) = (Out::Number(count.clone()), Out::Number(number.clone()));
            Out::List(vec![Out::Text(choice), count, number])
        };

        let mut value = argument;
        for (depth, (choice, number)) in pattern.constructors.iter().enumerate() {
            look("pattern-header", depth, value, header(value));
            let content = self.values.content(value);
            let Content::Case { choice: found, count, number: observed, payload } = content else {
                return Err(failure(depth, "non-case"));
            };
            if (found, observed) != (choice, number) {
                let mut failure = failure(depth, "different-tag");
                failure.push(("expected", tag(choice, self.choices.count(choice), number)));
                failure.push(("observed", tag(found, count, observed)));
                return Err(failure);
            }
            let obtained = ("obtained_reference", self.values.name(*payload));
            look("pattern-payload-reference", depth, value, obtained);
            value = *payload;
        }
        if let Inside::Variable { name, .. } = pattern.inside {
            return Ok(Some((name, value)));
        }
        let depth = pattern.constructors.len();
        look("empty-payload-header", depth, value, header(value));
        match self.values.content(value) {
            Content::Tuple(fields) if fields.is_empty() => Ok(None),
            _ => Err(failure(depth, "non-empty-payload")),
        }
    }

    /// Says that no rule of a called definition was tried, because the call was refused.
    pub(super) fn leave_rules(&mut self, call: &Frame, target: usize) -> Result<(), TooLong> {
        let mut line = self.rules_line(call, target);
        line.push(("phase", Out::Text("WorkCheck")));
        line.push(("selection", Out::Text("unreached")));
        self.ledger.between("rule-selection", call.site, line)
    }

    /// What every line about the rules of a called definition says.
    fn rules_line(&self, call: &Frame, target: usize) -> Members<'t> {
        vec![
            ("visit", number(self.ledger.visits(call.site))),
            ("activation", number(call.activation)),
            ("target", Out::Text(self.start.definitions[target].name)),
            ("ready_arguments", self.ready_arguments(call)),
        ]
    }
}
