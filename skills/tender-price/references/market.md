# Is this price reasonable?

Use two or three separate looks, because each one is weak alone. Then say in one sentence whether the price looks low, reasonable or high, and why.

1. **The agency's own method.** The calculator prints this for software. See `methods.md`.
2. **Similar work already awarded.** Search, then put what you find in `similar` in `tender.json`.
3. **The price of each part**, against the table below or a new supplier quote.

## Finding past awards
- Official list: https://myprocurement.treasury.gov.my, menu **Keputusan**, or **Arkib** for older ones. Search the title for one word at a time, such as "pembangunan sistem", "penyelenggaraan sistem", "komputer". Results can be saved as Excel.
- The list loads inside the page, so your own web tools may see it empty. Then ask the person to search, save the Excel file and attach it. Give them the exact words to type.
- https://cotender.my/awarded-tenders is a private site with rounded prices. Good for a first look, but confirm on the official list.
- Councils post results on their own websites under "Keputusan sebut harga".

Compare only when the kind of work, size and number of months are close. Say how many you found. One or two is a hint, not a market price. A very high or very low award usually means a different scope.

```json
"similar": [{"name": "Booking system, council A", "price": 288998, "year": 2023, "source": "MyProcurement, quotation number"}]
```

Examples, to show how wide it is. System development: RM140,000 to RM409,000 for small systems, RM5.0 million and RM12.6 million for national platforms. Small system support: RM74,000 to RM176,000. *CoTender and MyProcurement, 2021 to 2026, not confirmed one by one.*

## Prices of parts
Read in December 2026. These are outside prices, not our own cost. Use them to notice a strange figure, and get a real quote before the final price.
| Item | Price | From |
|---|---|---|
| Outside security test, one system | RM3,400 | JDN price catalogue 2.2, 2025 |
| Second test and report | RM5,000 to RM10,000 | same |
| Check of application settings | RM3,500 to RM4,800 | same |
| Cat 6A network point | RM700 to RM1,100 | same |
| Fibre cable, one metre | RM80 to RM100 | same |
| Independent testing of the system (IV&V) | 8% to 20% of build price | same |
| Cloud server, 2 processors and 8 GB, Malaysia | about RM324 a month | Microsoft Azure price list, 2026 |
| SMS | RM0.105 to RM0.125 each | iSMS, 2026 |
| Online bank payment (FPX) | RM0.75 to RM1.25 each | Billplz, 2026 |
| `.gov.my` name | RM80 a year | Exabytes, 2026 |
| Google Workspace, one user | RM29.20 a month | Google, 2026 |

## Pay a month, basic, RM
| Role | Job adverts, middle half | Recruiter guide |
|---|---|---|
| Project manager | 5,500 to 10,500 | 10,000 to 15,000 |
| Software engineer | 3,400 to 10,000, by experience | 7,000 to 14,000 |
| Tester | 3,800 to 6,000 | 5,000 to 7,000 |
| Network or system support | 3,500 to 6,800 | 4,500 to 8,000 |

*Seekers job adverts and Randstad guide, 2026.* The guide leans towards large companies. On top of pay an employer adds about 13% to 16%: EPF 13% (12% above RM5,000), SOCSO about 1.75% and EIS 0.2% up to a pay limit, and 1% training levy if it applies.

## Where the default figures come from
Read on 25 December 2026. A starting point until a person confirms or changes them.
| Figure | Default | Where it comes from | Trust |
|---|---|---|---|
| Project manager, one day | RM909.55 | Upper pay in adverts, RM10,500 a month | Fair |
| Business analyst, one day | RM652.00 | Middle pay in adverts, RM7,500 | Fair |
| Developer, one day | RM540.40 | Upper pay in 312 adverts, RM6,200 | Good |
| Tester, one day | RM523.23 | Upper pay in 63 adverts, RM6,000 | Fair |
| Design and DevOps, one day | RM643.42 | Average of design RM5,500 and DevOps RM9,300 | Weak, few adverts |
| Overhead | 25% | Our judgement. Agmo: administration 22% of cost of sales, 53% with selling and other costs. Censof: 42%. Both are listed and larger | Weak |
| Normal profit | 15% | Our judgement. Profit before tax on full cost: Censof 12%, Agmo 38% | Company decision |
| Security test | RM10,000 | Top of RM5,000 to RM10,000 for a small web system. A larger one is RM15,000 to RM45,000 | Weak, get a quote |
| Hosting, one month | RM1,000 | Three managed servers at RM303 each, rounded up because renewal costs more | Fair for a small system |
| Bank fee for a bond | 1.5% a year | HSBC 1.2% to 1.5%, MUFG 1.2% | Good |
| Yearly cost of borrowing | 7% | A little above the base lending rate, 6.43% in June 2026 | Good |
| Work speed | 10 hours a point | JDN circular 1/2025. See `methods.md` | Good on average, weak for one team |
| Support, training, data moving, manuals, site visits, backup, SMS, lowest profit, risks | See `rates.py show` | Examples. No public source found | Ask |

One day of a person = (12 months of pay, EPF, SOCSO, EIS and 1% training levy, plus one month of bonus) / 171 paid days. 171 = (260 working days - 32 days off) x 75% of time on paid projects.

Sources: [Seekers job adverts](https://seekers.my/blog/software-engineer-salary-in-malaysia-2026-plus-data-devops-cyber/), Agmo Holdings annual report 2026, [Censof accounts](https://stockanalysis.com/quote/klse/CENSOF/financials/income-statement/), [security test prices](https://www.itechguides.com/penetration-test-costs-in-malaysia/), [Exabytes servers](https://www.exabytes.my/servers/ssd-vps), HSBC and MUFG charge sheets, [lending rates](https://data.gov.my/data-catalogue/interestrates).

## Not found
No trustworthy figure was found for the day price of a private Malaysian software company, an IT trainer, or typing in one record. Say so if asked. Do not fill the gap with a guess.

## Searching the web
Search for the item, the year and "Malaysia". Prefer the maker, the government or the seller over a blog. For every figure you use, give the source and the date, and say if it is a sale price or excludes tax. A figure from the web goes in as a check, or as `rate` with its `source` when the person agrees to use it. Never send the client's name, our rates or tender details in a search.
