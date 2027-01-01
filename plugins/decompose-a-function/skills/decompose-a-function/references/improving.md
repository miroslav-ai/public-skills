# Improving what already runs

Read this when something exists and disappoints: an automation that gets things wrong, or a process
run by people that is too slow. Also read §4–5 after every build.

## Contents
1. Which kind of problem it is
2. Repair an automation
3. Shorten a process
4. The workflow list
5. The check-back

## 1. Which kind of problem it is

| What they describe | Do this |
|---|---|
| A prompt, skill, scheduled task or script gives poor results | §2 |
| Steps done by people take too long, or nobody likes them | §3, then build the steps that survive |
| It works, and they want it to do more | Check §5 first, then design the addition (`building.md` §3) |
| Nobody uses the output | Stop it. Ask who would miss it before you improve it |

## 2. Repair an automation

**Collect the evidence.** You need its instructions, one real input, what it produced, and what the
person changed that into. The last one matters most: each edit they make every week is a rule nobody
wrote down. If something is missing, fix what you can see, mark the rest as a guess, and ask for the
pair.

**Make it safe first.** If it sends, publishes or writes on its own while it's known to be wrong, the
first proposal is to switch it to leaving a draft until it has earned sending back (§5).

**Find the cause, not the symptom.**

| Symptom | Usual cause | Fix |
|---|---|---|
| Leaves things out without saying | Nothing checks completeness | List every item first, account for each one in the output, and print the counts (found, included, left out and why) |
| Rewritten by hand each time | The standard lives in someone's head | Turn each repeated edit into a rule, and add one good finished example |
| Wrong numbers, different each run | A model doing exact work | Move that step to a script; the model only writes around the result |
| States things nobody can trace | No sources asked for | Cite the source row or link for each claim; "not found" is an allowed answer |
| The approver waves it through | Too much to check | Show only the exceptions, with the reason each one is there |
| Doesn't run, or runs on nothing | Expired access, changed source, a trigger nobody phrases that way | Fix the access or trigger, and make an empty or failed run send a message |
| Was fine, then got worse | The source or the work changed | Compare an old input with a new one; add a check that stops when the format changes |

There is often more than one cause. Fix the one that does most harm first.

**Test old against new.** Run the new version on the same input that went wrong, and on one the new
rules weren't written from: matching the example you learned from proves little. Best is an input that
used to come out fine, which also shows the fix broke nothing. Test a prompt or skill in a fresh run,
and retest after the last edit (SKILL.md, "Finish"). Show both results side by side: what was wrong,
what it says now. If you can't run it here (no access to the source), say so, hand over the new version
with the two inputs to try, and don't call it fixed.

**Change the live version only on their yes.** Keep the old version beside it and say how to go back.

**Know when to stop.** If people still rewrite about a third of it after two fixes, the work is
judgement: let the automation collect and structure the material, and give the writing back to a
person. Say so plainly; retiring an automation is a good result.

## 3. Shorten a process

Separate two times, because they have different cures: **hands-on time** (someone works on it) and
**waiting time** (it sits in a queue). AI cuts hands-on time. Most slow processes are mostly waiting,
and that is cut by changing the order, the batch or the owner, often in one conversation.
`decompose.py` measures hands-on effort only, so never quote its figure as a shorter lead time.

1. **Write the steps down** as a table: step, who, hands-on time, waiting time before it. Guess the
   times, mark them as guesses, and ask for the dates of the last five to ten real cases.
2. **Go through it in this order,** and stop when the remaining steps are good enough:
   1. **Remove** steps nobody would miss, and questions asked twice.
   2. **Release** work from batches ("every Thursday") and from approvals that never change anything.
   3. **Run in parallel** what doesn't depend on the step before it.
   4. **Give it one owner** who sees every case and chases the stuck ones.
   5. **Automate** what's left: take those steps to phases 2–4 in SKILL.md.
3. **Keep the gates that protect something.** A legal, security or financial check may move earlier or
   handle only exceptions, but dropping it is the accountable person's decision, by name.
4. **Show before and after:** the new order, who does what, which wait each change removes, and the
   expected lead time as a range that depends on the real dates from step 1.
5. **Pick the first change** they can make this week without building anything, and the first thing
   worth building. Offer to build that one now.

## 4. The workflow list

One `workflows.md` in the project's shared folder if the session has one, otherwise in the folder
they work in. It is what lets a later conversation improve a workflow without being told everything
again. If nothing you write here will last, show the entry and ask them to keep it.

The entry format is in SKILL.md, "Finish".

- Say where you're putting it the first time, then keep it up to date without asking.
- Add a line under "Changes" for every fix: what went wrong → what changed. Read those lines before the
  next fix, so an old mistake doesn't come back.
- No client data, passwords or keys in it. A retired workflow stays, marked "stopped" with the reason.
- Corrections to *their workflow* go here. Corrections to *this skill* go under "After the job".

## 5. The check-back

Two to four weeks after a build or a fix, ask three things:

1. How long does it take now, including checking it?
2. What do they still change by hand?
3. Did it miss or invent anything?

Then choose one and write it in the list: **keep** it; **fix** it (§2); **trust it more**, such as
sending without approval, only after several clean runs in a row and only where the accountability test
(`method.md` §4) allows it; or **stop** it. If it saves less than it costs to check, stop it.

If the session can schedule things, offer a reminder for the date. Otherwise the date in the list is
enough: when you read the list and the date has passed, ask the three questions.
