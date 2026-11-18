# Displacement in the explorer: what it measures and how to use it in planning

A short note for the sponsor, 26 October 2026. The numbers come from the built page (`index.html`).

## What it measures

The rating on each comparison street and benchmark neighbourhood answers one question. According to published
sources, did the revival there cost the residents and businesses who were already there? The rating is high,
moderate, low or unknown. It is not a forecast for Greenmount, and it is not an income index: incomes can rise
because newcomers arrive without anyone leaving, so rising incomes alone never make a place "high".

The team applies a written rule (`library.json`, `meta.displacement_rubric`) to dated, sourced evidence. Each street
card on the page lists that evidence.

| Rating | Rule |
|---|---|
| High | A source ties a large loss of existing residents or businesses to the revival: a double-digit fall in the long-standing population share, or many households or long-standing businesses forced out. This holds whether or not protections came later. |
| Moderate | Sources show rising rents or prices, a smaller loss or the loss of one group, or a loss they do not tie to the revival. |
| Low | Sources describe protections that worked (affordability covenants, rent pacts, local or tenant ownership, buying only shop units) and no documented loss. |
| Unknown | No source addresses displacement. Unknown does not mean none. |

The evidence is of four kinds:

- the share of long-standing residents (in the US cases, usually the Black share);
- counts of residents or businesses lost;
- changes in rents and home prices;
- named closures of long-standing businesses.

Of the 22 comparison streets, 6 rate high, 11 moderate, 4 low and 1 unknown. Of the 8 benchmark neighbourhoods,
U Street and Bed-Stuy rate high; the other six, Waverly included, rate moderate.

Three more checks apply to Greenmount itself:

- **Long-standing businesses.** The page marks every business documented at the same address for 15 years or more.
  There are 5 so far, and the oldest has been on record since 1977.
- **Rent pressure watch list.** For any block plan, the page lists the businesses and institutions next door to
  a storefront in the plan. These are the tenants to talk to first if owners raise rents at renewal once the block
  fills. It is a list, not a prediction: the page does not know who rents and who owns. (Changed on 18 November
  2026. The earlier flag compared modelled rents and could never switch on.)
- **Occupied buildings.** They are never planned, and the page shows no other use and no dollar figure for them.

## What it does not do

- It does not measure displacement on Greenmount. It reads the record of other places, and Waverly's own trend.
- It counts only what a source documents and ties to the revival. A story repeated without a source does not raise a
  rating, and a loss nobody wrote about can be missed.
- "Moderate" covers a wide range: Waverly's small fall in the Black share and Hampden's steep rise in prices both
  rate moderate.

## How it could be used in planning

Suppose the aim is to keep Waverly out of "high", across the neighbourhood and not only in the sponsor's buildings.
A full Greenmount raises values and rents for every landlord nearby, commercial and residential. The meter turns
that aim into three checks:

1. **A red line.** Treat the high threshold as the line not to cross: no double-digit fall in Waverly's long-standing
   population share, and no long-standing business forced out.
2. **A check before each lease mix.** Run the block plan and read its rent-pressure watch list. Pair any listed block side
   with a measure that worked in the low-rated places: stepped rents, a first right of renewal for long-standing
   tenants, buying shop units only, or the tenant-to-owner path in Idea 2.
3. **A yearly re-rating.** Rate Waverly once a year with the same rule, starting from the baseline below.

The low-rated places kept their rating with ownership and lease terms.

## Waverly baseline, for the yearly re-rating

| Indicator | Earlier | Latest | Source |
|---|---|---|---|
| Black share of residents, The Waverlies | 78.7% (2010) | 75.8% (2019-23) | BNIA Vital Signs |
| Median sale price of homes | $84,950 (2010) | $210,000 (2023) | BNIA Vital Signs |
| Median gross rent, census tracts 903, 904 and 905 | $713 to $804 (2006-10) | $951 to $1,190 (2019-23) | ACS table B25064 |
| Median household income | $34,787 (2010) | $55,871 (2023) | BNIA Vital Signs |
| Storefront parcels vacant on this frontage | | 16 of 47 (October 2026) | sponsor's storefront assessments |
| Businesses at the same address for 15 years or more | | 5 | explorer, long-standing layer |

The rating today is moderate. Prices and rents are rising, the Black share fell 2.9 points, and the published business
losses are tied to buildings held empty, not to a revival. The sources are in
`research/neighbourhoods_2026-10-26.json`.
