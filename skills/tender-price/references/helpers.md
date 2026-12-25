# Choose who does the work

Use the cheapest model that does the job well, and a strong one where a mistake costs money. In Claude Code and Cowork this skill comes with three helpers that already have the right model. Each starts fresh, does one job and reports back to you.

| Job | Who | Model | Why |
|---|---|---|---|
| All sums | `price.py` | None | Free, and always the same answer |
| Talking, counting, ideas, advice | You | The one the person chose | It needs the whole conversation |
| Read a very long document | `tender-price:reader` | Haiku | Finds the facts as well as larger models, for much less |
| Research on the web | `tender-price:researcher` | Sonnet | Found better sources than Haiku, and an award price that Opus missed |
| Check the list against the tender | `tender-price:checker` | Opus | Found the most mistakes. One missed cost is worth far more than the check |

## When to use them
- **Short and clear job**: no helpers. Starting one takes longer than doing it.
- **More than 150 pages in total**: before you open the documents, start one reader for each 35 pages or so, at most eight, all at the same time. Give each the full path of the file and its pages. Then open only the pages with the needs, the terms and the price form yourself, because counting depends on their exact words. Up to 150 pages, or when the person is in a hurry, read it all yourself, because readers save cost but take longer.
- **More than 40 pages, a first estimate of RM500,000 or more, or the person wants a second look**: one checker, after the first run of the script and before you show the list. Give it the full paths of the tender, `tender.json` and `counting.md`. Look up each point on its page before you change the list, because the checker can be wrong too.
- **Deep research**: one researcher for each question, at most five, all at the same time. See `research.md`. Give it the question only. Never give it the client's name, our figures or text from the tender.

## When a helper is not enough
- A page the reader could not read, or two readers who disagree: open the page yourself.
- Only weak sources for a figure that matters: ask once more with a stronger model. If that fails, say it was not found.
- The person wants it cheap: skip the checker and say so. They want the best: start every helper with its model set to `opus`. Use a dearer model than Opus only when they name it.

You cannot change the model of the main chat. If it is a small one and the job is large or unclear, say once that a stronger model gives a safer list, and carry on.

## When there are no helpers
The ordinary Claude chat, ChatGPT and most other tools do not have them. Do the same jobs yourself, one after another: read in parts and note each fact with its page, then read the tender again from the start and look for each fact in the list. This is slower, and checking your own list is weaker than a fresh pair of eyes, so for a large job ask the person to have a colleague check it too.

## Where this comes from
Tested on 25 December 2026, two runs for each model and one for research, so a guide and not proof. Reading a real tender of 68 pages with 38 facts that move the price: Haiku found 37 and 38, Sonnet and Opus 38. Checking a list with 9 mistakes in it: Haiku found 6 and 7, Sonnet 8 and 8, Opus 8 and 9. Cost of one reading: about USD 0.05, 0.53 and 1.03. One research question on the price of a database licence: Haiku USD 0.06 with weak sources, Sonnet 0.51, Opus 0.47.

A whole job of 217 pages, one run each: with readers USD 1.75 and 6 minutes, without them USD 2.17 and 3 minutes. At 139 pages there was no clear saving. Deep research with four researchers: about USD 2.20 to 2.90 and 4 minutes, against USD 0.90 and 3 minutes when the main chat did it alone. The researchers found more, such as a reported usage fee and a council that already has it.
