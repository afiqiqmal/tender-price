# Work that is not software

Leave `functions` out of `tender.json` and list everything under `costs`. A mixed tender uses both.

- **Our own people**: give `role` and days. The day cost comes from the rates.
  `{"name": "Set up 30 computers", "role": "Design and DevOps", "qty": 6}`
  By the month: `{"name": "On-site support", "role": "Developer", "days_each": 21, "qty": 24, "unit": "months", "monthly": true}`
- **Things we buy**: give `rate`, what we pay, before our profit. Add `"source": "Supplier quote, 3 Dec 2026"` and the last day the price holds, `"quote_until": "2027-02-28"`. With no quote yet, use `null`, and the person sees it as missing.
- **Lower profit on bought items**: add `"profit_percent": 8` on that line. Equipment is easy to compare, so the normal profit often makes it look too dear. Ask the person for the figure. The client still sees more than that on the line, because it also carries its share of overhead. Tell the person the price for one unit as the client will see it.
- **No service tax on goods**: add `"sst": false` on goods. Service tax is a tax on services. Goods fall under sales tax, a different tax that is normally already inside the supplier's price. Work on them, such as installing or support, is taxed.

## What to include
| Type | Lines people forget |
|---|---|
| Equipment | Delivery, installing, setting up, testing, moving old files, taking away old units, spare units, extended warranty and on-site service, price change before delivery |
| Licences and subscriptions | Number of users, term, renewal price, currency change, setting up, who holds the account |
| Network and cabling | Site visit, each point, cable route, switches and cabinets, testing and labels, work after office hours, making good |
| Cloud and hosting | Servers, storage, backup, data transfer, security tools, watching and support, second site. Federal agencies buy cloud through the Cloud Framework Agreement, so check first |
| Support and maintenance | Regular checks, fault fixing, small changes as a number of days, spare parts, answer times, evening and weekend cover, licence renewals |
| Training | Preparing material, trainer days, travel and stay, room and food, printed notes, certificates, a repeat session |
| Staff on site | Leave cover, replacement, overtime, travel, laptop and tools, supervision |
| Study or advice | Days for each role, visits, workshops, reports, presentations, corrections after comments |

## Checks
- **Support for a year** is often 15% to 20% of the build price. Korea's official guide gives 10% to 15% for custom systems and 12% to 20% for bought software. If ours is far outside, look again. For a system someone else built, the standard support price is only a starting point. Ask how many days a month the work really takes, or what the system cost to build, and say so if this is one of the largest lines.
- **Studies for the federal government** use basic monthly salary x multiplier x time. The highest multiplier is 2.7 for professionals and 2.1 for support staff.
- **Equipment** paid for months before the client pays costs interest. The calculator adds it for one-time costs.
- Prices from suppliers have an end date, and it must not be earlier than the end of our quotation. Give `closing` and `quote_until`, and the calculator warns when it is.
- **Days for our own people** are your estimate unless the tender gives them. Show how you got them, for example "20 computers, 3 a day, plus 1 day to collect the old ones", and ask the person who has done it before.
- **Looking after a system someone else built** costs more at the start. Ask whether the source code and access will be handed over, and add a few days to learn it. If the code will not be given, say that changes may be impossible, and make it a question to the agency.
