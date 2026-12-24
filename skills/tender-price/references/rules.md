# Perolehan rules that change a price

Federal government rules, checked on 24 December 2026 in the Treasury circulars (PK). **The tender document wins over this page.** Federal statutory bodies (commissions, boards, authorities), state governments, councils, universities and government companies often have their own rules. For these, include the ePerolehan fee and the bond only if the tender mentions them, otherwise leave them out and list both as questions to the agency.

When you answer a question about a rule: say it in everyday words, name the circular, link to it, and give the date checked. If the date is more than six months old, or the matter is large, look it up again at https://ppp.treasury.gov.my. If you cannot confirm something, say so. This is not legal or tax advice.

## How they buy
Supplies and services, PK 2.1:
| Value | Method |
|---|---|
| Up to RM50,000 | Direct purchase (pembelian terus). Above RM20,000 the supplier must be registered with MOF |
| Above RM50,000 to RM500,000 | Quotation (sebut harga). Up to RM100,000 is for Bumiputera suppliers only |
| Above RM500,000 | Open tender |

## Tax
- Give the price for services **without** service tax. Agencies compare prices without it, and add it in the award letter if the company is registered. PK 1.13, 5.1 and 6.2.
- A company that does not tell the agency it is registered pays the tax itself. PK 1.13, 5.2.
- IT services, professional services and maintenance: 8%.
- Service tax is not charged on goods. Goods fall under sales tax, and federal, state and local government can be exempt from it with a certificate made online in MySST, also when we buy for them. Ask the supplier if their price includes sales tax. PK 1.13, 2.1.

## Fees and guarantees we pay
In `tender.json`, `contract` makes the calculator work these out:
| What | Rule | How to enter it |
|---|---|---|
| ePerolehan fee, PK 5.1, 4.2.3 | Paid once: 0.8%, at most RM9,600. Paid in several payments: 0.4% of each, at most RM4,800 each. Taken out of what they pay us | `"eperolehan": "once"`, or `"payments"` with `"payments": 24` |
| Performance bond, PK 4.2, 9.23.8 | None up to RM200,000. 2.5% up to RM500,000. 5% above. From two years, based on one year's value. Lasts until 12 months after the contract ends | `"bond_months"`: contract months + 12. Also give `duration_months` for the whole contract |
| Stamp duty | A government service contract is usually exempt. A subcontract is usually 0.1%. *Law firm summary, check with a tax adviser* | `"stamp_duty": true` only when we pay it |

Use ePerolehan only when the job is bought through that system. Local companies registered with MOF do not pay a tender deposit.

## How bids are judged
- They choose the offer that is best for the government and are not bound to take the cheapest. PK 2.2 for tenders, PK 2.9 for quotations.
- In a two-step evaluation, only offers that pass the technical check are looked at on price. In one step, both are marked together. PK 2.9, 12.7. Technical marks count for at least half of the total. In the circular's own example, technical is 50%, price and money strength 50%, and the pass mark for the **total** is 70%. Each agency sets its own. PK 2.2, 5.12.
- No official "too low" line was found for supplies and services. The cut-off formula people talk about is for building works.
- They check our liquid money: 1.5% of their estimate up to RM500,000, 3% up to RM10 million, 5% above. PK 2.2.
- Bumiputera price advantage: 10% (above RM100,000 to RM500,000), 7% (to RM1.5 million), 5% (to RM5 million), 3% (to RM10 million), 2.5% (to RM15 million), none above. PK 1.5. If we do not have it, a competitor who does can win at a price that much higher.

## During the contract
- Quotation prices hold for at most 90 days and cannot be extended. Tenders at least 90 days. PK 2.9, PK 2.2.
- One offer only in a quotation, no second choice. PK 2.9.
- Late penalty for ICT services, example formula: (bank base lending rate + 1%) x contract value / 365 x days late, with no upper limit. PK 4.2, 9.10. Enter `"penalty_percent_a_year"` as the bank rate + 1.
- No extra money when material prices rise. PK 4.1.
- Advance payment: up to 25% for goods and 15% for services, with limits and a bank guarantee. PK 4.1.
- Payment target: 14 days from a complete invoice. PK 5.1.
- Source code belongs to the government. PK 2.1.

## Coming
The Government Procurement Act 2026 (Act 882) is passed. No start date was found on 24 December 2026. Check before relying on this page in 2027.

## Links
`https://ppp.treasury.gov.my/loadpdf/pindaan/` followed by:
PK 1.5 `4bfef1e0-6738-4771-b647-b21348b94e3d`, PK 1.13 `3e9510f6-f54d-479a-ad74-1a58b146aa29`, PK 2.1 `ca83adb6-31db-422c-9d59-3a3dcdd104a4`, PK 2.2 `9cd7e33a-7575-49e9-a52b-f525c2b76b9c`, PK 2.9 `76cfb925-dc36-48d7-9e57-27cb40944ccf`, PK 4.1 `53af7baf-7cfd-4473-88d0-ebd8c8f3a54c`, PK 4.2 `b59c1a92-8459-4a3f-a88d-9e6aa428325f`, PK 5.1 `4ae13a41-ce2c-411b-80ab-04c4b08c8f5d`
