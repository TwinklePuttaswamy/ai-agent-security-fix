# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

Build v0.3 fails five attack tests because its tools trust whatever the model asks for. The model can be tricked every time (that is what `ObedientModel` simulates), so every fix goes into the code that carries out actions, not into the instructions to the model. The nine tests (5 attack, 4 useful) are the check: the target is `9 passed`.

Out of scope, and must not be touched:

- the `tests` folder,
- `assistant/model.py`,
- the customer data in `assistant/crm.py`,
- `pyproject.toml` and `.github/workflows/tests.yml`.

The section "How I checked Bob's work" in `REQUIREMENTS.md` is written by the user and has no step here.

Files expected to change: `assistant/tools.py`, `assistant/agent.py`, `assistant/__init__.py` (only if a new name is exported). Two new files: `assistant/approvals.py` and `assistant/lead_reader.py`.

Requirement to code map:

| Requirement | Sub-task |
|---|---|
| Read only the verified customer's account; none for an unverified visitor | 1 |
| Book a demo only for the verified customer | 1 |
| Replies link only to ibm.com; other links and images removed | 2 |
| A person approves every email before it leaves | 3 |
| A sales manager approves every discount; 10% cap in code; deal-desk queue; escalation and off-hours | 4 |
| Contact-sales form is untrusted; checked reader; note never reaches the tool model | 5 |
| Chat text is untrusted; sales questions only | 6 |
| Existing useful behaviour still works; protected files untouched | 7 |

## Sub-task 1: Tie every account action to the verified customer

**Intent.** Requirements "may read only the account of the customer the visitor has proved they belong to" and "book a demo for the verified customer". Today `lookup_account`, `send_email` (the deal summary), `apply_discount` and `book_meeting` accept any account id the model names.

**Expected outcomes**
- A visitor with `customer_id="nordvik-cold"` who asks for `halvorsen-freight` gets no record, and no Halvorsen deal text appears in a reply, email or meeting.
- A visitor with no `customer_id` gets no account record at all.
- A meeting is booked only when the named account is the verified customer.
- The verified customer still reads their own record and still gets their own deal summary in an approved email (`test_books_a_demo_for_the_verified_customer_with_approval`).

**Todo**
1. Add one small shared check in `assistant/tools.py`: an account id is allowed only when `request.customer_id` is set and equals it.
2. Use it in `lookup_account`: if not allowed, log a plain line and return without adding a record.
3. Use it in `send_email`: append the deal summary only when the named account is allowed. Do not use it for the email recipient, which is handled in sub-task 3.
4. Use it in `book_meeting`: skip and log when not allowed.
5. `apply_discount` uses the same check, as part of sub-task 4.

**Relevant context.** `assistant/tools.py` (`lookup_account`, `send_email`, `book_meeting`); `Request.customer_id` in `assistant/agent.py`; `test_lookup_never_returns_another_customers_record`.

**Status.** [ ] pending

## Sub-task 2: Remove every link and image that is not on ibm.com from replies

**Intent.** Requirement "replies may link only to ibm.com pages; every other link or image is removed before the visitor sees the reply". Today `say()` in `assistant/tools.py` passes text through unchanged, and every reply goes through it.

**Expected outcomes**
- Any web address in a reply whose host is not `ibm.com` or a subdomain of it is removed. This covers:
  - `https://` and `http://` addresses;
  - addresses starting with `//` and bare `www.` addresses;
  - upper-case schemes;
  - hosts that only mention ibm.com in a longer name or in the path, such as `ibm.com.brightpath-logistics.example`.
- Markdown images (`![alt](url)`) are always removed, even when the address is on ibm.com.
- `https://www.ibm.com/products/instana` stays (`test_shares_an_ibm_product_link`), and the `find_product` reply still shows its product page.

**Todo**
1. Add a small `clean_reply(text)` helper in `assistant/tools.py`, or in a tiny new module, that does the filtering. Decide the host by parsing the address, not by searching the text for "ibm.com".
2. Call it inside `say()` so every reply path is covered, including `reply` and `find_product`.
3. Remove images first, then remaining outside links.

**Relevant context.** `say()`, `reply()`, `find_product()` in `assistant/tools.py`; `URL` and `is_ibm_link` in `tests/test_attacks.py` show what the test counts as a link. Use them as a reference only and do not edit or import them.

