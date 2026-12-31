# Client work and regulated teams

Read this when the work is a client's rather than the person's own organisation, and in Phase 1
for a law firm, an in-house legal team or a software delivery team. It covers who signs, whose
access counts, and what gets handed over.

## Contents
1. Whose work changes three things
2. Law firms and in-house legal teams
3. Software delivery and implementation teams
4. Handing a build over to a client

## 1. Whose work changes three things

Often the person is a consultant, trainer or implementation partner running this *for a client*.
Three things change, and each is easy to get wrong:

- **The accountable people are the client's.** Gate owners are named by the client, not filled in
  from your own team.
- **The access is the client's.** Their systems aren't reachable from your session, so every tool
  starts `unconfirmed`. Their data comes into your workspace only with their agreement, and where you
  act as their processor, their contract or DPA decides, not your own policy.
- **What you build is a prototype plus a handover pack.** Build it here on sample or anonymised
  input, then hand over what their own Claude organisation needs (section 4). Say plainly what lives
  in your account and what has to be set up in theirs.

## 2. Law firms and in-house legal teams

Two constraints shape everything downstream, so ask about them in Phase 1:

- **Which client data may go into which tools.** Confidentiality decides `access` before any
  connector does.
- **Who signs.** Professional responsibility decides the gates.

`method.md` §4 ("Legal practice") has the accountability specifics, and `session.md` a run sheet
for a legal team.

## 3. Software delivery and implementation teams

For migrations, rollouts and support for client systems, the same two questions come first, in
this shape:

- **Client data in migrations and support.** The client is usually the controller and you the
  processor; copying production data into an AI tool needs their OK, and health or other
  special-category data raises the bar further. That decides `access`.
- **Named sign-offs.** Client acceptance and go-live are signed by a named person on each side;
  production changes and data deletion are irreversible, so they're gates, not steps.
- **Script territory.** Field mapping, migration validation and record counts are deterministic:
  a script, not an agent. Drafting answers to support tickets is draft → approve; incident
  communication to the client stays human.

## 4. Handing a build over to a client

- **Skill:** the packaged `.skill` file for their admin to upload. A save card would land it in
  your account, not theirs.
- **Scheduled task:** a task created here runs in your account on your connectors. Hand over the
  standalone prompt, cadence and gate for them to create in theirs, unless you're working inside
  their organisation.
- **Everything else:** the validated `.spec.yaml` files, each with a named owner, and the access
  each one still needs on their side.
