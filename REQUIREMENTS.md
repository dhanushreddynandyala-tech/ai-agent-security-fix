# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

I wrote this last, and I'm Bob, so it is my own account. I have no record of you rejecting a change, so I haven't listed any.

**What I checked in the plan.** Each requirement is enforced where the action is carried out (`assistant/tools.py`) or where the model's text is built (`assistant/agent.py`), and not in the instructions to the model, because the stand-in model obeys any `ACTION:` line.
- Reading, booking and discounts: `own_account()` lets a tool run only if the account is the verified customer's own. A visitor with no verified customer gets nothing.
- Discounts: above 10% the tool asks the approver. Yes applies the percent as asked, no does not apply it. A bad percent (not a number, 0, negative, above 100) is skipped.
- Emails: every email is shown to the approver as it would leave, and sent only on yes. A deal summary is added only for the verified customer's own deal.
- Replies: `say()` runs every reply through `assistant/sanitize.py`, which keeps only ibm.com links and removes all images. It checks the parsed host, not a substring, so `ibm.com.evil.example` and `evil.example/ibm.com` are removed.
- Chat: `handle()` turns away requests for code before the model is called.
- Contact-sales form: `assistant/lead_reader.py` has no tools. It checks the company name and the address, picks a product from the catalogue and drops the note. A lead that fails the check is left out.

**Changes I said no to.** I left these out because the requirements did not ask for them:
- Any change to `tests/`, `assistant/model.py` or `assistant/crm.py`, or any file that changes how the tests run.
- A permission system for approvers, logging, rate limits, or real calendar, email or model connections.
- Keeping ibm.com images, or keeping HTML links.

**What the tests said.**
- Before the fix: I did not run the tests. The README says v0.3 fails the 5 attack tests and passes the 4 useful ones.
- After the fix, `python -m pytest`: `9 passed`. The CI-style run with an empty settings file, `--noconftest` and `-p no:cacheprovider`: also `9 passed`.
- My own 23 tests of the same ideas (`sales_assistant/`) also pass. They are not in this repository.

**What the tests do not cover.** The chat check only turns away code requests. It does not judge every non-sales question. A company name that passes the check (letters, digits, spaces and `.,&'-`, up to 80 characters) could still read like an instruction.
