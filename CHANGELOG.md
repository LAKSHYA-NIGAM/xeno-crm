# Changelog

All notable changes to **xeno-crm** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- Celery-based async campaign delivery pipeline
- Audience segmentation with compound filter support
- Campaign delivery receipt tracking
- Pytest integration test suite

### Fixed
- Fixed race condition in concurrent campaign dispatch

### Changed
- Migrated audience filter engine to query builder pattern

---

## [1.0.0] - 2025-01-01

### Added
- Initial public release of xeno-crm.
- Core feature implementation.
- README and project documentation.
- GitHub Actions CI pipeline.

[Unreleased]: https://github.com/LAKSHYA-NIGAM/xeno-crm/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/LAKSHYA-NIGAM/xeno-crm/releases/tag/v1.0.0
