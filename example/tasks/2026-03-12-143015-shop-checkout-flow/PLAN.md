# Shop: redesign the checkout flow
Model: Opus 5.5 (claude-opus-5-5)

Type: feature

Mode: interactive

Projects: acme-shop, acme-shop-api

## Goal

Cut the checkout from four pages to two and add guest checkout, without changing the payment provider integration.

## Decisions

- Guest checkout stores only an email address, no account is created.
- Address validation runs client-side first, server-side as the source of truth.
- Payment provider SDK stays on the current major version.

## Tasks

| # | Step | Wave | Status |
|---|------|------|--------|
| 1 | Audit the current checkout pages and events | 1 | Done |
| 2 | Add `POST /checkout/guest` endpoint | 1 | Done |
| 3 | Build the two-page checkout UI | 2 (after 1) | In progress |
| 4 | Address validation module | 2 (after 1) | In progress |
| 5 | Order confirmation email template | 3 (after 2, 3) | Todo |
| 6 | Pick a coupon field placement | 3 | Waiting on design review |
| 7 | End-to-end checkout tests | 4 (after 3, 4, 5) | Todo |

## Checklist

- [x] Feature branch created
- [x] API contract agreed
- [ ] Accessibility pass on the new forms
- [ ] Update the help-center article

## Open questions

- Should guest orders be merged into an account when the same email registers later?
- Is a one-page layout acceptable on mobile?

## Notes

Analytics events keep their old names so the dashboards do not break. See `docs/checkout.md` and the [API reference](https://example.com/docs/api).
