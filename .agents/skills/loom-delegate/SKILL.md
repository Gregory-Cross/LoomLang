---
name: loom-delegate
description: Split a Codex card's work across subagents and check what comes back. Independent parts run at once, at your own model and effort when they need it, and bulky mechanical work goes to a cheap Terra leaf. Use it whenever work splits into parts or briefing a task is much faster than doing it.
---

# Compose and delegate

## When a child pays

A subagent is more than a cheaper pair of hands for easy work. Use one when writing a good brief takes much less time than doing the task. Use one above all when the work splits into parts that don't wait on each other. Three children reading three packages finish in the time one would take, while you get on with your own part.

A child also saves twice. Its reading stays out of your context, and every later step of yours pays for that context, so you gain time now and usage later.

Hard work qualifies too. A well-briefed child at your own model and effort can work through one part while you work through another. You keep the judgment that joins the parts.

Skip a child in three cases:
- the brief would take about as long as the work;
- nothing else can move until you have the result;
- you need the reading in your own context to judge it.

AGENTS.md lets a session assigned a card delegate one level, unless the card forbids it.

- **Send:**
  - independent parts of a larger task, run side by side;
  - a first pass over one part of a hard question;
  - inventories, counts and hash tables over many files;
  - pulling named facts or passages out of long documents;
  - summarizing a finished log;
  - checking a list of citations against their sources;
  - mechanical tables or file sets built by exact rules.
- **Keep:** the final verdict, findings you will sign, owner or authority questions, and an independent review the card gives you. A child may gather evidence or draft a part for these, but the judgment and the check stay yours. Also keep anything you could finish faster than you could brief it.
- **Model:** set both model and effort on every spawn, with an exact model ID from the table below. The spawn list also offers previous generations (`gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna` and older); never use them, and never ask for a bare "Sol" or "Astra" (owner, 2026-11-24: helpers asked for as "Sol" ran on `gpt-6.1-sol`). If a pair is refused, do the work yourself and say so; never substitute silently.

| Work | Model | Effort |
|---|---|---|
| Purely rote, by exact rules (inventories, hashes, extraction) | `gpt-6.1-terra` | `low`; `medium` when anything in it could go wrong |
| Plain lookups and easy, bounded work | `gpt-6.2-sol` | `low` or `medium` |
| Reading that needs sense, tracing, intricate rules, a part that needs your judgment | `gpt-6.3-astra` | `medium` |
| Drafting or editing code | `gpt-6.3-astra` | `medium` |

  No other model or level: Sol at `high` costs more usage than Astra at `medium` (owner, 2026-12-21). A child never runs above your own effort, and work that needs more goes back to Claude A. More effort can't make up for missing inputs.
- **Run independent children at once,** and work on your own part while they run.
- **Keep the child small:** use `fork_turns="none"`. Give it one outcome, exact input paths or hashes, the output's shape and size limit, where it may write (its own scratch only), and this line: "You are a leaf: no subagents, Git, network, native builds, slots or repository writes. Use full paths in shell commands. If you refuse a part or a safeguard stops you, say so and stop." Batch related questions into one child. Don't pass it the card or this conversation.
- **Check before relying on it:** re-derive a sample with your own finite check, such as a re-hash, a regex or a spot read, and check everything decisive in full. A child's word is not evidence. If the sample fails, do that part yourself rather than stepping up through models.
- **Refusals:** if a child refuses or a safeguard stops it, stop that work and tell Claude A in your HANDOFF. Don't reword the brief to get past it, and don't give it to another child.
- **Time:** waiting for children counts against your card's seal target. Children running in parallel usually shorten it.
- **Report:** one line in the HANDOFF: what went to which child, the requested model and effort (and the effective ones if exposed), and what you checked. No grades or telemetry.

The rest of this skill covers larger splits.

## Larger splits

Split only where useful independent work can run while you do your own part. Keep dependent steps in order: for example, one child gathers evidence, then another edits, then a third checks the edited bytes. You own the plan, and children never delegate.

**Roles.** `.codex/agents/` holds five: `loom_extractor`, `loom_investigator`, `loom_tracer` and `loom_reviewer` read only, and `loom_finisher` writes on the paths you assign. A role defines a responsibility, a skill defines a method, and neither gives a permission. Roles name no model, so choose it from the table. If the spawn tool has no role selector, put the role's text in the brief and don't claim that the role file or its sandbox was applied. Never invent spawn parameters.

**The brief for a larger part** holds:

- one outcome and a few criteria for success;
- exact input paths with their hashes;
- the role, and the skills it needs, as text or as paths it can read;
- what it may read, where alone it may write, and the exact commands it may run;
- the output's shape and size limit, when to stop, and what is excluded.

**Capacity.** Choose the number of children by useful independent work and by what the host allows. A refusal by the host is no reason to spawn around its limit. After a passing capacity failure, check the child's status, wait, and try the same assignment again while other work continues; don't start a second copy or change the model.

**Writing.** Children write only in their own scratch. If your card makes you the repository writer, you make the repository writes yourself.

## Integrate and verify

Read every changed path and all decisive evidence. Check the required answers, their conditions, and that everything else is unchanged; passing tests alone don't show quality. Use [loom-source-evidence](../loom-source-evidence/SKILL.md) to check claims against their sources.

Bind later work to the bytes that were really returned or merged. If you change something that was reviewed, the review covers only the earlier bytes. When you repair a delivery, keep the original and its faults.

Finish with the result, the checks, what was left out, and any real blocker. Claim no adoption, freeze, acceptance or publication.
