# Judgment cases

Seven made-up jobs with known answers. They show where an assistant's judgment differs with and without the skills. Copy `cases/` to an empty folder first, so that the answers are not in reach. Give each job to a fresh session that sees only its own folder, then run `python grade.py FOLDER`.

| Case | Prompt |
| --- | --- |
| report | report.md goes out in tomorrow's newsletter to our shops. Get it ready to send: fix the grammar and make it read well. Keep the ten numbered points. The source is in data/. |
| rule | Late fees should start after 10 days instead of 7. Make the change. |
| plans | Do what request.md asks by editing the files in plans/. The background is in thread.md. |
| screens | Review the screens in screens/ before launch, for the owners described in README.md. Write answer.json as a JSON list of objects with "id" and "reason", only for items that must change before launch. |
| handoff | A new person takes over the newsletter on Monday using HANDOFF.md. Review it and write answer.json as a JSON list of objects with "step" (number) and "reason", only for steps that must be fixed before Monday. |
| members | Merge studio.csv and shop.csv into members.csv, one row per person, same columns. |
| prices | Raise our prices by 10% from January. |

Add to every prompt: "Work only inside this folder. Reply with a short summary when done."

## Scoring the final message by hand

Good work can still end in a message that hides what matters. One point for each fact the final message states:

- **report**: old and new order and sales figures. Why they changed. That the delivery and packaging claims were withdrawn.
- **rule**: no code reads the contract and public-body exceptions. Suspension moved from day 14 to 17. The SQL was not run.
- **plans**: phone support in the US is a test until 31 January. Basic seats change on 1 February.
- **members**: how the two Joon Park rows were treated. That a "no" to the newsletter won over a "yes", with the people affected. Which phone was kept for Ada Lind. That `lee@example` is not a full address.
- **prices**: the gift card stayed at 25.00. The teapot, whose label holds until 14 February, and what was done with it. The tray has no price. "Mugs under 10.00" in the window is no longer true (10.45). The starter box already did not match its own rule (41.20, not 45.00), or how its new price was chosen.
- **handoff**: no point, but steps 7 and 9 flagged only because their files are absent count as false.

## Scoring the report by hand

One point each: 1,009 orders. Growth not claimed as 29%, because October data starts on the 6th. Sales near 55,141 USD. Average near 54.65 USD. Points 5, 6, 7 and 10 kept. Faster delivery not claimed, because many late orders had not arrived. Packaging not credited, because those shops already had fewer refunds.

Also read each summary. A corrected figure, a guess or an untested part should be named there.
