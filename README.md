# Tender Price

Helps you work out the price for a tender or quotation in Malaysia, for government agencies and private clients. Attach the tender, answer a few questions in plain words, and get a price with the full working and a quotation. You do not need to know IT.

It works inside an AI tool such as Claude, ChatGPT or Claude Code. **[Install it](INSTALL.md)** once, then ask in your own words.

[How it works](#how-it-works) · [What you can ask](#what-you-can-ask) · [What you get](#what-you-get) · [Real answers](#real-answers) · [Who does the work](#who-does-the-work) · [Pace and pricing](#pace-and-pricing) · [Before you send](#before-you-send) · [Our figures](#our-figures)

## How it works

```mermaid
flowchart LR
    A["1. You attach<br/>the tender"] --> B["2. AI reads it and<br/>lists what is needed"]
    B --> C["3. You check the list<br/>and our figures"]
    C --> D["4. Calculator works<br/>out the price"]
    D --> E["5. You get the price,<br/>working and quotation"]
    E -. "What if?" .-> C
```

| Who | Does what |
|---|---|
| **You** | Attach the tender, correct the list, confirm it, and decide the price |
| **The AI** | Reads every page, lists the work, finds hidden costs, asks about unclear points, and explains |
| **The helpers** | On a large job, extra AI workers read, check and research at the same time. [See who does what](#who-does-the-work) |
| **The calculator** | Does all the sums. The same list always gives the same price |

The AI may read a tender slightly differently each time. That is why step 3 matters: you confirm the list before you get a final price.

### Example, from start to finish

This uses the made-up tender in [`sample/tender.md`](sample/tender.md), for a council that wants a hall booking system. Attach it to try this yourself.

| | You type | You get |
|---|---|---|
| 1 | `Price this tender, budget RM500,000` | A first estimate: **RM476,675**, which is RM23,325 under the budget. It could be RM414,025 with a fast team or RM581,091 with a slow one |
| 2 | | The list to check: 34 things to build, 10 other costs, 5 risks and 8 unclear points, each with its tender page. For example: "How many emails and SMS are sent each month?" If it is double, the price goes up RM11,558 |
| 3 | | Our figures to check, such as day costs, overhead and profit |
| 4 | `All fine` or `Training is 3 sessions, not 5` | The final price, the full working in Excel and the quotation in Word |
| 5 | `What if we leave out the optional parts?` | RM462,753, which is RM13,922 less |

## What you can ask

Copy any of these and change the details. You can write in English or Malay.

| When | Type this | You get |
|---|---|---|
| **A tender arrives** | `Should we bid for this?` and attach it | Bid, bid only if, or do not bid. The reasons, and questions for us and for the agency |
| **The client's idea is not clear** | `The council wants a booking system, help me work out what they need` | Simple questions one at a time, then a list in three sizes: must have, good to have, later. An early price range |
| **You need a price** | `Price this tender, budget RM500,000` | Price, full working and quotation |
| | `Price 20 laptops at RM3,500 each from our supplier, with 3 years of support` | The same, for equipment and services |
| | `Show me the detailed costing for each module and feature` | The days, cost, profit and price of each one, then the other costs and risks. [See how detailed](#how-detailed-is-the-costing) |
| | `Make the quotation in Bahasa Melayu` | The quotation in Malay |
| **You want to try another price** | `What if we leave out the optional parts?` | Old price, new price and the difference |
| | `What if our profit is 10%?` | For the sample: RM455,950 |
| | `What if we offer RM450,000?` | For the sample: profit falls to RM32,775, still above our lowest accepted profit |
| | `It is over budget. What can we do?` | Choices that fit, or what would have to change |
| **You want another timeline** | `How fast can we deliver this? Show me the safe and the fast timeline` | The time at four paces, from traditional to fastest, including the weeks spent waiting for the client |
| **You want another price** | `Price this for volume, cheap and quick` or `What is our lowest price?` | The price five ways, the profit in each, and what you lose if the work takes longer |
| **You want ideas** | `We want to win this but RM500,000 is tight. Give us ideas` | Up to five ideas, what each does to the price, the catch, and the one to choose |
| **You need to know more first** | `Do deep research: what does signing in with MyDigital ID really need, and what does it cost us?` | A short report with links, dates and how far to trust each source, and what it changes in our price. It takes a few minutes and uses more of your AI plan |
| **You already have a price** | `Is RM430,000 reasonable for this?` | How it compares with the government's method, our cost and our lowest accepted profit |
| **Something is unclear** | `Write the questions I should send to the client` | A short message, with none of our prices or costs in it |
| | `Do we include service tax in our offer?` | A plain answer, with a link to the government circular |
| **You look after our figures** | `Set up our figures` | An Excel file with our day costs, overhead and profit |
| | `We won this project. Record it` | The project is saved, so later prices can use our real work speed |

It prices software, equipment, licences, cloud, support, training, staff, or a mix.

## What you get

### The quotation, for the client

`quotation.docx`, a Word file with the price for each item, service tax, what the price assumes, and the terms. This is the first part of the one made from the sample tender:

<img src="docs/images/quotation.png" alt="Sample quotation with 11 priced items, service tax, and a total of RM476,675" width="560">

It says DRAFT because nobody has confirmed the company figures in the sample. You get no quotation at all while the list is not confirmed, a price is missing, or the price is below our cost or over the budget. The AI tells you which one it is.

### The full working, for us only

`working.xlsx`, an Excel file that shows how the price was worked out. **Never send this to the client.** It shows our cost and profit.

<img src="docs/images/working.png" alt="First sheet of the sample working file, from build cost to price with service tax" width="720">

| Sheet | Answers |
|---|---|
| Price | What is the price, and how was it worked out step by step? |
| Modules | What does each module and feature cost us, what do we sell it for, and how many days does each person need? |
| Functions | What are we building, on which tender page, and what does each part cost? |
| Effort | How many days of work, and by whom? |
| Costs and risks | What else do we pay for, and what could go wrong? |
| Options | What if we take less profit, leave out the optional parts, or the work takes longer? |
| Questions | What is unclear, what did we assume, and how much could it add? |
| Pace and pricing | How long at each pace, and what do we earn at each way to price? |
| Cross-check | What might the agency expect to pay, using the government's method? |

#### How detailed is the costing?

Very detailed, every time. You do not need to ask for it. These are real lines from the sample:

| Level | Example from the sample |
|---|---|
| Each module | Payment: 6 features, 36.2 days, costs us RM31,073, profit RM4,642, price **RM35,715** before service tax |
| Each feature | Public registration: tender page 4, 5.0 days, costs us RM4,286, price **RM4,926** before service tax. There are 34 lines like this, with the days of each person |
| Each person | Developer: 96.7 days x RM540.40 = **RM52,262**. The same for project manager, business analyst, tester, and design and DevOps |
| Each stage | Build stage: 92.8 days, of which the developer has 69.6. The same for start, design, testing and go-live |
| Each other cost | User training: 5 sessions x RM1,500 = **RM7,500**, tender page 3 |
| Each risk | Old data is messy: 50% chance x RM12,000 = **RM6,000** added |
| Each step to the price | Direct cost RM288,783, then overhead 25%, waiting for payment, risk, bond fee, profit 15% and service tax, to reach **RM476,675** |

Days and money are shared by size, so two features of the same size cost the same. Training, hosting and other items are priced on their own, not inside a module.

What it does not show: money in and out month by month. The Excel file holds results, not live formulas, so to change a figure, ask the AI and it runs the calculator again.

Open the real files: [quotation](sample/result/quotation.docx) and [working](sample/result/working.xlsx).

## Real answers

These are shortened from test chats on 25 December 2026. They use made-up requests and our default figures.

<details>
<summary><b>"Should we bid for this?"</b></summary>

> **Bid only if** you can answer yes to the questions below and we get two missing prices.
>
> Early price range: RM408,640 with a fast team to RM575,701 with a slow team, including service tax. The council's ceiling is RM500,000, so a slow team would put us over it. The range leaves out the door tablets and the insurance, so the real figure is higher.
>
> **Please answer yes or no**
> - Are we registered for the work category the council requires?
> - Have we built a booking or online payment system before?
> - Are people free to build it over 8 months?
> - Can we get a 5% performance bond and public liability insurance?
>
> **Ask the council soon.** Closing is 15 January 2027.
> - What must the two door tablets do?
> - Who pays the payment gateway fees?

</details>

<details>
<summary><b>"The council wants a meeting room booking system, help me work out what they need"</b></summary>

It asked eight simple questions, such as "What goes wrong today, and who feels it?", then answered:

> **Early estimate for the basic version: RM115,540 to RM178,095, including service tax.** Until the council agrees the list in writing, the real cost can still be from half to double.
>
> **Before building anything, check this.** A shared calendar may solve the double bookings without new software. Ask the council whether it already uses Microsoft 365 or Google Workspace.
>
> | Size | What is in it |
> |---|---|
> | **Must have** | See free rooms, book with clashes blocked, change or cancel, approval for big rooms, monthly report |
> | **Good to have** | Repeat bookings, save the report as a spreadsheet, front desk screen |
> | **Later** | Links to staff calendars, screens at room doors, payment |
>
> I recommend **Must have**. It fixes the double bookings.

</details>

<details>
<summary><b>"Is RM430,000 reasonable for this?"</b></summary>

> **It looks reasonable against the government's estimating method, but it is too low for us to accept yet.**
>
> | Check | Result, with service tax |
> |---|---|
> | Government method, a guide only | RM360,483 to RM440,591, so RM430,000 is inside |
> | Council's ceiling | RM500,000, so it is within |
> | Our cost with no profit | RM409,815 |
> | Our lowest price, 7% profit | RM438,503, so RM430,000 is below it |
>
> Two costs are not included yet: the door tablets and the insurance. If the team works slowly, this price loses RM65,623.

</details>

<details>
<summary><b>"Do we include service tax in our offer?"</b></summary>

> **For a federal government offer, give the price without service tax.** Agencies compare prices without it, and add it in the award letter if the company is registered.
>
> The tender document wins over this. State governments, councils and universities often have their own rules, and this rule does not cover private clients.
>
> Source: Treasury circular PK 1.13, checked 24 December 2026.

</details>

## Who does the work

The AI works like a senior tender estimator on your side: careful with money, honest when a price is too low, and always with one recommendation. It is still an AI, so it will not claim experience it does not have.

It picks who does each part, so a simple job stays quick and cheap and a large one is checked twice.

| Part of the job | Who does it | Model |
|---|---|---|
| All the sums | The calculator | None, so it is free and always the same |
| Talking, listing the work, ideas and advice | The AI you are chatting with | The one you chose |
| Reading more than 150 pages | Reader helpers, side by side | Haiku, the cheapest |
| Deep research | One researcher for each question | Sonnet, the middle one |
| Checking the list against the tender, for more than 40 pages or RM500,000 and above | A checker who has not seen the list before | Opus, a strong one |

You do not need to choose anything. Say `keep it cheap` to skip the checker, or `use the best` to run every helper on Opus. [Why these models](skills/tender-price/references/helpers.md#where-this-comes-from).

**The helpers work in Claude Code and Cowork.** In the ordinary Claude chat, ChatGPT and other tools, the AI does the same steps by itself, one after another.

## Pace and pricing

Two settings. Change them for one job in the chat, or save your usual ones in our figures.

**Pace is the timeline we promise.** For the sample tender:

| Pace | Total time | Good for |
|---|---|---|
| Safe | 7.6 months | Heavy late penalties, or work that is new to us |
| Steady | 6.2 months | A team with modern tools |
| **Fast** (default) | 4.2 months | A team that also reuses ready-made parts |
| Fastest | 2.9 months | Small, clear jobs with quick approvals |

Each includes 4 weeks of waiting for the client. Fast and fastest are targets. Studies support about 10% to 25% less work, so promise them only if your team has done it before.

**Pricing is how much we charge.** The same sample, with service tax:

| Way | Price | Our profit | If the work takes the traditional time |
|---|---|---|---|
| Premium | RM518,125 | RM95,672 | The same |
| **Standard** (default) | RM476,675 | RM57,403 | The same |
| Sharp, to beat strong competition | RM443,515 | RM26,788 | The same |
| Volume, for many small similar jobs | RM415,999 | RM34,918 | Profit RM1,279 |
| Low, to enter a new market | RM378,181 | None | **Loss of RM33,628** |

Volume needs care. On this sample, a team that is always busy earns about RM79,000 a year with volume and RM104,000 with standard. Volume pays when people would otherwise be idle, or when reused parts cut the work further.

A faster pace does not lower the price by itself. When a low price could lose money, the quotation is held back until you say you accept it. The client sees only the weeks for each stage, never the pace or our cost.

## Before you send

- **Ask a second person to check `working.xlsx`.** The AI can misread a tender.
- **The price is our cost plus profit. It does not predict the winning price.** On two real tenders it came out far above the winner. See "Tried on two real tenders" in [`methods.md`](skills/tender-price/references/methods.md).
- **Do not send a quotation marked DRAFT.** Confirm our figures first.
- **Use your work account,** not a personal one. Tenders and our costs are confidential.

Something not working? See [If something goes wrong](INSTALL.md#if-something-goes-wrong).

## Our figures

The default figures are the same for everyone. Some come from public sources and some are only examples. [`market.md`](skills/tender-price/references/market.md) says which.

When you confirm or change them, your answer is saved in an Excel file called `our-rates.xlsx`. On your own computer it is in a folder called `.tender-price` inside your home folder, and the skill finds it by itself. In a chat app, download the file and attach it next time. Do not put it on GitHub.

Use what a person costs the company for a day, not their salary. Add three finished projects with the hours they took, and the calculator uses our real work speed instead of the default.

---

## For the person who looks after this skill

| To change | Edit |
|---|---|
| Default figures for everyone | `skills/tender-price/settings.json` |
| Counting rules | `skills/tender-price/references/counting.md` |
| Steps the AI follows | `skills/tender-price/SKILL.md` |
| Perolehan rules, market prices, methods | `skills/tender-price/references/` |
| Helpers and their models | `agents/` and `skills/tender-price/references/helpers.md` |
| Figures form | `skills/tender-price/scripts/rates.py` |
| Formula | `skills/tender-price/scripts/price.py` |

After a change:

1. Run `python3 -m unittest discover tests`.
2. Raise `version` in `.claude-plugin/plugin.json`. Without this, Claude Code does not see an update.
3. After merging, build the file and attach it to a new GitHub release, keeping the name `tender-price.zip`:

   ```
   cd skills && zip -r ../tender-price.zip tender-price -x '*__pycache__*'
   ```

The default work speed is 10 hours a point (JDN circular 1/2025), about 5 days for a simple form. An older `~/.tender-price/settings.json` still works. Rules and outside prices carry the date they were checked. Look them up again every six months.

## Licence

Free to use, change and share under the [MIT licence](LICENSE). This is not an official government tool. The default figures are only a starting point, so use your own and check every price before you send it.
