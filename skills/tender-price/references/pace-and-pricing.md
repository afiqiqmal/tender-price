# Pace and pricing

Two separate choices. **Pace** is the timeline we promise. **Pricing** is how much we charge. A faster pace does not lower the price by itself, so a wrong guess about speed cannot make us lose money without anyone noticing.

The script prints both tables for every job. Show them in plain words, with your recommendation, and let the person choose. Never work out a month or a price yourself.

## Pace
Put `"pace"` in `tender.json`. The default is `fast`.
| Pace | Time | Choose it when |
|---|---|---|
| `safe` | Traditional, 100% | The late penalty is heavy, or the work is new to us |
| `steady` | 80% | We use modern tools. Studies support about this much |
| `fast` | 50% | We also start from ready-made parts, and the team has done it before |
| `fastest` | 30% | The job is small and clear, and the client approves quickly |

- `fast` and `fastest` are targets, not proven figures. Say so once, and ask: "Has the team delivered at this speed before?" If not, recommend `steady`.
- Waiting for the client is added to every pace, 4 weeks by default. Change it with `"agency_weeks"`. Our speed does not shorten it.
- With the company's own speed, from its finished projects or its own answer, the paces come from its own fast and slow figures instead.
- If the script says no pace fits the time given, do not promise it. Suggest a smaller first stage, or a question to the client.

## Pricing
Put `"pricing"` in `tender.json`. The default is `standard`.
| Way | Profit | Cost based on | Choose it when |
|---|---|---|---|
| `premium` | 25% | Normal speed | We are clearly the best choice, or the job is risky |
| `standard` | 15% | Normal speed | Most jobs |
| `sharp` | 7%, our minimum | Normal speed | Strong competition, and we want this client |
| `volume` | 10% | Steady pace | Many small, similar jobs that reuse the same parts |
| `low` | 0% | Steady pace | Rarely: to enter a new market, or when people have no work |

The percentages are our defaults. The person can change them. `"margin"` still sets any other profit for one job.

**Before you recommend `volume` or `low`, show:**
1. What is left if the work takes the traditional time. The script prints it, and it can be a loss.
2. How many jobs give the profit of one standard job, and how many one team can do in a year. The script also prints the profit a year if the team is always busy. If `volume` shows less than `standard`, say so: volume then pays only when the team would otherwise be idle, or when reused parts cut the work further. Winning that many jobs is not certain either.
3. For `low`: the reason, how many times we will do it, and who approves it.

The script holds back the quotation when a price can lose money this way. Set `"accept_low_price": true` only after the person has seen the loss and said yes. Even `low` covers full cost at the steady pace. Do not go under it: a price below break-even stays blocked.

`"price_pace"` bases the cost on another pace. Use `fast` or `fastest` there only when finished projects prove the speed.

**For volume to work:** reuse the same parts, keep the scope fixed, limit free changes, and agree the price of extra work before starting. Never plan to win back a low price through changes later.

**Stay inside the rules:**
- Never agree prices with other bidders. That is bid rigging under the Competition Act 2010.
- Never suggest splitting one job into smaller ones to stay under a purchase limit.
- A price far under the agency's estimate may need an explanation. Prepare it: ready-made parts, a small scope, an experienced team. We found no fixed percentage in Treasury rules for services, so do not quote one.

## What the client sees
The quotation shows weeks for each stage, the client's review time and the finish. It does not show the pace, the tools or our cost, and you do not add them. If the tender or the client asks how the work is done, or whether AI tools are used, answer truthfully. Some tenders limit which tools may handle their data, so look for that term when you read.
