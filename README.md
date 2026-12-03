# NetPulse Django Backend

An independent Django backend for the NetPulse network-monitoring scenario. It uses Django's built-in admin and a local SQLite database. It does not connect to any other NetPulse application or database.

## Requirements and setup

Python 3.12 or newer is recommended. From the project root, create and activate a virtual environment, then install the pinned dependency.

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, allow scripts for the current terminal with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

Linux/macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Database and migrations

The project uses Django's default SQLite database at `db.sqlite3` in the project root. Apply migrations before using the application:

```sh
python manage.py makemigrations
python manage.py migrate
python manage.py check
```

The `devices.Device` model stores a unique device ID, name, type (Router, Switch, or Server), IP address, status (Online by default, or Offline), location, and creation timestamp.

## Django ORM

Use the ORM through the Django shell, for example:

```sh
python manage.py shell
```

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="database")
```

The ORM maps model operations to SQL: `all()` builds a `SELECT`, `filter()` adds `WHERE` conditions, `count()` runs `COUNT(*)`, and `distinct()` requests unique values. QuerySets are lazy until evaluated (for example, iterated or counted); Django handles SQL values safely through database parameters.

## Seed demonstration devices

```sh
python manage.py seed_devices
```

The command defines 15 devices: five Routers, five Switches, five Servers, five locations (Chennai, Bengaluru, Hyderabad, Coimbatore, Mumbai), 11 Online and four Offline. IPs use private `10.80.0.0/16` addresses. On a fresh database the dashboard shows 15 total, 11 online, four offline, and five locations. The command uses `get_or_create()` keyed by device ID, never overwrites existing records, and reports created, existing seed IDs, and current total counts. Running it again creates no duplicates; unrelated learner records remain included in the dashboard totals.

Current project database after seeding: 15 created, zero existing seed IDs, 16 total devices. The additional record is the earlier `DEMO-001` learner entry and has been preserved.

## Admin

Create an administrator interactively; Django will prompt for the username, email, and password. Credentials are not stored in this project.

```sh
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

Open `http://127.0.0.1:8085/admin/` and sign in with the superuser you created. The Devices admin supports create, view, update, and delete, with search by device ID/name/IP and filters by type/status.

## Server-rendered frontend

- Overview dashboard: `http://127.0.0.1:8085/`
- Device inventory: `http://127.0.0.1:8085/devices/`
- Django Admin: `http://127.0.0.1:8085/admin/`

The dashboard derives total devices, online/offline devices, and distinct locations from the database. The inventory supports a GET search across device name, ID, IP address, and location, plus device type and status filters. The Add device links open the existing Django Admin form.

## MTV request flow

The browser requests a URL, Django's URL configuration routes it to a view, and the view queries the Device model through the ORM. The ORM reads from the independent SQLite database; the view passes results to a Django template, which renders HTML back to the browser. In short: browser -> URL -> view -> model/ORM -> SQLite -> template -> browser.

## Tests

```sh
python manage.py test devices
python manage.py test
```

## Verification screenshot checklist

- Dashboard: confirm live total/online/offline/location cards and the recent-device table.
- Inventory: apply search, type, and status together; verify the query parameters and matching rows; clear filters.
- Admin: search by device ID/name/IP and filter by type/status.
- Add Device: follow the frontend link to the Django Admin creation form without saving unless intentionally adding a learner record.