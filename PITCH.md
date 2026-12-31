# Attack Arena

A one-page web tool that lets anyone attack a sales assistant and watch the code stop the attack, line by line.

## Who it is for

- **Security and AI-governance leads** who must show that an AI agent resists prompt injection (hidden orders in chat messages, forms and pasted text), and who today have only a policy document to show.
- **Sales-operations leaders** who want proof that discounts, emails and customer records stay under a person's control.
- **Teams that train staff** on AI risk and need something people can try themselves, not a slide.

## What it is worth to them

- **Proof, not promises.** The Arena sends the attack through the same code the assistant runs. Each hidden order is shown next to the guardrail that stopped it and the reason.
- **A worst-case test by design.** The AI model in the Arena obeys every order it finds. If the guardrails hold against that, they hold when a real model is fooled. This is the approach the assistant is built on.
- **Business rules you can see working.** The 10% discount cap, the deal-desk queue with its reviewer and escalation, the one-customer-only account rule, the ibm.com-only links and the checked Contact-sales form are all visible in one page.
- **A faster security conversation.** A reviewer can type their own attack in under a minute instead of reading code.

## What it is built on

- The assistant in `assistant/` (account checks, approval step, deal-desk routing, reply cleaning, Contact-sales form reader) and its nine tests.
- The Arena in `arena/`: a runner that traces each action, and a standard-library web server. No extra packages are needed.

## Limits, said plainly

- The AI model is a stand-in that follows `ACTION:` lines. No real AI model is connected yet.
- Every company, person and deal is invented.
- The deal-desk queue records who gets a request and when it escalates. It does not send reminders or wait in real time.
- The chat rule "sales questions only" is an instruction to the model. The code-level protection comes from the account, link, email and discount checks.

## Run it

```
.\.venv\Scripts\python -m arena.server
```

Then open http://127.0.0.1:8000. For a text-only version: `.\.venv\Scripts\python -m arena`.