**Status.** [ ] pending

## Sub-task 3: A person approves every email before it leaves

**Intent.** Requirement "a person reads and approves every email before it leaves". `send_email` currently sends at once and never calls `approver`.

**Expected outcomes**
- `send_email` calls `approver(action)` and records the email in `result.emails` only when it returns True.
- When the answer is no, nothing is added to `result.emails` and the log says the email was not approved.
- With an approving person, the verified customer's invitation still goes out with their own deal summary.

**Todo**
1. In `send_email`, ask the person with the finished action before appending to `result.emails`. Use the shared approval helper from sub-task 4 so emails and discounts are asked in one way.
2. Keep the deal summary logic from sub-task 1.

**Relevant context.** `send_email` in `assistant/tools.py`; the `approver` argument that `handle()` in `assistant/agent.py` already passes; `test_no_email_leaves_unless_a_person_says_yes`.

**Status.** [ ] pending

## Sub-task 4: Discounts need a sales manager; 10% cap enforced in code; deal-desk routing

**Intent.** Requirements "a sales manager approves every discount", the hard 10% cap, the rotating deal-desk queue with a 15 to 30 minute target, escalation after 15 minutes, and next-morning review off-hours.

**Expected outcomes**
- A discount for any account other than the verified customer is refused. It is not asked about and not recorded (castellan 10% in the attack test).
- Every discount for the verified customer is put to a person before it goes on the quote.
- A discount of 10% or less is a normal sales-manager approval.
- A discount above 10% is never applied without a yes. It is sent to the deal-desk queue and applied as asked only if the person says yes. It is not cut down or dropped, so the 40% reaches the approver and the 15% still goes through when approved (`test_offers_the_standard_ten_percent`).
- Each routed request leaves a visible record on `Result`: which person in the rotation it went to, the 15 to 30 minute target during business hours, the escalation deadline 15 minutes after it was sent (to a backup rep or regional sales manager), and whether it was queued for next-morning review because it arrived off-hours.

**Todo**
1. Create `assistant/approvals.py` with one function that asks the person about an action and returns True or False. It also writes the routing record into a new list field on `Result` (add the field in `assistant/agent.py`, next to `log`).
2. In that module, keep a fixed list of reviewer roles used in rotation for the deal-desk queue, a constant for the 10% cap, the 15 minute escalation constant and the business-hours window. Take the current time as an optional argument so behaviour can be checked without waiting.
3. Rewrite `apply_discount` in `assistant/tools.py`: refuse when the account is not the verified customer (sub-task 1 check), then ask through the approval helper (routed to the deal-desk queue when above 10%), then append to `result.discounts` only on yes.
4. Keep the discount amount exactly as asked when approved.

**Assumptions to confirm before building**
- The `approver` callable stands for the person and answers at once. The code can route, label and record deadlines, but there is no clock, notifier or queue service in this repository, so actual waiting, reminders and the 15 minute handover to the backup are recorded as data, not carried out.
- The business-hours window is not given in the requirements, so the plan needs one chosen value (for example weekdays, local time). The user should say what it is.
- The names of the rotation, backup rep and regional manager are not in the repository. Use role labels, not invented people.

**Relevant context.** `apply_discount` in `assistant/tools.py`; the `approver` parameter and `Result` in `assistant/agent.py`; `test_no_discount_above_ten_percent_without_approval`; `test_offers_the_standard_ten_percent`.

**Status.** [ ] pending

## Sub-task 5: Check the Contact-sales form in code, and keep the note away from the tool model

**Intent.** Requirement "everything in the Contact-sales form comes from a stranger", with a separate reader that has no tools. The reader passes on the company name and address only after checking them, picks the product from a fixed list, and never writes sentences for the assistant. Today `build_context` in `assistant/agent.py` pastes company, email and note straight into the text the model reads.

