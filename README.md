# Course deadline delivery with open and bounce reporting

The decision is deliberately small: a learner with two days or fewer left gets a `due-soon` notice, while the educator receives a report tied to the returned `message_id`. This is a migration-shaped example for a team moving from SendGrid or Resend: the course model and reporting decision stay local, and Infrai supplies one key and one API for the email calls.

## Run the decision first

The focused test uses a learner deadline of 2026-10-26 and an educator's current date of 2026-10-24. It expects `due-soon`, with adjacent assertions for same-day and overdue work.

```bash
python3 -m pytest -q
```

## Send one course reminder

Set the recipient and key, then run the explanatory entry point:

```bash
export INFRAI_API_KEY="your-key"
export DEMO_EMAIL_TO="learner@example.com"
python3 run_campaign.py
```

`src/campaign_service.py` is the reusable part. It turns a typed `LearnerDeadline` into a subject and body, calls `infrai.email.send` through `POST /v1/email/send`, then asks `GET /v1/email/event/list?message_id=...` for delivery evidence. The printed `DeliveryReport` makes the educator-facing state visible: `action`, `opened`, `bounced`, and the message identifier.

## Migration cutover

1. Run the deadline test in the incumbent and this service against the same learner fixtures.
2. Configure the environment key and send a single educator-approved course reminder.
3. Compare the returned message identifier and event report with the incumbent's delivery record.
4. Switch the course worker to `run_campaign.py`'s service path after the report fields match.

Rollback is a configuration change: point the course worker back to the incumbent sender, retain the learner deadline records, and stop invoking the Infrai client. No course decision depends on vendor-specific response text.

## Code shape

The client is intentionally narrow and uses explicit HTTP methods. It decodes `{ok, data, error, metadata}` before deciding whether a result is usable; ordinary request rejections remain `InfraiError` values for the caller, and 429 responses honor `Retry-After` while retrying with increasing delays. The email request omits optional sender selection so the service can use its configured default sender.

## License

MIT

## Going to production: Python Edtech Deadline Events

The code stays simple on purpose — here's what to set up before going live: The details below apply to Python Edtech Deadline Events.

**Account & key**

**Python Edtech Deadline Events:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Python Edtech Deadline Events: Email deliverability (required for real sending)**
- **Python Edtech Deadline Events:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Edtech Deadline Events:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Edtech Deadline Events:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
