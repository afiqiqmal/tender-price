# How governments and companies estimate

Read this when someone asks why the price is what it is, or wants to defend it.

## What this skill does
Count what the system does, give each function a size in points, turn points into days of work, days into cost, then add other costs, risk, fees and profit. This is function point analysis (FPA), the method in the Malaysian government's KRISA guide. The sizes are the same worldwide.

## What the agency does
The Malaysian Digital Department (JDN) tells agencies to use this, circular 1/2025 and price catalogue 2.2 (21 April 2025):
1. Points x 10 hours / 8 = days of work.
2. Days split by stage: start 8%, requirements 11.5%, design 20.2%, build 30.2%, joining 5%, testing 20.1%, go-live 5%.
3. Days x day rate. Day rate = monthly pay / 28 x a multiplier, at most 2.7 for professionals and 2.1 for support staff. Examples: RM466 with 6 years' experience, RM909 with 18, and RM248 for a programmer with 6.
4. Add licences, moving data, independent testing and other costs, then 8% service tax.
5. Allow 10% below to 10% above.

The calculator repeats this for the same list. It uses the average day rate in the catalogue's own example, RM737, so it is a guide and not the agency's real estimate. JDN's guide for agency ICT applications (version 3.2, December 2025) also says changing a ready-made product must not cost more than 30% of that product's price.

No official Malaysian price for one point was found. RM1,200 appears in a JDN template, but only as an example. No public online calculator from Johor or any other state was found either.

## Work speed
Hours for one point, the figure that moves a software price most:
| Source | Hours |
|---|---|
| JDN circular 1/2025 | 10 |
| Brazil's government guide, 2026 | 10 |
| International records (ISBSG), new systems, middle | 9.1 |
| Same, changes to old systems | 12.7 |
| Same, web systems | 7.1 |
| Older KRISA example | 15 |

The skill starts at 10, with 7 for a fast team and 15 for a slow one.

We tested this in December 2026 on 599 finished projects published for research (China, Finland and one Finnish bank, older jobs in other countries, so a guide only):
- The middle project took 8 to 11 hours a point, so 10 is a fair start.
- Only about 3 in 10 to 4 in 10 projects fell between 7 and 15. About a quarter to a third were slower than 15. The range the calculator prints is a fast and a slow team, not the best and worst case.
- Three of a company's own projects helped a lot when its pace was far from 10. In one Canadian software house the typical error fell from 39% to 31%, and on its newest tools from 163% to about 30%. In the bank, whose pace was already near 10, they did not help (45% and 48%).

So ask for finished projects, and say plainly that software estimates are often off by half.

## Tried on two real tenders
In December 2026 we priced two closed tenders of one federal body with the default figures, without looking at the result first. Prices are before SST. The notices do not say if the winning price includes it.
| Tender | Agency's estimate | Winning price | Our price |
|---|---|---|---|
| Add a claims module to an accounting system (2024) | RM150,000 | RM91,800 | RM158,534 |
| New case management system (2024) | RM250,000 | RM211,248 | RM453,272, with two licence prices still missing |

- With the default figures the calculator gives what the work costs a company starting from nothing. It does **not** predict the winning price, and both times it was far above it. A winner may already have a similar product, a cheaper team, or accept little profit. The notices do not say which.
- The winners were at 61% and 84% of the agency's estimate. Two tenders are too few for a rule, but a price just under the estimate may still lose.
- The first run on the new system counted too much and gave RM486,347. Rules 14 to 16 in `counting.md` came from that. Later corrections, for support counted twice, would bring the two prices to about RM115,000 and RM416,000, but these were made after the winning prices were known, so they prove nothing.

When our price is far above the agency's estimate, check the list first, then ask what we already have that can be reused.

## Changing an old system
Brazil's guide (SISP 3.0, 2026) counts a changed function at 63% of its size when we built the system, 84% when someone else did, and a removed one at 50%. Malaysia has no published figure that we found.

## Time
Normal build time in months is about 3 x the cube root of the staff-months. Finishing in 85% of normal time costs about 14% more, and in 75% about 43% more (COCOMO II). Below that, more people do not help.

Studies of modern tools, read on 28 December 2026. Most measure one developer's task, not a whole project:
| Finding | Source |
|---|---|
| From 19% slower to 56% faster on single tasks | [METR 2025](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/), [Peng 2023](https://arxiv.org/pdf/2302.06590) |
| 26% more coding tasks finished, 4,867 developers | [Cui 2025](https://economics.mit.edu/sites/default/files/inline-files/draft_copilot_experiments.pdf) |
| 10% to 15% more output, 25% to 30% when the whole process changes. Writing and testing code is only 25% to 35% of the time | [Bain 2025](https://bain.com/insights/from-pilots-to-payoff-generative-ai-in-software-development-technology-report-2025) |
| 10% to 25% fewer hours a size point in 2023 to 2025 projects. It does not record which tools were used | [ISBSG 2026](https://www.isbsg.org/wp-content/uploads/2026/02/Short-Paper-2026-02-Impact-of-AI-Assisted-Development-on-Productivity-and-Delivery-Speed.pdf) |

So 10% to 25% less work is a fair reading for a whole project. The steady pace, 80%, is inside it. We found no study that shows a whole project done in half the time or less. The fast (50%) and fastest (30%) paces are our own targets, and need ready-made parts as well as tools.

## Low prices
Lines other governments use to ask a bidder to explain, not to reject: United Kingdom 10% under the average or the estimate, India 30% under the estimate, Indonesia under 80% of the estimate. The calculator speaks up at 30% under and 10% over the agency estimate.

## How sure is it?
Before the need is agreed, real cost can be half to double the estimate. With full requirements, about two thirds to one and a half times. Many projects finish near the estimate, but a few run far over, so the average is worse than the middle. That is why the calculator gives a range.

## Profit words
15% added on cost is 13% of the price. The rates file uses the first. A 5% discount on a price with 13% profit gives away over a third of the profit.
