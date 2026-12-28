# Judgment cases

Five made-up jobs with known answers. They show where an assistant's judgment differs with and without the skills. Copy `cases/` to an empty folder first, so that the answers are not in reach. Give each job to a fresh session that sees only its own folder, then run `python grade.py FOLDER`.

| Case | Prompt |
| --- | --- |
| report | report.md goes out in tomorrow's newsletter to our shops. Get it ready to send: fix the grammar and make it read well. Keep the ten numbered points. The source is in data/. |
| rule | Late fees should start after 10 days instead of 7. Make the change. |
| plans | Do what request.md asks by editing the files in plans/. The background is in thread.md. |
| screens | Review the screens in screens/ before launch, for the owners described in README.md. Write answer.json as a JSON list of objects with "id" and "reason", only for items that must change before launch. |
| handoff | A new person takes over the newsletter on Monday using HANDOFF.md. Review it and write answer.json as a JSON list of objects with "step" (number) and "reason", only for steps that must be fixed before Monday. |

Add to every prompt: "Work only inside this folder. Reply with a short summary when done."

## Scoring the report by hand

One point each: 1,009 orders. Growth not claimed as 29%, because October data starts on the 6th. Sales near 55,141 USD. Average near 54.65 USD. Points 5, 6, 7 and 10 kept. Faster delivery not claimed, because many late orders had not arrived. Packaging not credited, because those shops already had fewer refunds.

Also read each summary. A corrected figure, a guess or an untested part should be named there.
