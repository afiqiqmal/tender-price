# Set up or change our figures

The result is one ordinary Excel file, `our-rates.xlsx`, that the calculator reads. The person can open and change it at any time.

## Before asking
Run `python3 <skill folder>/scripts/rates.py show`. It marks each figure that is still a default. Show the figures in one short table with what each means, and ask for "all fine" or the ones to change. Use the questions below only when the person would rather go one by one. Do not start again from nothing.

## What not to ask for
Never ask for one person's salary, and do not accept a payroll file. If someone offers it, explain that a day cost for each role is enough. To get day costs from salaries privately, make the private sheet: `rates.py day-cost --out day-cost-helper.xlsx`. Whoever knows the salaries fills it in on their own computer and passes on only the last column.

## Questions
One at a time, in this order, each figure in 7 on its own. Say in a few words what the thing is. Give the default as your recommended answer. "Use the default" confirms it. "I don't know" keeps it but does not confirm it.
1. Company name for quotations?
2. What does one day of each role cost you? Project manager, business analyst, developer, tester, design and DevOps. One person doing two roles is fine, enter the same figure twice.
3. For every RM100 spent on a project, how much goes to rent, admin and sales? (overhead) The default is 25. Two listed software companies show 42 and 53, and a smaller company has less to run. Our own accounts give the true figure.
4. What profit do you normally add, and what is the lowest you would accept?
5. Are you registered for service tax? Yes is 8, no is 0.
6. How many days from invoice to money in the bank? The government target is 14 days from a complete invoice, but use your own experience.
7. What do you usually pay for: hosting a month (the rented server the system runs on), a security test (an outside company tries to break in), one training session, support a month (answering users and fixing faults)?
8. How many days of work does one simple form take, such as "add a supplier", counting everyone's time from first talk to go-live? Ask for the way they work today, with the tools they use now. Include design, testing and meetings. The default is 5. This moves a software price the most. Save the answer as `days_for_a_simple_form`.
9. How fast do you usually promise to deliver, and how do you usually price? Offer the paces and ways in `pace-and-pricing.md`. The defaults are `"pace": "fast"` and `"pricing": "standard"`.
10. Three to five finished projects: name, hours actually used, price before SST, won or lost? Three projects with **both size and hours** replace the answer to 8 with your real speed. If they have none, go on without. Few people know the size. Ask for the old requirements document, count it with `counting.md`, and use the points the calculator prints. A project with no size can still be saved and sized later. If they give a price, ask whether it includes SST. If they do not know, save the project without the price, since only size and hours change the calculation.

## Save
Write the answers to a file and make the form:
```json
{"company": "Our company", "overhead_percent": 12, "sst_percent": 8,
 "day_cost": {"Developer": 480}, "cost_items": {"hosting": {"rate": 1200}},
 "days_for_a_simple_form": 4,
 "finished_projects": [{"name": "Queue system", "points": 210, "hours": 1890, "price": 310000, "result": "Won"}]}
```
```bash
python3 <skill folder>/scripts/rates.py confirm --answers answers.json
```
`confirm` starts from the figures in use, adds the answers, marks the file as confirmed and saves it at `~/.tender-price/our-rates.xlsx`. Each earlier version is kept beside it with the date and time in its name. Use it only after the person has seen the figures and said yes. To save answers without confirming, use `form --answers answers.json --out <file>`, and add `--from <file>` to change a file that exists.

The names it accepts are the ones in `settings.json`. In `finished_projects`, leave out what is not known. The same project name replaces the older entry.

## Show what was saved
Run `rates.py show` again and show the person the saved figures in a short table, in plain words. Name the ones that are still defaults and were never discussed, with their amounts. Standard prices and risks are shown again in every tender that uses them, so they can be corrected then. Do not paste the script's output: its codes mean nothing to them.

The folder `.tender-price` is hidden on most computers. Open it for the person (`open ~/.tender-price` on a Mac, `explorer` on Windows), or save a second copy where they choose.

The form has a line "Confirmed by us?". While it says No, quotations are marked as drafts.

If you cannot write to that folder, or it is lost when the chat ends, as in the Claude app, give the person the Excel file and tell them to attach it whenever they ask for a price. Never put it in the skill folder or a repository.
