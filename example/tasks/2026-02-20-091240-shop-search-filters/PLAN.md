# Shop: product search filters
Model: Sonnet 5.5 (claude-sonnet-5-5)

Type: feature

Mode: autonomous (confirmed 2026-02-20)

Projects touched:

- acme-shop
- acme-search-service

## Goal

Add price, brand and availability filters to the product search page.

## Decisions

- Filters are applied server-side and encoded in the URL query string.
- Facet counts come from the search service, not from the database.

## Waiting on user

Two product decisions block the remaining work, see the open questions below.

## Tasks

| Step | Wave | Status |
|------|------|--------|
| Define the facet schema | 1 | Done |
| Index brand and price fields | 1 | Done |
| Filter sidebar component | 2 | Waiting on user: sidebar or top bar? |
| Facet counts in the API | 2 | Todo |
| Persist filters in the URL | 3 | Todo |

## Open questions

1. Should the filters sit in a sidebar or in a top bar?
2. Do out-of-stock products stay visible by default?

## Notes

Mockups for both layouts are in `mockups.md` next to this plan.