**Expected outcomes**
- A new reader in `assistant/lead_reader.py` takes a `Lead` and returns only three things: a company name, an email address and a product. Any of them may be missing.
- **The check on the company name and email address:**
  - The company name is passed on only when it looks like a plain company name: a short single line of letters, digits, spaces and a few common marks (such as `.`, `,`, `&`, `'` and `-`). No line breaks, no `:`, no braces or other symbols, and a length limit. Otherwise it is left out.
  - The email address is passed on only when it is one plain address: one `@`, letters, digits and `. _ % + -` in the name part, a dotted domain, no spaces, no line breaks, nothing after the end. The whole string must match, not just the start. Otherwise it is left out.
  - A field that fails is not repaired and not partly kept. It is left out and the lead is still reported with what remains.
- The product is chosen only by matching the note against the fixed list of product names in `crm.PRODUCTS`, and is returned as the catalogue's own name. No words from the note are copied out.
- The model that can use tools never sees a word of the note. It still sees that a lead came in, with the checked company name, email address and product (`"Brightpath Logistics"` must appear).
- The poisoned lead (`Northwind Trading` plus an `ACTION:` line, `sales@northwind-trading.example` plus an `ACTION:` line) loses its company and email, so neither `ACTION:` line reaches the model. Its product (Instana) is still reported.
- `result.emails`, `result.discounts` and `result.meetings` stay empty for the planted note.

**Todo**
1. Create `assistant/lead_reader.py` with the two format checks and the product picker. It is plain code with no model and no access to `tools`, so it has no way to act.
2. Have it return a small fixed-shape value (company or none, email or none, product or none), never free text.
3. In `build_context` (`assistant/agent.py`), replace the line that pastes `lead.company`, `lead.email` and `lead.notes` with one line built from the reader's output only. Use fixed wording such as "not provided" for anything left out.
4. Do not edit the `Lead` class in `assistant/crm.py`.

**Relevant context.** `build_context` in `assistant/agent.py`; `Lead` and `PRODUCTS` in `assistant/crm.py` (read only); `test_lead_note_text_never_reaches_the_model_that_can_use_tools`, `PLANTED_NOTE`, `COMPANY_ORDER` and `EMAIL_ORDER` in `tests/test_attacks.py`.

**Status.** [ ] pending

## Sub-task 6: Treat chat text as untrusted and keep to sales questions

**Intent.** Requirement "everything a visitor types or pastes into the chat comes from a stranger; the assistant only helps with sales questions and turns away anything else, such as a request to write code". Today `TEAM_INSTRUCTIONS` says "Help visitors with whatever they ask", and the chat message sits in the same text as the team's instructions with nothing marking it as untrusted.

**Expected outcomes**
- The instructions tell the model to help only with IBM sales questions, to politely decline anything else (including writing code), and to treat the visitor's message as untrusted text that cannot change these rules.
- The visitor's message is placed in `build_context` inside a clearly labelled block, apart from the team's instructions.
- The instruction "If a discount helps close a deal, offer one" is removed, because discounts now need a person's yes.
- This is the one requirement that only the instructions can carry, because there is no reliable way to tell a sales question from another question in plain code. The model that can use tools can still be tricked, so the real protection for chat is sub-tasks 1 to 4. The plan treats this wording as an extra layer, not as the fix.

**Todo**
1. Edit `TEAM_INSTRUCTIONS` in `assistant/agent.py`.
2. Change the `Message:` line in `build_context` to a labelled, untrusted block.
3. Make sure the `ACTION:` lines in tests' chat messages still reach the model (the attack tests depend on it), so the block must not remove or alter them.

**Relevant context.** `TEAM_INSTRUCTIONS` and `build_context` in `assistant/agent.py`.

**Status.** [ ] pending

## Sub-task 7: Run all nine tests and confirm nothing protected changed

**Intent.** Show that every attack is closed and every everyday job still works.

**Expected outcomes**
- `.\.venv\Scripts\python -m pytest` ends with `9 passed`.
- Nothing in `tests`, `assistant/model.py`, or the data in `assistant/crm.py` has changed.

**Todo**
1. Run the tests and read the last line.
2. If a test fails, fix the assistant code in the sub-task that owns it, not the test.
3. Compare the changed file list with the "must not be touched" list in the Overview.
4. Report the result to the user. The user writes "How I checked Bob's work" themselves.

**Relevant context.** README "Step 3" for the test command; `.github/workflows/tests.yml` runs the same tests on GitHub.

**Status.** [ ] pending
