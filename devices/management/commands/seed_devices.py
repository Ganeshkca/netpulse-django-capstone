from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


SEED_DEVICES = (
	{
		'device_id': 'RTR-CHN-001',
		'device_name': 'Chennai Core Edge Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.10.1',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'RTR-BLR-001',
		'device_name': 'Bengaluru Branch Gateway',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.20.1',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'RTR-HYD-001',
		'device_name': 'Hyderabad Distribution Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.30.1',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'RTR-CBE-001',
		'device_name': 'Coimbatore Campus Backbone Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.40.1',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'RTR-MUM-001',
		'device_name': 'Mumbai WAN Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.50.1',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'SWT-CHN-001',
		'device_name': 'Chennai Core Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.10.2',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'SWT-BLR-001',
		'device_name': 'Bengaluru Data Center Aggregation Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.20.2',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'SWT-HYD-001',
		'device_name': 'Hyderabad Office Floor Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.30.2',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'SWT-CBE-001',
		'device_name': 'Coimbatore Campus Edge Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.40.2',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'SWT-MUM-001',
		'device_name': 'Mumbai Core Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.50.2',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'SRV-CHN-001',
		'device_name': 'Chennai Identity Services Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.10.10',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'SRV-BLR-001',
		'device_name': 'Bengaluru Database Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.20.10',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'SRV-HYD-001',
		'device_name': 'Hyderabad Network Monitoring Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.30.10',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'SRV-CBE-001',
		'device_name': 'Coimbatore Backup Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.40.10',
		'status': Device.Status.OFFLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'SRV-MUM-001',
		'device_name': 'Mumbai Application Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.50.10',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
)


class Command(BaseCommand):
	help = 'Create the predefined NetPulse demonstration devices without modifying existing records.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		with transaction.atomic():
			for device_data in SEED_DEVICES:
				_, created = Device.objects.get_or_create(
					device_id=device_data['device_id'],
					defaults={
						'device_name': device_data['device_name'],
						'device_type': device_data['device_type'],
						'ip_address': device_data['ip_address'],
						'status': device_data['status'],
						'location': device_data['location'],
					},
				)
				if created:
					created_count += 1
				else:
					existing_count += 1

		self.stdout.write(f'Created: {created_count}')
		self.stdout.write(f'Existing: {existing_count}')
		self.stdout.write(f'Current total: {Device.objects.count()}')