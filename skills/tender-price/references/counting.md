# Counting rules and file format

## Five types
| Code | What it is | Example |
|---|---|---|
| EI | A person or system puts in or changes data | Submit booking, approve, delete |
| EO | Output with calculation, totals, or a made document | Report, dashboard, receipt |
| EQ | Shows stored data without calculation | List, search, details page |
| ILF | A group of data this system keeps | Booking records |
| EIF | A group of data kept by another system | Sign-on service, payment gateway |

## Rules
Apply these the same way every time.
1. Count what the user can do, not screens or technical parts. Skip menus, buttons, databases and servers.
2. Add, change and delete are separate EI only when they have their own line or number in the tender. "Change or cancel a booking" in one sentence is one EI. "Manage X" or "maintain X" is one EI plus one EQ for the list, plus one ILF for X.
3. Approve and reject together are one EI.
4. Each named report is one EO. "Reports" with no names is one EO and an unclear point.
5. Export of an existing list or report is one EO for the whole system, not one for each list.
6. Each kind of record the system keeps is one ILF, counted once however many functions use it. Users and roles together are one ILF. Payments, refunds and receipts together are one ILF. An audit log is one ILF when the tender asks for it.
7. Each outside system is one EIF.
8. Sign-in is one EI, even with different kinds of users. A shared sign-on service adds one EIF. Password reset is one EI only if the tender names it.
9. Automatic emails or SMS belong to the function that sends them. Count a function only for setting up templates or viewing history, if named. A reminder sent on a date, with nobody pressing anything, belongs to the function that created the record. The email or SMS provider is not an EIF; its fee is a cost.
10. Data used only by optional functions is optional too.
11. In a tender to change an existing system, count only what is new, changed or removed. Give each one `"work"`: `new`, `change_own` (we built it), `change_other` (someone else built it) or `remove`. Use `change_own` also for a function we take from our own ready product and change for this client.
12. Do not add functions the tender does not ask for. If something is clearly needed but not mentioned, raise it as an unclear point on the closest function, with the price rise if it is wanted. Sign-in and staff accounts are the usual ones: write the answer as "Sign-in is not included, because the tender does not mention it". When the tender does ask for sign-in but not for screens to manage staff accounts, write "We set up the staff accounts at go-live. Screens to manage them are not included". Add up the standard points for what is not counted yet: sign-in 4, staff accounts form 4, its list 4, user records 7.
13. Required is "must", "shall", "hendaklah", "wajib", or no marking. Optional is "may", "optional", "nice to have", "jika perlu". "Users may reset their password" is a permission, not an option, so it is required.
14. A numbered list under one module often mixes data with work. Dates, names, reference numbers, sections of a law, status and remarks are data inside a function, so do not count them. Count a line only when someone does it as a separate step, or it produces its own document or report. If you cannot tell, treat it as data, and raise one unclear point for the whole list with the points it would add. Counting every line is the most common way to get a price far above the agency's estimate.
15. The same step repeated in several modules, such as "close the case" or "manage evidence", is one function when it works the same way on the same records.
16. Big words with no detail, such as AI, big data, data warehouse, high availability or thousands of users at once: count only what a user would see, once, and ask what the agency expects. Setting up servers is a cost in days of a `role`, not a function.

## Size of each function
Give `files` (record groups touched) and `fields` (data items in or out) only when the tender lists both. Otherwise leave both out. The script then uses the standard early estimate: Medium for EI, EO and EQ, Low for ILF and EIF. Do not invent counts, because invented counts change from one reading to the next.

## Complexity factors
Leave `factors` out unless the tender clearly describes special demands. The adjustment is then 1.00. If used, give all 14, each 0 to 5: data communication, distributed processing, performance, heavily used hardware, transaction rate, online data entry, user efficiency, online update, complex processing, reusability, ease of installation, ease of operation, multiple sites, ease of change.

## Costs to look for
Hosting and its length, backup, support and warranty, security test, training, data migration, manuals and source code, site visits, bond, insurance, stamp duty, licences, SMS or email credits, equipment, on-site staff, certification.

- Training includes travel. Add site visits only when the tender asks for other visits.
- The calculator already adds the cost of fixing faults during the free warranty (warranty fixes, 5% of the build). Do not add `support` for those months as well, unless the tender asks for more than fixing faults, such as a help desk with set hours or regular visits. Promised repair times alone are still fixing faults, but tell the person how much the 5% comes to and ask if it is enough.
- Support that starts after a 12-month warranty has `"start_month": 13`. Hosting starts at 1, counted from go-live. If the tender does not say when hosting begins, ask, and use the build period added on as the bigger case.
- SMS or email credits run for the same months as hosting. If the volume is not stated, ask, and use double the standard rate as the bigger case.
- A bond is a guarantee, so the cost is the bank's fee, not the bond amount.
- The ePerolehan fee and the bond fee depend on the price, so the calculator works them out from `contract`. See `rules.md`. If the tender states its own bond percentage, add `"bond_percent": 5` there, and the calculator takes it on the whole contract value.
- The standard item `bond` is one flat amount for bond and insurance together. Use it only when the tender asks for them without details. With `bond_months` in `contract`, leave that item out and list insurance as its own cost, with `"rate": null` until an insurer gives a price.
- Stamp duty is often not mentioned. Remind the person to check it.
- Late penalties are a risk, not a cost.
- Use `"rate": null` only for something the tender clearly needs, because it holds back the quotation. For a fee that may not exist, such as a charge by the maker of the old system, ask it as an unclear point and add a term that says it is not included.
- A help desk "24 hours a day" can mean a ticket page with someone on call, or staff awake all night. The difference can be larger than the whole build, so always ask. Price it as on call with the standard `support` item, which pays for about 4 to 5 days of a Developer a month, and do not add a second line for the help desk. Put staff awake all night in `bigger`, with `rate` as 105 days of a Developer a month (about 5 people, our own estimate).

