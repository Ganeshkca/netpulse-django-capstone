# NetPulse Capstone Evidence

This folder collects screenshots and verification outputs for Hands-on 8. The screenshots are captured from the running Django project unless labeled `fresh`; the fresh-database dashboard uses a separate temporary SQLite file and does not change the learner database.

## Screenshots

- `01-dashboard-current.png`: Learner database totals, including the preserved `DEMO-001` record.
- `02-admin-devices.png`: Django Admin Devices model page with Add and Change actions.
- `03-dashboard-fresh-15.png`: Isolated fresh-database dashboard showing 15 total, 11 online, four offline, and five locations.
- `04-inventory-filters.png`: Search plus type/status filter result for the offline Mumbai router.
- `05-admin-search-filters.png`: Django Admin search and type/status-filter result.
- `06-add-device-form.png`: Add Device destination, opened but not submitted.
- `07-command-results.png`: Screenshot-friendly rendering of the recorded seed, migration, check, and test outputs.

## Database notes

The learner database is unchanged by screenshot preparation. It contains 15 seeded records plus the earlier `DEMO-001` learner record (16 total). The temporary fresh database was used only to capture the 15/11/4/5 dashboard, then its server and temporary settings were removed. The command log records both database contexts.