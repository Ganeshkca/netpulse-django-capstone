# Command Results

## Fresh isolated database

First `python manage.py seed_devices`:

```text
Created: 15
Existing: 0
Current total: 15
```

Second `python manage.py seed_devices`:

```text
Created: 0
Existing: 15
Current total: 15
```

## Learner database

Initial seed run preserved the pre-existing `DEMO-001` record:

```text
Created: 15
Existing: 0
Current total: 16
```

Repeated verification runs:

```text
Created: 0
Existing: 15
Current total: 16
```

Both repeated runs reported the same result. No learner records were overwritten or deleted.

## Validation

```text
python manage.py check
System check identified no issues (0 silenced).

python manage.py test
Found 14 test(s).
Ran 14 tests in 0.102s
OK
Test database created and destroyed.

python manage.py makemigrations --check --dry-run
No changes detected

python manage.py showmigrations devices
devices
 [X] 0001_initial
```

## Verified pages

- `http://127.0.0.1:8085/`
- `http://127.0.0.1:8085/devices/`
- `http://127.0.0.1:8085/admin/`

An isolated temporary screenshot server at port 8086 displayed the fresh 15/11/4/5 totals. It is not the learner database server.