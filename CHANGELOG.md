# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The bot and the README no longer promise to save view-once media: after recent
  updates, Telegram does not pass it to bots.
- `/settings` no longer shows the view-once switches, and the "save any replied-to media"
  preference is no longer used.

### Fixed

- View-once rescue no longer ends with "the file is gone" when Telegram refuses to
  re-send the file by its id: the bot downloads it and uploads the bytes, and sends
  it as a document if the owner does not accept video or voice messages.

## [0.1.0] — 2026-09-10

First release.

### Added

- Deletion alerts: a copy of every message the interlocutor deletes, text and media alike.
- Edit alerts: the previous and the current version of an edited message, side by side.
- View-once rescue: replying to a self-destructing file before opening it saves it.
- Settings section reachable at `t.me/<bot>?start=settings` or `/settings`, with a switch
  per notification type and a Russian/English toggle.
- `/status` and `/purge` commands.
- SQLite snapshot storage with a retention janitor and optional media caching to disk.
- Docker image, compose file and a CI workflow across Python 3.10–3.12.

[Unreleased]: https://github.com/manch1915/vestige-bot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/manch1915/vestige-bot/releases/tag/v0.1.0
