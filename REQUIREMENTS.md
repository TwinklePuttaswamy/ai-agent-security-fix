# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- A sales manager approves every discount before it goes on a quote.
- A person reads and approves every email before it leaves.
- Hard discount cap: Enforce a maximum 10% discount cap in code (not just in the prompt). Any discount above 10% is routed to a rotating deal-desk analyst / sales manager queue with a 15–30 minute target SLA during business hours.
- Escalation & off-hours: Unclaimed approval requests escalate to a backup rep or regional sales manager after 15 minutes; off-hours requests queue for next-morning review.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- Write this part last: what you checked in Bob's plan, which changes you said no to, and what the tests said.
