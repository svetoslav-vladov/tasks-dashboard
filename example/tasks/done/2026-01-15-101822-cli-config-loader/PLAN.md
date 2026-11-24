# CLI: config file loader
Model: Opus 5.5 (claude-opus-5-5)
Session name: acme-cli: config file loader

Projects: acme-cli

## Goal

Load settings from a TOML file, with environment variables and flags overriding it.

## Decisions

- Precedence: flags, then environment, then file, then defaults.
- Unknown keys are reported as warnings, not errors.

## Tasks

| Step | Wave | Status |
|------|------|--------|
| Parse TOML config | 1 | Done |
| Environment variable overrides | 1 | Done |
| Flag precedence rules | 2 | Done |
| Document the config format | 3 | Done |

## Checklist

- [x] Unit tests for each precedence level
- [x] Example `config.toml` added to the repo
- [x] Changelog entry

## Notes

Released in v0.4.0. No open questions remain.
