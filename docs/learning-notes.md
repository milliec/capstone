# Learning Notes

A running journal of lessons from building this capstone. Written for a product designer learning how
AI agent systems and product requirements are put together. Newest themes can be added at the end of any
section.

> These are general lessons. No confidential details belong here.

---

## 1. Product and requirements practice

**Traceability: bucket → requirement → test.** Every requirement links back to a reason and forward to
a test. Example: MD-006 ("dates by deterministic code") → FR-011/FR-012 → AC-010 ("Sunday rolls to
Monday"). Anyone can ask "why does this test exist?" and follow the chain back to the brief. It is the
same idea as linking a design decision to a research insight.

**One source of truth, then link to it.** The PRD *refers* to the system description ("SD AC-010")
instead of copying it. Copies drift apart the first time someone edits only one. It's like using
components in a design system instead of detached copies.

**Scope hammering (Shape Up).** When a feature is valuable but outside the core question, don't drop it
silently. Name it, say why it waits, and protect the path back. *Example:* filing status was put out of
scope, but every calendar entry got a stable ID so status can be attached later.

**Inferred needs are hypotheses, not findings.** A PRD restates user needs; it doesn't collect them.
When no one has been interviewed, say so openly. Labelling needs as "inferred" tells everyone
downstream what is still unproven, and what to update after even 2–3 interviews.

**Surface conflicts, don't resolve them silently.** When an instruction ("one approval gate") clashed
with an earlier decision ("three gates"), the right move was to ask, then record the decision and the
reason. A reviewer can then tell a deliberate choice from a mistake.

**Writing exact tests exposes hidden assumptions.** Turning the PRD into stories with exact pass/fail
values revealed that "18 calendar entries" silently depended on a human decision at a gate. Vague
requirements hide that kind of dependency.

**Trace features to evidence, not just to other requirements.** The readiness check found that every
PRD feature traced to the system description, but none traced directly to the evidence (MRD). A chain
of requirements pointing at requirements can look complete while its "why" is missing. Each feature
now says which user need and which piece of evidence it serves.

**A good readiness test: could you argue with it?** Documents are ready when they make specific claims
someone could disagree with ("22 entries", "tax deadlines don't roll"). Vague documents can't be argued
with, so they can't be checked either. Listing the calls the PM made alone, and asking the owner to
confirm them, turns hidden assumptions into decisions.

**Name the stakeholders you leave out.** The filing parties (AIFM, administrator, auditor) do most of the
real work, but they aren't MVP users. Listing them explicitly, with what they get now (a "who files" field)
and later (notifications), shows they were excluded on purpose, not forgotten.

**Background context explains the problem; it isn't a requirement.** Notes on overlapping regulatory
layers made the problem clearer, so they went into the evidence note, labelled "not verified". Nothing
in the requirements depends on them.

**Don't cut scope before there's an estimate.** Six-week fit was unproven, but cutting features without
an estimate is guessing. The decision was to keep full scope, ask the architect for an estimate, and
keep a proposed cut line ready in case it's needed.

**New features can break old absolutes.** Adding "reopen a rejected rule" contradicted a criterion
saying a rejected row is "never" sent on. "The system never changes an entry" clashed with the system
marking entries out of date. When adding a capability, search for "never", "only" and "always" in what
already exists, and reword them so they say exactly what is forbidden.

**A new action belongs in every list of actions.** Adding "reopen" and "decline" updated the stories
for them, but two lists elsewhere still named only the old actions: who may act (the access rule) and
which decisions need a logged reason (the audit log). Searching for the new requirement's ID won't find
these, because they never mention it. After adding an action, also search for the old list, such as
"approve, edit, reject", and add the new action wherever it appears.

**"Extensible" is only checkable with scenarios.** A quality goal like "make it extensible" can't be
tested on its own. It became checkable once it had two concrete walkthroughs for the architect (a new
fund regime, a new marketing country) and rules any extension must pass (the old answer key still
matches, no check or approval is weakened). Sorting variation into regulation, fund terms and client
policy also helped, because each changes in a different way and has a different owner. Write paper
scenarios as questions for a specialist, not legal findings, so they don't read as a coverage promise.

**Cut scope by removing the text, not by labelling it.** The architecture document marked cut
features "future scope" but left their full design in place. An AI build agent reads the whole
document and builds what it finds described, so a label is a weak fence. Each later fix added more
text on top, and the file grew while it was being corrected. The repair was to rewrite it as a short
MVP version, list everything deferred once in a "Future Work" section, and keep the long version in
git history under a tag. It's the same reason a design file shouldn't keep abandoned screens on the
main page with a "not for build" sticker.

**A plan with no capacity number can't be checked.** "I'll commit the time it needs" sounded
reasonable, but it meant nobody could compare the estimate with anything. Once the number was written
down (five days against an estimate of about 45), the gap was obvious and the real trade-offs could
be decided. State how much time you have before judging whether a scope fits.

**Build last what you would cut first.** A plan can name what gets dropped if time runs short, but
that only works for work not yet started. The estimate listed the visual pass before the planted demo
row, while the drop order said the visual pass goes first. Built in the listed order, the time would
already be spent on the thing meant to be cut. Whenever you write a drop order, check that the build
order is its reverse, and say that the numbering of a list is not its sequence.

**A cap is not a budget.** I wanted model spend down to about US$15. Lowering the per-run cap helped
the worst case, but caps only limit what one run or one activity can cost; they can still add up past
the target. The real saving came from asking which model calls teach me something: building against
stand-in agents costs nothing, and real calls are kept for measuring, tuning, evaluating and the demo.
The total is enforced by the one thing that can enforce it, the prepaid balance. Lesson: set a cap for
the worst case, a call count for each activity, and let the money you load be the budget.

**Not every file needs to stay in sync: sort them into three tiers.** The architecture document grew
past 2,600 lines, and keeping every file up to date with it is not realistic. Sort files into
*sources of truth* (the PRD and the SAD; each fact lives in exactly one), *derived* files (the Build
card, the setup notes, the public summary; they point at the source by ID such as DL-40 instead of
re-explaining it) and *logs* (like this one; they only grow). A derived file may also be frozen on
purpose with a banner ("as of 12 Nov, see the SAD for changes"), which is better than a copy that is
quietly wrong. Also, a long reference document needs a one-page working copy. The Build card is
that copy, and agents should be pointed at it plus one named section, not the whole file.

**Personas that may not edit each other's files need a message board.** The product manager persona
cannot change the SAD, and the architect persona cannot invent requirements. That is a good
boundary, but it left the operator copy-pasting text between chats. The fix is one shared file,
`project-context/handoffs.md`: a persona asks for a change by writing a short entry (who it is for,
which IDs it touches, what should change, why), and the owner of the file makes the change and
records the outcome. A table of who owns which file keeps this working as more personas join.
Entries refer to IDs and never copy the text of a decision.

**Put decisions in files, not in the chat, especially if you switch models.** Switching the model
in the middle of a session keeps the conversation history, but a different model can read the same
vague instruction differently, and the first message after a switch is slower and costs more. A
decision that exists only in the chat is the one most likely to be misread or lost. Write it into
the file that owns it, and look at the diff after a model switch before accepting edits. This is
about the tool used to build the project, which is separate from the model the product itself will
call (DL-40).

**A story about a project goes stale when the project decides.** The case-study site was written
during Define. When the architecture was settled, about a dozen of its claims quietly became wrong:
it said an AI agent checks the quotes (code does, DL-14), showed a "not confirmed" weekend rule
(retired, DL-19 update) and had an Edit button (cut, DL-22). Nothing broke; the words just stopped
being true. The fix was a fact-check against the latest decision log, not against a summary, because
the summary was itself a snapshot from two days earlier. Lesson: anything that describes the project
from outside (a portfolio, a pitch, a README) needs a re-check whenever a phase closes. It's like a
case-study deck that still shows last quarter's screens.

**Two personas writing at once can take the same number.** The backend persona picked the next free
handoff number, H-063, and opened a pull request. While that request waited, the frontend persona
merged its own entry, also called H-063, at the same spot in `handoffs.md`. Neither had done anything
wrong: each checked the numbers on `main`, but the other's entry was still on a separate branch. The
clash showed up as a request that could no longer merge, and the fix was to renumber the late one
(H-064). Lesson: when several people or agents add to a shared numbered list, check the highest number
on every open branch right before committing, not when you start writing. It's like two designers
both naming a new frame "v3" in shared files: whoever saves second has to rename.

**A "never" with its exception kept somewhere else reads like a broken rule.** The architecture
said the General Partner's calendar "never" receives reasoning data. A later change showed the reasoning
the specialist had confirmed, and a reviewer reading that one line would have called it a breach. The
code was right: another part of the document, written weeks earlier, already said the confirmed reason
is shown. The rule and its exception just lived in different places, and the rule used a loose label
("reasoning data") instead of listing what it meant. The fix was wording only: list exactly what is
never shown (drafts, flags, unconfirmed model text, the specialist's private notes) and name the one
exception in the same sentence. Lesson: when you write "never" or "always", put the exception right
next to it, or the next reader will enforce the wrong rule. It's like a style guide saying "never use
red" on one page and "red for errors" on another: the second designer to read it follows the first.

**Closing an item in its home file leaves it open everywhere else, and its owner may already be on
it.** The security file marked SEC-010 and SEC-012 closed, but the deploy runbook and the
architecture document still listed them as open, in three wordings between them. The architecture
persona could fix its own file, not the runbook, so the plan was a handoff to the devops persona.
Before writing it, a look at the other working copies (`git worktree list`, then `git status` in
each) showed a devops session already had the runbook fix in progress, unsaved. A handoff would have
asked for work already being done. Two lessons. When a status changes in the file that owns it, search
the other files for the same ID (here `grep SEC-010`), because each copy is out of date until someone
edits it. And before asking another persona for a change, check whether they are already making it.
It's like asking a colleague to update a screen they have open on their desk right now (#340).

## 2. Designing AI agent systems

**Why I build this by directing a team of agents.** Two reasons. First, I want first-hand experience
of how AI-native product teams work, because that is the kind of design role I'm aiming for. Second,
the product is about people approving AI work, so I wanted the same discipline in how it is built:
every decision written down with its reason, owned by one agent, and checkable later by me or the next
agent. Prompting one long chat would have left the decisions in a conversation that ends.

**Use AI where judgement is needed, plain code where correctness is needed.** Agents read text and
judge applicability. Dates are calculated by ordinary code, because code gives the same answer every
time and can be tested without a model.

**A quote check is not a meaning check.** Checking that a quote really exists in the source is like
checking that a citation is in the bibliography. It doesn't prove the sentence citing it says the same
thing. Extraction errors usually happen exactly there: right paragraph, read wrongly. That's why the
verifier also checks that a row's fields match its own quote.

**A separate checker catches what the maker misses.** The verifier must not be the agent that
extracted the row, for the same reason a designer doesn't usability-test their own work.

**Under uncertainty, choose the cheaper mistake** (design principle P-1). In compliance, an extra
calendar entry costs minutes; a missed filing is a breach. So: unsure if an obligation applies → include
it as a precaution; unsure if a deadline rolls past a weekend → keep the earlier date. Good systems make
the cheap mistake the default.

**Workflow or agent? Ask who decides the next step.** In a workflow the path is fixed by design, even
if each step uses AI judgement (extract → verify → judge applicability, always in that order). In an
agent the model decides what to look at next and when it's done. Change monitoring is agentic: an
amendment might affect one duty, several or none, and the system has to work out how far it reaches. The
product manager requires the behaviour. The architect decides whether it is built as an agent.

**Test the "none" case.** When a system decides its own scope, over-reaching is the likely failure. A
test where the right answer is "nothing is affected" is as important as one where something is.

**Words that mean two things cause bugs.** "Pending confirmation" (a precaution the GP should see) clashed
with "pending" (not yet approved, which the GP must never see). Renaming it "precautionary" removed the
contradiction. This is UX writing as a correctness tool.

**A skill on disk is not a skill in use.** Cursor finds project skills in `.cursor/skills/`, but an
agent only reads one when it decides the description fits the task. Personas don't load skills
automatically. A short rule that names the skill and the files it matters for makes it reliable. Even
then, a rule is guidance: approvals are only enforced by code that refuses the action.

**"Never" means the button doesn't exist.** In an approval map, an action marked Never (an agent
publishing, approving a row whose quote failed) must be missing from the system, not hidden behind a
confirmation. A confirmation is an Ask; a missing capability is a Never.

**Recovery paths need the same guards as the main path.** Reopening a rejected rule needs a reason. If
editing that rule had also sent it back for review, it would have been a second way back with no reason
asked for. The fix was to make rejected rules read-only until they are reopened. And a warning notice
reduces harm without preventing it, so the requirement says so.

**Decide who owns each step before deciding the shape of the system.** The architect's first move was
not "how many agents?" but a table: for every step a user sees, is the owner a model, plain code or a
person, and how bad and how reversible is a mistake there? Four facts about language models decide it.
They are probabilistic, so they may draft but never record. They have a knowledge cutoff, so they are
never asked what the law says from memory. They have limited working memory, so each call gets only
what that step needs. And they are steerable by their inputs, so nothing they say changes state. Once
the table existed, the "agent" wording in one requirement resolved itself: a word-for-word quote check
is a string comparison, so it belongs to code even though the requirement called the whole
verification step an agent. The verifier is still separate from the extractor; part of it is just not
a model. The note went to the operator as an open question, because an architect may reinterpret a
requirement's wording but must say so.

**Three named agents do not make an agent system.** The extractor, verifier and applicability judge
are three model roles, but the order they run in is written in code and a person sits between them.
That is a workflow. It would only become an "agent" if a model chose which role runs next. One pattern
was rejected for a reason worth remembering: evaluator-optimizer, where the checker's flags go straight
back to the maker, who revises until the checker is happy. It sounds efficient, but it would let a
model change a rule in response to a flag, and the whole point of the design is that only the
specialist does that. When a human is supposed to close a loop, don't automate the loop.

**"Try again" is only safe if the system knows what "again" means.** Re-running a failed step sounds
harmless until the second attempt adds six new rows next to the six from the first. The fix is a
label on every output, the idempotency key: run + step + which row + which version of the input. An
output with the same label replaces the old one instead of piling up. That is also why a retry limit
("three goes, then stop") was decided together with the key: without the key, a limit only caps how
many duplicates you get.

**A library's helpful defaults can quietly undo a design decision.** CrewAI can automatically re-ask
the model when its answer fails a check, and its house rules suggest at least two automatic retries.
Both sound safe. But the design had already decided that a bad answer is shown to the specialist
rather than retried, because silent retries hide systematic failures and spend budget. Following the
default would have rebuilt the "let the model fix itself" loop the design rejected. The fix was to
switch those defaults off and write down why, so the next person doesn't helpfully switch them back.

**The six CrewAI adapter deviations, and what each one protects** (SAD §2, decision log DL-21). The
project's CrewAI rule file gives sensible defaults for crews that *write documents*. This system's
crews return *data* that people check, so six rules needed a different answer:

| # | The rule said | We did instead | Because otherwise… |
|---|---|---|---|
| D1 | Retry a failed agent at least twice | Retry once, and only for network-type errors | …repeated failures would be hidden from the specialist and quietly cost money |
| D2 | Pass each task's output into the next task's prompt | Build every prompt from stored data | …the verifier would read the extractor's work and tend to agree with it, which is the very bias a separate checker exists to avoid |
| D3 | Describe the expected output as headings and a file path | Describe it as a typed data schema | …the rule fits documents, not data a program validates |
| D4 | Write each task's output to a file | Store it in the database; export traces after every evaluation run | …a file would be a second copy outside the rules that stop duplicates and edits. The export is required, and a test fails the run if it's missing, so the evidence trail isn't lost |
| D5 | (library default) Re-ask the model when its answer fails a check | Never re-ask; show the failure | …that is the "let the model fix itself" loop the design rejected. The cost is a lower first-try success rate, so the week-1 spike measures it |
| D6 | Put a human review step inside the task | The three gates in the backend are the review | …gate status would live inside the workflow engine, a second place that has to agree with the backend |

**How they were recorded matters too.** I first wrote the deviations straight into the architecture
document, then said there were two when there were really five plus one interpretation. The operator
stopped it: nothing gets recorded until each one is reviewed, with the rule quoted word for word, its
line number, the decisions it clashes with, the justification and the risk. Checking line by line is
what found the other four. A deviation is a decision, so it needs the same review as any other.

**A backstory is for reasons, not a résumé.** "You are a world-class expert with 20 years of
experience" gives the model nothing to act on. A useful backstory has four parts: who the agent
works for, which mistake costs that person most, the habits that follow from that, and the trap (a
case that looks like it fits but doesn't). Reasons matter because rules only cover the cases you
thought of. An agent that knows *why* it copies exactly ("a quote one word off costs the specialist
more than a gap") can handle a case no rule names. A quick test: if deleting a sentence wouldn't
change what the agent does, delete it. The same split keeps agent and task apart: values and reasons
go in the agent (role, goal, backstory), steps go in the task. Template: `docs/agent-card-template.md`.

**A time limit is only real if something enforces it, and it must leave room for its own retries.**
The plan said a stage had 180 seconds, yet one extraction call (90 s) plus its retry (90 s) and one
verification call (60 s) already needed 240. The library's own "max execution time" also turned out not
to stop a call already running. The fix is one rule everywhere: each call gets a timeout and one retry,
a stage's limit is the sum of its calls *with* their retries plus a margin, and the backend's own timer
ends the stage. Results that arrive after the stage has failed are thrown away but still paid for.
When a document gives the same limit in three places, add them up and check that they agree.

**A guardrail should block the mistake, not the topic.** The rule "refuse any date in an agent's
output" sounded safe, because a model must never work out a deadline. But a correct quote from a law
can contain "31 October", and a correct rule can name the "Law of 17 December 2010", so the strict
rule would have failed right answers. The fix was to say what the real risk is: refuse a date the
agent *wrote itself*, allow one *copied word for word* from the text it was given. Two small details
mattered too: month names only count when capitalised (so "rule 3 may apply" isn't read as "3 May"),
and the checker that only copies evidence needed no date check at all. A rule like this only shows
its flaw when real text runs through it, so the spec should be updated from what the build found
(H-052).

**When a model splits one rule into two, first decide what "one" means; don't add machinery yet.** The
real model read one sentence that gave two actions with the same deadline and wrote two rules. The
system refused to build the calendar, because two rules gave the same calendar-entry ID, and it did so
cleanly: no half-finished calendar, the reason written down. The question was how to stop it. One
answer was to put the action into the ID so the two rules stay separate. But the ID would then depend
on a label the model writes, and the same deadline could get a different ID on every run. The other
answer was to say in the instructions that one sentence with one deadline is one row. We chose that, and
kept the refusal as the safety net. The model split the sentence in three of four real tries and not in
the fourth, so the instruction makes a split less likely but cannot prevent it: one try is not a rate.
It's like a form where two lines mean the same thing: you first decide whether they are one question,
before you add a rule to catch people who fill in both (H-087).

**Editing the spec does not change what the model is told.** The instructions the model reads were
a copy in a code file, not read from the design document. So the document said "merge" while the
model still read the old wording, until someone copied the sentence across and released it. When a
decision changes what a model is told, find where the model's text really lives, hand that copy to
whoever owns it, and hold the next real run until it lands. It's like updating the style guide
and finding the old wording still printed on the signs (H-090).

**A safe default has a cost, and someone else pays it.** When the model is unsure about a rule, we keep
the rule and show it with a "may not be required" label, because missing an obligation is worse than
showing one too many. That is a sound choice, but it moves the cost to the reader. The first real
run produced 22 dates and 21 of them carried the label, while the practice demo showed only 4. So the
demo data had hidden the problem: a precaution looks cheap until real output shows how often it fires.
Write the cost down next to the decision (here, the General Partner may start to ignore the "maybe"
dates), say why it is acceptable now, and name the fix you have not built (the specialist settling
more of the "unsure" rules before they reach the General Partner). Note too that the fix may need a
second decision of its own: confirming routine rows together would break the rule against bulk
approvals. It's like a smoke alarm that goes off whenever you cook: it is safe, and it still teaches
people to take the battery out (DL-63).

**"Is it in the source?" is a weaker test than "is it the right thing?".** The extractor was putting
the group a rule covers ("Registered entities") into the field for who files. A check that only asks
whether the value appears in the source paragraph would have let it through, because the source does
say those words. So the second check also asks where the words came from: a value that sits inside
the applicability sentence is the group covered, not the filer, and is refused. Test the mistake you
saw, not just the rule you wrote down (H-115). And a check that flags a row (shows it, keeps it, lets
the specialist decide) is not the same as one that blocks it; say which one you built and why.

**A safety setting that can never trigger still has a cost, so check that it can trigger.** The design
set the agent framework's rate limit ("at most 30 requests a minute") as a ceiling against bursts. But
the limit counts per crew, each crew sends one request, and our calls run one after another, so the
count can never get past 1. It limited nothing, and behind the scenes each request left two or three
small timers running for good (H-128). When you add a guard, ask two questions: what does it count
across (one call, one run, the whole app?), and can that count ever reach the limit? If the answer is
no, it is decoration with a running cost, and removing it is a design decision, not a tidy-up (H-131). Before
removing one, find where it came from: this one was written into the framework's own CrewAI rule
("set at crew level for budget stability"), so dropping it meant formally breaking that rule, which
needed the operator's yes and a named exception (D7, DL-68), and a reason the budget is still safe.

## 3. Testing and evaluation

**An answer key is how you prove the agents work.** QA runs the agents on the mock sources and compares
the output to the expected results, row by row, like checking a prototype against the spec rather than
judging it by eye.

**Plant problems on purpose.** The mock data includes a paragraph with no obligation, a decoy that
should not apply, an ambiguous case, two planted conflicts, and an agreeing source (to test for false
alarms). Each one tests a specific behaviour.

**Date maths needs a script, not a person.** Month ends, leap years and weekends are easy to get wrong
by hand. A script found that "2 months after 30 June" gives 30 August with plain maths but 31 August under
the end-of-month convention.

**Make every "done" check scoreable from the record, not from being in the room.** A check timed by
hand can only be scored by someone watching the clock. Measuring review time from audit-log timestamps
turns it into something anyone can check from the evaluation report later.

**Ask whether a metric measures the system or the setup.** In a scripted demo, the specialist's edits
are decided in advance, so a "rows approved without edits" rate would measure the script, not the
agents. A metric like that only means something with real users on material nobody prepared.

**Recount any number a document hands you before you write it into a test.** The architecture document
said the G1 coverage view would list five paragraphs that no row cites in the demo set. Writing the
acceptance criterion meant counting them: 13 paragraphs are loaded, the 6 rows cite 6 of them, so 7 are
uncited, not 5. The "five" probably came from a list of four named paragraphs plus a general remark about
the secondary source, which is three more. Nobody was careless. A number written in prose is a summary
of a calculation, and the calculation is what a test needs. If QA had copied "five", the first test run
would have failed on correct behaviour, and someone would have spent time suspecting the code. The habit:
when a story states an expected count, derive it from the data and show the sum (13 − 6 = 7), so the
next reader can check it without trusting you, and report any mismatch to the owner of the source
document instead of silently fixing it.

**Test data can carry its own answers.** The mock source files had helpful "Test note" lines ("the
correct verdict is unsure") and the fund profile had a "Decides" column. Useful for people, fatal if
they reach a prompt: the agent would be reading the answer key. The fix is a loader that takes only
the paragraph text and fact values, plus a test that renders every prompt and fails if any of that
content appears. Lesson: before an agent reads a file, ask what else is in the file besides the part
you meant it to read. It's like handing a usability-test participant a prototype with your
facilitator notes still on the artboard.

**Teach the principle, not the test case.** The judge needed a rule ("a fact counts only if it
asserts what the condition requires"), but a rule that echoes a demo case makes the evaluation look
better than the model is. The rule was written generally, then checked mechanically against the demo
material for shared wording. Lesson: when an instruction exists because of a known test case, word
it so it would make sense without that case, and check.

**Changing a rule moves the wrong answers too.** When the specialist's weekend choice for two filings
became "move to the preceding working day", the two right answers changed (Sun 28 Feb → Fri 26 Feb), as
expected. So did a wrong answer the key keeps on purpose: counting from the event date instead of the
awareness date used to give 20 Feb, which is a Saturday, so under the new rule it gives 19 Feb. A test
that looks for the old wrong value would quietly stop catching the mistake. Lesson: after a rule change,
recompute the deliberate mistakes as well as the correct results. Then prove a new test can fail: put
the old value back in a throwaway copy and watch the test go red. A test that has never failed hasn't
shown it can catch anything.

**A test that fails first can catch the code, not just the feature.** The stand-in pause had a test
that swapped Python's `sleep` for a fake one that only writes down what it was asked to wait. The test
failed: the fake was never called. The code was written `def unit_pause(settings, sleep=time.sleep)`,
and Python fixes a default value once, when the file loads, so swapping `time.sleep` later changed
nothing. The fix was `sleep=None`, looking up `time.sleep` at the moment of pausing. Lesson: a
default is a snapshot, not a live link. And a "real mode never pauses" test only means something if
the matching "stand-in does pause" test exists and can go red.

**A flaky test can be a flaky outside service.** The screenshot tests now and then reported every
page of one browser session as changed, with only tiny differences in body text. Waiting longer for
the fonts did not fix it. Asking Google Fonts the same question five times did: one answer in five
pointed to a different, built-on-the-fly copy of the Inter font, which renders slightly differently.
The fix was to give the tests a pinned copy of the usual answer, so every run uses the same font
files; the app itself is unchanged. Lesson: when a test fails "randomly", look for something outside
your code that can answer differently (a font server, a clock, a network), and pin it in the test.
It's like comparing two exports of a Figma frame where a shared library font quietly updated between
them: the design did not change, the font did.

**Run a failing visual test on the untouched code too.** A two-word data change made 10 screenshot
tests fail, and an older note in the handoffs said 18 already differed, so it was not clear which
failures were new. Setting the change aside and running the same test on plain `main` gave a clean pass,
which proved all 10 came from the change. Lesson: before you report what a change broke, get a baseline
from the code without it, and do not trust an old count. It's like comparing a new Figma version with
the last published one instead of with a screenshot someone remembers. A failing picture test after a
text change is expected; the job is to list the pictures, not to re-record them, so the person who owns
the approval can see exactly what moved.

**Clicking like a person finds what a shortcut test skips.** To film a walkthrough, a script clicked
through the app with a real cursor instead of sending form data straight to the server, as the
screenshot tests do. On the demo rule it pressed "Approve rule", and the server approved it, although
the page says that rule must not be approved. The screenshot tests never noticed, because they only
ever send "reject" for that rule. It was a known unbuilt block, not a bug, but nothing on screen said
so. Lesson: a test that takes the fast route checks the pages, not the choices a person could make on
them; walk the slow route by hand or by script before showing the work. It's like a prototype where
only the happy-path hotspots are wired: the review looks fine until someone taps the other button.

**When the work sounds wrong, check the player before the work.** The launch film's music kept
playing after the film had ended. A first fix, a longer fade at the end of the film, did not cure
it. The cause was the review tool: it had been told about the music file, so it played the
whole raw track on top of the film's own edited soundtrack. Every judgement about the music had been
made on two copies at once. Lesson: a review is only as true as the thing you review in. Before
changing the work, confirm that the tool is showing exactly the file that will ship, and nothing
extra. It's like critiquing colours on a screen with night mode switched on: the notes are honest,
but they describe the screen, not the design.

**A test that goes green first time has proved nothing yet; break the code on purpose.** The first
grader tests all passed on their first run. So each grading rule was broken in turn (skip the quote
comparison, ignore extra rows, switch off the date scan) to see whether a test noticed. Five breaks were
caught. One was not: a test meant to check "the flag must cite the right paragraph" was also giving a wrong
quote, so the quote check failed it first and the paragraph rule was never really tested. A new case
that changes only the paragraph fixed it. Lesson: a check that cannot fail is decoration, and a test can fail
for the wrong reason and still look like it guards something. It's like a usability test where the task
fails because the button is hidden, not because the label is unclear: you saw a failure, but not the one you
meant to study.

**Run the grader on a pretend answer before any paid run, and read what it complains about.** The first
grading of the stand-in agents' answers said 0 of 6 rows matched, although every field but one matched. The
one field was a free sentence ("Fund is subject to Part II..." against "The undertaking is subject to Part
II...") that the spec says must match exactly. No real model will ever write the key's sentence word for word,
so that rule could never pass, whatever the agents did. It was found for free, before any money was spent,
because the grader was tried on made-up answers first. Lesson: an exact-match rule on a free sentence is a
rule nobody can meet; decide how to grade it before the first real run. It's like a spec that says "the headline
must read exactly like this mock-up": no writer ever hits it, so the review fails every time and tells you
nothing about the writing.

**Passing tests against a pretend server do not prove the real one behaves the same.** The first
real model call sent two requests where the design said one. The library had quietly sent a
second request of its own, to count the prompt's tokens, but only when it believed it was talking
to the real provider. Every test talked to a pretend server on the same computer, so none of them
could ever see it. The call still gave a valid answer and cost a fraction of a cent; the only
sign was an extra line in the log. The fix had three parts: switch the extra request off, make the
tests pretend to be the real provider, and add a guard that refuses to send any request that is not
the one kind we expect, and writes down what it stopped. Lesson: a fake can only show what you
taught it to show, so treat the first real run as a test of what the fake cannot see, and build
something that stops surprises instead of only noticing them afterwards. It's like testing a
prototype only in the design tool's preview: it behaves, until it meets a real phone with a real
keyboard that nobody drew.

**Write a clean-up rule in terms of what you can see, not what you expect.** In the second real run the
operator expected the model to split a sentence into two rows again, and rejected one as a duplicate.
This time the model had not split it. There was only one row, so rejecting it removed a real
obligation: four deadlines were missing and the calendar had 18 entries instead of 22. The run still
proved the whole path works, but it could not count as the clean "should succeed" result. We labelled it
as it happened and did not edit the record. The rule is now: reject a row as a duplicate only when
**two rows quote the same sentence**, and never a lone row. It's like deleting "the duplicate" photo
before checking there are two (H-087).

**A safety net that catches your mistake silently also hides it.** The new database upgrade has a
main way and a fallback way. The main way failed every time because of a small slip (comparing two
things that look the same but are different kinds of value), and the fallback quietly did the job,
so nothing looked wrong. Only a test that asked "which way ran?" and not just "did it work?" found
it. When you build a fallback, make the test check which route was taken. It's like a spare tyre
that swaps in without a warning light: you would drive for months before noticing the first tyre
keeps going flat (H-091).

**When a rule reads real data, keep every test away from the real data.** The new call limit counts
the real calls recorded in the operator's real files. Left alone, every test that pretended to make a
real call would have read those real counts and been refused by a limit it had nothing to do with.
So each test is pointed at an empty throwaway file, and one extra test checks that the real wiring
still names the real files. It's like rehearsing a fire drill on the building's live alarm panel:
build the rehearsal so it cannot touch the real one (H-091).

**A limit checked before each step can be passed by the step already running.** The call limit is
checked before a unit of work starts, so a unit already under way finishes, and the total can go a
few calls past the limit. That is a fair trade (cutting a call off halfway wastes the money already
spent), but write it down as a known limit and say who accepted it, so nobody later reads "70" as a
hard wall. It's like the "last orders" bell: drinks already poured still get drunk (H-091).

**Copying a number from another test copies its conditions too.** I wrote "12 model calls" from a
test that ran with the planted demo rule on; mine ran without it, so the real answer was 11 and my
first run failed. The fix was to stop guessing: the test now compares its count with the number of
requests the fake server saw. It's like quoting a recipe's baking time without noticing that the
recipe used a bigger tray (H-097).

**When two safety nets overlap, a test of the whole journey cannot tell you one of them is missing.**
I switched off the script's own "should I stop?" check on purpose, to see which tests would fail. The
journey tests still passed, because the service behind it refuses to carry on with a run that has
already failed, so the run stopped anyway. Only the small tests that call the check on its own failed.
So test each net separately, and use the journey test to prove the result. It's like a building with
a smoke alarm and sprinklers: a fire drill alone can't tell you the alarm is unplugged (H-097, PR 4b).

**An "unsure" rule has two confident mistakes, not one.** My one-line summary said the judge must
never say "doesn't apply" when it's unsure, while the evaluation focus said OBL-04 must never come back
"applies". Each line was right, but they pointed in opposite directions. Saying "doesn't apply" wrongly
drops a filing, so a deadline is missed; saying "applies" wrongly adds an extra entry, which is
annoying but safe. When you write the rule, name both mistakes ("never a confident verdict either way
when unsure"), then say which one a given test case checks and why. It's like a form field that must
never be filled in by guessing: guessing "yes" and guessing "no" are both guesses.

**A test that passes on its own but fails in the full run is often a sign of build-up, not a bad
test.** After I added one new test, an unrelated test started failing with "can't start new thread",
but only in the full run, and not every time; on its own it always passed. Counting showed the cause:
each full review in the tests left a few small background tasks (threads) running, a timer from the
agent framework that restarts itself every minute. By the end of the run about 3,800 were still alive,
close to the computer's limit of about 4,096 per program, so one more test tipped it over. Two checks
saved time: run the suite without my change (it passed, but was already near the limit), and count
what is left over instead of guessing. My first guess at a fix did not reduce the count, which is why
it went to its own handoff rather than into the feature. It's like a kitchen where each cook leaves
one pan on the hob: nobody notices until the day there is no free ring for the next dish (H-126, H-128).

**When a fix only halves a leak, divide the numbers before trying another fix.** Finding the cause of
the build-up above took a small counting add-on that recorded each timer as it was made, where in the
code it came from, and whether it was ever stopped. The first fix stopped every timer our code could
reach, and the leak only halved. Dividing the totals explained why: 1,110 made for 370 runs is exactly
three per run, while our code could see only two of them. The framework was quietly replacing its own
timer twice during each run, and the middle one had nothing pointing to it, so no clean-up of ours
could ever reach it. Without the count I would have kept trying stronger versions of the same fix. It's
like a bath that still overflows after you turn off the taps you can see: before buying a bigger plug,
count the taps, because there may be one behind the panel (H-128, H-131).

**Once a check blocks merges, a flaky test stops being a nuisance and becomes a locked door.**
The same day I turned on branch protection, a docs-only pull request was refused because one Tier 1
test failed. The test had nothing to do with my change. Before re-running, I checked two things: had
the same test failed the same way on `main` before my change (yes, earlier that day), and did it pass
on my machine (6 of 6)? Only then is a re-run honest; otherwise it is just pressing the button until
it goes green. The cause was in the test, not the app: to spy on the stage's timer it swapped out the
timer for the whole program, so a stray timer from somewhere else got counted too. A spy should watch
one door, not the whole street. It's like a smoke alarm that also goes off when the neighbour burns
toast: you can't ignore it once it is wired to lock the front door, so fix what it listens to (H-130).

## 4. Data, privacy and public repositories

**A public repo is published forever.** Treat anything committed as public, even if deleted later.
Anonymisation isn't just swapping names: dates, row counts, version numbers and feature lists can also
identify an organisation.

**`.gitignore` only works once git is switched on.** It tells git what to skip, but has no effect until
`git init`. Always check `git status` before the first push.

**Keep the real-to-fake mapping out of the repo.** A list matching real names to mock names would itself
leak the real names. The private identifier list lives only in the git-ignored `reference/` folder.

**Disagreements between documents make good test data, but not from an employer.** Conflicting
deadlines across documents are both a strong illustration of the problem and test data for the verifier.
At first the MRD summarised real internal documents. A business review caught that this is confidential
material, even with every name removed, because specific figures and document details can still identify
the source. The evidence was rewritten as an illustrative scenario for a fictional firm, built from the
conflicts planted in the mock data. Lesson: the real-name scan catches names, not details. Anonymising
names is not enough; use evidence you made up or that is public.

**A safety check needs a recorded exception, not a switch-off.** The real-name scan blocked the first
commit of the case-study site because my own first name is on the private identifier list. The fix was
one named exception for that one entry, in that repo only, written into its `CLAUDE.md` with the date
and the reason. Every other identifier is still blocked, and the capstone's own scan stays strict.
Turning the check off "just this once" would have left the site with no check at all.

**Reference files can leak too.** The design-system files I worked from named the website the style was
extracted from. They stay out of the public repo; the tokens were rewritten into the site's own
stylesheet. A file you only *used* can still publish a name you didn't mean to.

**Moving a file can break its links.** The framework's README moved from the repo root to `docs/` to
make room for a project README. Its link `CHECKLIST.md` meant "the file next to me", so after the move
it pointed at `docs/CHECKLIST.md`, which doesn't exist. It needed `../CHECKLIST.md` ("go up one folder
first"). Lesson: after moving a file, search it for links that don't start with `http` and check each
one still lands. It's like moving a Figma component to another page and checking its instances still
resolve.

**A README is the front door, not a copy.** The project README summarises the PRD in a few lines per
section and links to the detailed documents. When something is still undecided (here, the agent
roster, which waits for the SAD), the README says "planned, not final" instead of guessing.

**A stash is a shelf, not a loss.** I switched branches in GitHub Desktop while a file had unsaved-to-git
changes. GitHub Desktop put those changes aside as a "stash" so the switch could happen, and the file
went back to its last committed state. It looked as if the work had vanished. It hadn't: a stash is
changes parked on a shelf, and restoring it puts them back. Lesson: commit before switching branches,
and if "stashed changes" appears, restore them before doing anything else. It's like Figma's version
history: the work is still there, just not on the canvas.

**A public site is safe when there is nothing to reach, not when it is hidden.** The hosted demo is
open to anyone, with a role picker instead of a login. That is only acceptable because the host holds
no model key (so no one can run up a bill), only mock data, and one low-value secret. The design makes
the safe state the only possible one: the app refuses to start if a key is present. Lesson: ask "what
could a stranger reach?" before asking "how do I lock it?". It's like publishing a Figma file with
only placeholder content: you don't need a password, you need to check there's nothing real in it.

**Resetting data must not fight the rules that protect it.** The audit log is append-only: the
database refuses edits and deletes. A "reset the demo" that deleted rows would have to defeat that
rule. The answer is to replace the whole database file with a fresh one and leave the rule alone.
Lesson: when a new feature seems to need an exception to a protection, look for a way to do it that
never touches the protection. Also, a reset means the hosted audit log is a demo record, not evidence.

**Check `git status` right before you delete, not at the start of the session.** Two files showed as
untracked (`??`) when a session began, so they looked like stray copies. Two hours and several merges
later they had been committed on purpose. Deleting them then showed as `D` (a tracked file deleted),
which is how it was caught, before anything was committed. Lesson: what git said earlier is a
snapshot, like a screenshot of a shared file. Look again immediately before deleting, and treat a
committed file as someone's decision, removed only by a pull request they asked for.

**When a diagram and a table describe the same thing, name which one is in charge.** The
architecture document listed its database tables in a table, and we added an entity-relationship
diagram (ERD) of the same tables. Two descriptions of one thing drift apart over time, like a design
file and the shipped screen. So the document now says: "The table list is the source for write rules.
If the two differ, stop and ask the architect." That turns drift into a question someone asks, not a
silent bug. Drawing the diagram also paid for itself: turning words into boxes and lines showed three
links the text never stated (for example, which rule a calendar entry came from), found before any
database existed rather than mid-build. How to read the lines: `||--o{` means "one to zero-or-many"
(one review drafts many rules); a foreign key (FK) is a column that points at another table's ID, and
each line in the diagram stands for one.

**A shortcut to a private folder is not covered by that folder's ignore rule.** To let the git hooks
run in a second checkout (a "worktree"), an agent made shortcuts (symlinks) to the private
`reference/` folder. The ignore line `reference/` ends in a slash, which means "only real folders",
and git sees a shortcut as a file, not a folder. A quick test showed the shortcut listed as a new file
ready to commit. Nothing leaked: the agent removed the shortcuts and the commit held only the three
intended files. Lesson: a protection is defined by its exact pattern, not by what it is meant to
protect. It's like a Figma share setting on a page: a link to that page from another file is a
separate thing with its own settings. Before relying on a rule, test the edge case.

**A check you run by hand is only as good as the tool it runs on.** All through the stubbed-UI
build, the agent ran the real-name scan by hand before each commit and it came back clean. Then the
commit hook blocked a commit: two lines in downloaded test-tool code (Playwright, git-ignored) matched
a word on the identifier list. The agent's scans had missed them because, in its environment, `grep`
was quietly swapped for a look-alike tool that decides where a "word" starts and ends differently.
The hook calls the system's own `grep`, so it was right, and every earlier commit had passed it.
Lesson: two copies of "the same" check can disagree; trust the one that guards the door (the hook),
and when a hand check matters, call the exact tool by its full path (`/usr/bin/grep`). It's like
checking colour contrast with a different plug-in from the one the design review uses: same
question, different answer.

**A new working copy of the project does not bring the git-ignored folders with it.** Git only copies
tracked files into a new worktree, so the folder of real source material and the Python environment
were missing. The commit hook is built to stop when it cannot run its checks (here the real-name scan),
so it refused. The right move was not to skip the hook but to link the two folders in, add files by
name so the links could never be committed, and remove the links afterwards. The hook even had a line
for this case, because a link to an ignored folder looks like an ordinary new file to git. Check
that a new working copy has what the guards need before the first commit, not at the first
refusal (H-087).

**When you catch every error, record the kind and never the contents.** The new catch-all for errors
nobody planned for writes only the error's type (its class name) to the record and shows the user a
fixed sentence. An error's own message can hold anything, including a secret key that was being used
when it happened, and the record is kept for good. The price is that debugging needs a test that
reproduces the error. It's like a "something went wrong" ticket that says which counter it came from
but never copies the customer's card number onto it (H-091).

**A public status line goes out of date quietly, and it is repeated in more places than you think.**
The README still said "No AI model has been called yet" a week after three real reviews. Fixing that
one box was not enough: the progress table, the setup intro, the next-steps list and a settings row all
repeated the old story in their own words. Two habits helped. First, check the code before rewording
the docs: the code showed the evaluation runner was already built, and that real mode refuses to start
without a spending label, neither of which the docs said. Second, search for every copy of the old
claim, not just the line someone pointed at. And wait for the checks to finish before merging, even
for a text-only change: I merged one PR while CI was still running, and it passed, but only by luck.
It's like updating a product's name on the homepage and forgetting the footer, the emails and the help
pages.

**A new working copy only has what git tracks.** I made a separate worktree (a second folder on its own
branch) so docs work would not touch the main folder. The commit was then blocked: the checks read
files that git deliberately ignores (the private list of real names, the Python tools), and a new
worktree does not get them. The wrong fix is to skip the hook. The right one is to link the ignored
files in, so the real checks run, then add files by explicit path and look at `git status` before
committing. Remove the links before deleting the worktree, so nothing in the real folders is touched.
It's like moving a desk to a new room and finding the key to the supplies cupboard stayed behind: you
fetch the key, you don't leave the cupboard open.

**A branch can be open in only one working copy at a time, so "work on their branch" has a limit.** I
was asked to put my change on the same branch as another person's fix. That branch was already open in
their worktree, with edits not yet saved, so git would not open it a second time, and I was not going
to write into their folder. There are two safe ways out: wait until their fix is merged and start from
the new main, or commit on a branch of my own and let the merge combine the two. Here their pull
request merged first, so I moved my unsaved edits onto the new main (set them aside, update the branch,
put them back). Nothing clashed because we had changed different files. Before agreeing to share a
branch, check which worktree holds it (`git worktree list`) and whether it has unsaved work. It's like
two people asked to edit the same paper page: one waits for the page to come back, or each works on a
photocopy and the changes are combined afterwards.

**A lesson in a notes file is not the same as a habit.** The note above about new worktrees was
written on 6 December. On 11 December I made a worktree by hand again, forgot the same two links, and
the commit was blocked the same way. The project already had a script that sets a worktree up
correctly, so the lasting fix was to use the script, not to try harder to remember. Lesson: when the
same slip happens twice, move the step into a tool or a checklist that runs it for you. It's like a
design system: you don't ask people to remember the brand blue, you give them the colour token.

*Later the same day, a third time.* A one-file docs fix felt too small for the script, so I made the
worktree by hand and the hook blocked the commit again. A script only helps if it is the door people
actually walk through, and the shortcut is most tempting when the job feels small. The next step is
to make the hook's "BLOCKED" message name the script, so the one moment someone is stuck is also the
moment they are told the right way. It's like a token that exists but isn't in the component library's
picker: people grab the hex code anyway.

**A note to another owner in your own log is not a handoff.** This adds to the theme 1 note on closing
an item in its home file. The security owner did tell the deploy owner, but only in security.md's own
log, which the deploy owner never reads. Put the message where its reader looks (here, the handoffs
file). It's like leaving a design change in your own Figma comments and expecting the engineer to
find it.

**Name outside tools by a fixed fingerprint, not a movable label.** The automatic checks borrow two
ready-made tools from GitHub, named by a tag like `v4`. A tag is a label the tool's authors can move to
new code at any time, so the checks could change without anyone here changing anything. A commit hash
is a fingerprint of one exact version and can never move. I pinned both tools to the hash the tag
pointed to that day, so nothing changed in behaviour, only in what can change later. Keep the version
as a comment next to the hash, so people can still read it. It's like specifying a paint by its exact
colour code rather than "the brand's current blue".

**Some errors only mean "already done": check before you worry.** After merging #340, deleting the
branch on GitHub printed "failed to push some refs". It looked like a failure, but GitHub had already
deleted the branch itself when the pull request merged, so there was nothing left to delete. One check
settled it: `git ls-remote --heads origin <branch>` printed nothing, which means the branch is gone.
Lesson: when a clean-up step errors, check the end state you wanted before trying again or forcing it.
It's like a "file not found" when you go to delete a file a colleague already deleted: the folder is
already how you wanted it.

## 5. Domain: fund compliance calendars

**Anchor + offset.** A deadline is stored as a rule ("year-end + 6 months"), not a date, so the same
rule works for funds with different year-ends.

**Business-day rolls depend on the authority.** CSSF and BCL deadlines that fall on a weekend roll to the
next business day; tax deadlines do not. Never apply one global rule.

**End-of-month convention.** For deadlines in months from a month end, the due date is the last day of
the target month (30 June + 2 months = 31 August).

## 6. Front-end and design in code

**In CSS, the later rule wins a tie.** When two rules are equally specific, the one further down the
file wins. A sticky contents menu stopped sticking because a later rule (added for an unrelated
annotation feature) reset its `position`. A panel stopped breaking out of the column because a later
`margin` shorthand reset its side margins. The fix both times: keep each property in one place, and
let add-on features (like annotations) live in their own layer instead of restyling the page.

**…but a more specific rule beats a later one.** Order only decides a tie. In the G1 mock-ups,
`.app p { margin: 0 }` (a class plus a tag) beat a later `.progress { margin-top: 24px }` (one class),
so the progress line was jammed under the summary cards. The fix is to match the specificity
(`.app .progress`), not to add `!important`.

**Check a design in the browser, not just in the code.** Screenshots at desktop and phone widths
caught colliding cards, clipped tables and wrong text sizes that looked fine when reading the code.
One catch: a headless browser's *window* cannot be made narrower than about 500px, so a "375px"
screenshot can quietly skip the phone rules. Set the *viewport* to 375px instead, and check that the
page is no wider than the screen (`scrollWidth` equals `innerWidth`).

**Design tokens: one source of truth.** Colours, type sizes, spacing and corners live in one file
(`@theme` in Tailwind v4). Each value becomes both a CSS variable and a class name, such as `text-brass`
or `bg-ivory`, so changing it once changes it everywhere. That is how a design system "lives in code"
instead of drifting away from a Figma library. A bonus: the spacing scale (8, 12, 16, 20, 36, 40, 60,
140px) is all multiples of 4px, which Tailwind already uses, so no custom spacing was needed.

**Self-host fonts.** Installing the fonts as packages (Fontsource) instead of loading them from Google
means visitors' browsers never contact a font service. Pages load faster and there is one less privacy
question to answer.

**Revealing is not blocking.** The spec says "no button is hidden to enforce a rule", yet the
answer-first form hides the Approve button until "Approve" is chosen. These don't clash: the form
hides a button only until you pick its answer, and every answer can always be picked, so nothing
is kept out of reach. Hiding *to stop someone* (for example, no Approve on the demo row) is what the
rule forbids; that case keeps the button and lets the server refuse with a reason. When a new
pattern seems to break a written rule, add one sentence saying why it doesn't, before a builder
reads the two as a contradiction (ux.md §1.2, H-028).

**Hidden is not absent.** An "answer first, then show its fields" form (CSS `:has()`) only *hides*
the other answer's fields; the browser still sends them when the form is submitted. So the server
must read the chosen answer and ignore everything that belongs to the other one, and two fields that
mean different things (an approve reason and a reject reason) need different names, or one quietly
overwrites the other. The rule for the app lives on the server, never in what the page shows (SAD
DL-48).

**A fix in one place can break another; check every page.** Real data made an ID break at its hyphen
("FACT-" / "STUB-1") on step 3. The first fix, "an ID never wraps" for every ID, fixed step 3 and
passed every test, but the visual check showed step 4 at 1024px had become 12px wider than the
screen: an ID in a narrow "Why" column could no longer wrap, so it pushed the table out. One style
rule reaches every page that uses the class, not only the one you were looking at. The fix was a
narrower rule (only IDs that head a table row), and the check that caught it was comparing every
page's width with the screen's, which a look at the fixed page alone would have missed
(ux-review H-015, `c84d181`).

**Two pictures side by side never make one page.** The launch film was built from photographs of the
real pages. To move from the top of a page to a rule lower down, the first version slid one
photograph up and the next one in. It looked stitched, because two separate pictures never line up
the way one page does. The fix was to photograph the page once, as a single tall picture, and move
the camera down it; a soft dissolve is kept for the moments when the story really does change page.
Lesson: match the transition to what is true. If the viewer is still on the same page, scroll it;
if they have moved somewhere new, dissolve. It's like prototyping: a smart-animate between two
frames only looks real when both frames share the same layers.

**A builder's word is not a user's word.** The review status page had a section headed "Units". "Unit"
is what the code calls one piece of work the AI does (a database table, a setting, a test). It leaked
onto the screen because it was the name already in the data. But a user reads it as something else
(in a fund product, a "unit" is a share in the fund), and it hid what each row really was: a source
document, a rule, the calendar. The fix was to drop the noun and use plain wording ("What the AI is
working on", "while working on {document}"). To catch this kind of leak, list every word on a screen
that came from the code and ask three questions. Would a user say it? Does it mean something else in
this domain? Is the row already named for what it is? Change only what the user sees: the code keeps
its own name, and the spec records that the code's word is never shown, so the next builder does not
bring it back. Changing visible text also touches the tests that check it and the visual snapshots.

---

## Audit

- 2026-11-06 · started during the Define phase; collects all learning notes from the session so far
- 2026-11-07 · added two notes from the approval-map session (skill discovery; Never vs Ask)
- 2026-11-07 · added two notes from the approval-decisions session (recovery paths need guards; new
  features can break old absolutes)
- 2026-11-07 · added one note from the consistency sweep (a new action belongs in every list of actions)
- 2026-11-08 · added theme 6 from the case-study microsite mockup session (CSS cascade; check in the
  browser)
- 2026-11-08 · added four notes from setting up the case-study site (recorded exceptions to safety
  checks; reference files can leak; design tokens; self-hosted fonts)
- 2026-11-08 · added one note from the extensibility session (extensible needs scenarios)
- 2026-11-09 · added two notes from the project README session (moved files break relative links; a
  README links rather than copies)
- 2026-11-11 · added three notes from the architect's work-ownership, pattern and controls sessions
  (decide owners before shape; three named agents are still a workflow; retry needs an idempotency
  key)
- 2026-11-11 · added one note from `*create-sad` pass (a) (library defaults can undo a design
  decision)
- 2026-11-11 · added the six CrewAI adapter deviations (D1–D6) with what each protects, and how
  they came to be reviewed before recording
- 2026-11-11 · added one note from the Define follow-up session (recount any number a document hands you before writing it into a test)
- 2026-11-12 · added two notes from the MVP rewrite of the architecture document (cut scope by removing text; a plan needs a capacity number)
- 2026-11-12 · added one note from the review of the MVP estimate (build last what you would cut first)
- 2026-11-12 · added one note from a branch switch during the architecture rewrite (a stash is a shelf, not a loss)
- 2026-11-12 · added one note from the model spend decision (a cap is not a budget)
- 2026-11-12 · added one note from the agent card template session (a backstory is for reasons, not a
  résumé)
- 2026-11-13 · added three notes from the documentation-sync session (three tiers of files; a message
  board between personas; decisions go in files, not chat)
- 2026-11-12 · added one note from the final SAD review (a time limit must cover its own retries)
- 2026-11-13 · added two notes from the G1 / GP mock-ups session (a more specific CSS rule beats a later one; set the viewport, not the window, for phone screenshots)
- 2026-11-14 · added one note from the design-exploration SAD update (a field hidden by CSS is still submitted)
- 2026-11-14 · added one note from the answer-key update for Q1 and Q2 (a rule change moves the wrong answers too; prove a test can fail)
- 2026-11-15 · added two notes from the case-study site sync session (a story about a project goes
  stale when the project decides; check `git status` right before deleting)
- 2026-11-16 · added why the project is built by directing a team of agents (operator's reasons:
  first-hand AI-native experience; control and checkable decisions)
- 2026-11-16 · added one note from the data model session (when a diagram and a table describe the
  same thing, name which one is in charge)
- 2026-11-16 · added one note from the B13 split session (a shortcut to a private folder is not
  covered by that folder's ignore rule)
- 2026-11-16 · added one note from the app-shell build (a default value is a snapshot; a test that
  fails first can catch the code)
- 2026-11-17 · added one note from the visual-regression setup (a hand-run check is only as good as
  the tool it runs on; the hook used the system grep and caught what the hand scan missed)
- 2026-11-17 · added one note from the visual-check flake (a flaky test can be a flaky outside service;
  pin it in the test)
- 2026-11-17 · added one note from the H-036 snapshot refresh (a fix in one place can break another;
  check every page's width, not only the page you fixed)
- 2026-11-17 · added one note from H-051 (run a failing visual test on the untouched code too, to know
  which failures are yours)
- 2026-11-18 · added one note from H-052 (a guardrail should block the mistake, not the topic; refuse
  a date the agent wrote, allow one it copied)
- 2026-11-19 · added one note from H-064 (two personas took the same handoff number; check every open
  branch right before committing)
- 2026-11-20 · added two notes from the launch film (check the player before the work; two pictures
  side by side never make one page, so scroll one tall picture and dissolve between pages)
- 2026-11-20 · added one note from the review status wording fix (a builder's word is not a user's
  word; change only what the user sees, and record that the code's word is never shown)
- 2026-11-21 · added two notes from the B8 Stage A grader slice (break the code on purpose to see whether a test can fail; try the grader on pretend answers before paying for real ones)
- 2026-11-23 · added one note from H-076 (the first real call sent a request the pretend server could never show; treat the first real run as a test of what the fake cannot see, and add a guard)
- 2026-11-24 · added three notes from H-087 (a model splitting one rule: decide what "one" means first; a spec edit does not change the model's text if it is a copy in code; write a clean-up rule from what you see, not what you expect) and one from the new-worktree hook refusal (a new working copy lacks the git-ignored folders the guards need)
- 2026-11-24 · added three notes from H-091 in theme 3 (a fallback hides a bug unless the test checks which route ran; keep tests off the real data a rule reads; a limit checked before each step can be passed by the step already running) and one in theme 4 (a catch-all records the kind of error, never its contents)
- 2026-11-24 · added one note from the trace export tests (copied numbers carry their conditions)
- 2026-11-24 · added one note on overlapping safety nets (testing the script's stop check, B8 PR 4b)
- 2026-12-02 · added one note in theme 3 (an "unsure" rule has two confident mistakes; name both) and one in theme 4 (a public status line goes stale in several places; check the code, find every copy, wait for CI before merging), from the README summary and status updates (#261 to #264)
- 2026-12-06 · added one note in theme 2 (a safe default has a cost someone else pays; a demo can hide how often a precaution fires; DL-63) and one in theme 4 (a new worktree lacks the ignored files the checks read; link them in, never skip the hook)
- 2026-12-06 · added one note in theme 4 (a branch can be open in only one worktree; check `git worktree list` before agreeing to share one; wait for the merge or use your own branch), from recording DL-64
- 2026-12-06 · added one note in theme 2 (a "is it in the source" test is weaker than "is it the right thing"; flag versus block), from H-115
- 2026-12-11 · added one note in theme 1 (a "never" needs its exception beside it and a list, not a loose label), from H-122, and one in theme 4 (a slip that happens twice belongs in a script, not a reminder), from PR #322
- 2026-12-11 · added one note in theme 4 (pin outside tools by commit hash, not by tag; keep the version as a comment), from H-120
- 2026-12-11 · added one note in theme 3 (a test that fails only in the full run points to build-up across tests; count what is left over), from H-126 and H-128
- 2026-12-11 · added one note in theme 3 (once a check blocks merges, a flaky test becomes a locked door; check `main` and a local run before re-running; a spy should watch one door), from turning on branch protection and H-130
- 2026-12-11 · added one note in theme 1 (closing an item in its home file leaves every copy open; check whether the owner is already on it before a handoff) and one in theme 4 (a clean-up error can mean "already done"; check the end state), from #340
- 2026-12-11 · added a follow-up to the "lesson is not a habit" note in theme 4 (third hand-made worktree; the hook's BLOCKED message should name the script) and a short note in theme 4 (a note to another owner in your own log is not a handoff; adds to the theme 1 note from #340), from PR #339
- 2026-12-11 · added one note in theme 3 (when a fix only halves a leak, divide the numbers; three timers per run, one out of reach) and one in theme 2 (a safety setting that can never trigger still has a cost; check what it counts across), from H-128 and H-131
- 2026-12-11 · added a follow-up to the theme 2 "safety setting that can never trigger" note (find where a setting came from before removing it; this one was a framework rule, so it needed a named exception), from recording DL-68