## Risks
Use every item printed under Risks by `rates.py show` whose "Use when" is true for this tender: `{"item": "old_data"}`. The chance and amount come from the rates, so do not set your own. `late_delivery` also needs `"penalty_per_day"` from the tender, or `"penalty_percent_a_year"` when the tender gives a yearly rate of the contract value. If the penalty is one flat share of the contract value, use a risk of your own instead, with `cost` as that share of the client budget and `chance` `low`. Add a risk of your own only for something unusual that no item covers, with `name`, `chance` (`low` 10%, `medium` 30%, `high` 50%) and `cost`, and point it out to the person as your judgement.

## tender.json
```json
{
  "name": "Facility booking system",
  "client": "Agency name",
  "budget": 560000,
  "budget_before_sst": true,
  "build_months": 8,
  "duration_months": 44,
  "contract": {"eperolehan": "payments", "payments": 6, "bond_months": 56},
  "closing": "2027-01-15",
  "valid_days": 90,
  "scope": "full",
  "confirmed": false,
  "functions": [
    {"module": "Booking", "name": "Submit booking", "type": "EI", "required": true, "page": "36"},
    {"module": "Payment", "name": "Refund", "type": "EI", "required": true, "page": "47",
     "question": "What are the refund rules?",
     "answer": "Full refund only, with one approval",
     "bigger": {"answer": "Part refunds and several approvals", "points": 2}}
  ],
  "costs": [
    {"item": "hosting", "qty": 36, "page": "18"},
    {"name": "Fingerprint reader", "qty": 4, "unit": "units", "rate": null, "sst": false, "page": "22"},
    {"name": "Fit the readers", "role": "Design and DevOps", "qty": 2, "page": "22"}
  ],
  "risks": [{"item": "old_data"}, {"item": "late_delivery", "penalty_per_day": 300}],
  "terms": ["Warranty: 12 months from go-live", "Payment: in stages, as in the tender", "Stamp duty is not included"]
}
```
- `item` is a code printed by `rates.py show`. Otherwise give `name`, `unit`, `rate`, and `"monthly": true` when `qty` is months.
- `bigger` on a cost can use `qty`, `points`, and `rate`, or `days_each` when the cost has a `role`.
- `bigger.points` is the extra points if the real answer is bigger. If the same function gets harder, add 2 (3 for ILF). For each extra function, add EI 4, EO 5, EQ 4, ILF 7, EIF 5.
- `page` is the tender page. Leave it out when there is no document.
- A question that belongs to no single function or cost goes on the closest function. Do not add an empty cost line for it.
- `question_page` is the page the question comes from, if it is not the function's own page.
- `terms` are short lines from the tender that the client will read in the quotation: warranty, support, payment, and anything not included.
- `answer` is printed in the quotation. Write a full statement that makes sense alone, not "Yes" or "No".
- A cost can also have `question`, `answer` and `bigger`: `"bigger": {"answer": "Two sets, one for each language", "qty": 2}`.
- `functions` may be left out when nothing is being built. See `other-work.md` for people, equipment, `profit_percent` and `sst`.
- `budget_before_sst` is true when the budget excludes SST. The agency's own estimate (Harga Indikatif Jabatan) normally does, because agencies compare prices without it (PK 1.13), even when the tender says offers must include tax. Use false when the tender says the budget itself includes SST. For a private client who does not say, leave it out and ask.
- The script writes the timeline in the quotation, so leave delivery time out of `terms`. When the client fixes the delivery time and wants no plan, set `"show_timeline": false` and put their time in `terms`.
- `pace`, `pricing`, `price_pace`, `agency_weeks` and `accept_low_price` are in `pace-and-pricing.md`. Leave them out to use our usual ones.
- `build_months` is the time the client gives from start to go-live, to check that our pace fits. `duration_months` is the whole contract, used for the bond. Leave out what the tender does not say. Without `duration_months` the bond is worked out on the whole price.
- `similar` holds past awards. See `market.md`.
- `closing` is the closing date. With `quote_until` on a bought item, the calculator warns when a supplier's price ends before our quotation does.
- `language` is `en` or `ms`, for the fixed words in the quotation. Use the language of the tender unless the person asks for the other, and tell them which one it will be.
- `build_name` changes the first line of the quotation, for example "Upgrade of the booking system".
- `budget` may be null. Optional: `margin` (percent), `price` (a chosen price with SST).
