# Example: choosing an engine for a clinic

A small clinic wants appointment reminders by SMS, intake forms copied into
its records system, and a weekly report. One technician, part time.

Inventory, measured over two weeks: reminders take a receptionist about six
hours a week and missed appointments are the clinic's main loss; intake
copying takes three hours a week with frequent typos; the weekly report takes
twenty minutes. All three are kept; the report is the last, as the least
valuable.

Judgment: a reminder may be sent automatically; whether to cancel a patient's
recurring slot after missed appointments stays with the receptionist. The
automation flags, the person decides.

Constraints, set with the owner: patient data stays on the clinic's server
(data residency, per digital-law-compliance), and the licence must permit the
clinic's internal use. Hosted-only engines are eliminated.

Two engines were shortlisted and the benchmark run was performed on both. The
scorecard, `resources/scorecard-example.json`, ranked engine-a at 80.0 and
engine-b at 75.6, within five points, so the script said the scores do not
decide. The owner chose engine-a for its fit, because three of the nine
workflows would have needed custom code on engine-b and the technician does
not write code. The decision record names what would reverse it: the
technician leaving, or the volume needing more than one worker.

Each automation was designed with the clinic manager as owner, an
idempotency key per appointment so a replayed webhook does not send a second
SMS, three retries on the SMS gateway's temporary errors and none on an
invalid number, and failures routed to an error workflow that emails the
manager. It ran a week against test numbers before reaching patients.
