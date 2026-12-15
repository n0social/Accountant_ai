# Research 02 — Data connectivity (mobile PFM)

**Status:** Complete. US-first consumer app: banks, cards, investments.

## MVP stack (recommended)

| Layer | Choice | Why |
|-------|--------|-----|
| Bank + card | [Plaid](https://plaid.com/docs/) Transactions (+ optional Recurring, Enrich) | Self-serve sandbox, mobile SDKs, `/transactions/sync`, webhooks |
| Investments (same UX) | Plaid Investments | One vendor; subset of institutions vs bank tx |
| Brokerage gap-fill | [SnapTrade](https://snaptrade.com/brokerage-api) | ~45+ brokers; optional tax lots; not bank aggregation |
| Fallback | OFX/QFX + CSV → same normalized schema | Credit unions, unsupported brokers, migration |

**Optional parallel eval:** Finicity sandbox; at scale add **Akoya** for OAuth-heavy bank volume.

## Architecture

Mobile (link_token only) → your API → webhooks + sync workers → **normalized** `connections`, `accounts`, `transactions`, `positions`, `securities`, `sync_cursors`.

Treat **bank Items** and **broker connections** as separate types; unify downstream.

## Regulation (US)

- **CFPB 1033:** tailwind for **depository + credit card** data over time; compliance dates uncertain (stays / reconsideration).
- **Not in 1033 scope:** standalone brokerage/retirement → still aggregator/OAuth market.
- MVP: **read-only aggregation**; avoid payment initiation until product/legal ready.

## Unit economics risks

- Plaid: cost per **Item × product** (multiple banks = multiple Items).
- SnapTrade: per connected user + monthly minimum.
- Model **linked institutions per user** before subscription pricing.

## What APIs do not give you

Complete tax lots, wash-sale logic, future income/rent (forecast inputs), real estate, self-custody crypto, perfect categorization, EOD-delayed holdings prices.