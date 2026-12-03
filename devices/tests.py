from io import StringIO

from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def setUp(self):
		self.device = Device.objects.create(
			device_id='RTR-001',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.1',
			location='Main Office',
		)

	def test_status_defaults_to_online(self):
		self.assertEqual(self.device.status, Device.Status.ONLINE)

	def test_device_id_must_be_unique(self):
		with self.assertRaises(IntegrityError), transaction.atomic():
			Device.objects.create(
				device_id=self.device.device_id,
				device_name='Duplicate Router',
				device_type=Device.DeviceType.ROUTER,
				ip_address='192.0.2.2',
				location='Branch Office',
			)

	def test_string_representation(self):
		self.assertEqual(str(self.device), 'RTR-001 - Core Router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_options(self):
		self.assertIsInstance(admin.site._registry[Device], DeviceAdmin)
		model_admin = admin.site._registry[Device]
		self.assertEqual(
			model_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status_badge', 'location'),
		)
		self.assertEqual(model_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(model_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(model_admin.ordering, ('device_id',))


class DashboardViewTests(TestCase):
	def setUp(self):
		Device.objects.create(
			device_id='RTR-101',
			device_name='Edge Router Alpha',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.11',
			status=Device.Status.ONLINE,
			location='North Office',
		)
		Device.objects.create(
			device_id='SWT-202',
			device_name='Access Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='198.51.100.27',
			status=Device.Status.OFFLINE,
			location='West Office',
		)
		Device.objects.create(
			device_id='SRV-303',
			device_name='Compute Node',
			device_type=Device.DeviceType.SERVER,
			ip_address='192.0.2.33',
			status=Device.Status.ONLINE,
			location='North Office',
		)

	def test_dashboard_shows_dynamic_device_counts(self):
		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total'], 3)
		self.assertEqual(response.context['online'], 2)
		self.assertEqual(response.context['offline'], 1)
		self.assertEqual(response.context['locations'], 2)
		self.assertEqual(
			list(response.context['recent_devices'].values_list('device_id', flat=True)),
			['SRV-303', 'SWT-202', 'RTR-101'],
		)

	def test_empty_dashboard_shows_zero_counts(self):
		Device.objects.all().delete()
		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total'], 0)
		self.assertEqual(response.context['online'], 0)
		self.assertEqual(response.context['offline'], 0)
		self.assertEqual(response.context['locations'], 0)
		self.assertContains(response, 'No devices yet')

	def test_inventory_lists_device_fields(self):
		response = self.client.get(reverse('device_list'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.context['devices']), 3)
		self.assertContains(response, 'SWT-202')
		self.assertContains(response, '198.51.100.27')
		self.assertContains(response, 'West Office')
		self.assertContains(response, 'Created')

	def test_search_matches_name_id_ip_and_location(self):
		search_cases = (
			('Edge Router Alpha', 'RTR-101'),
			('SWT-202', 'SWT-202'),
			('198.51.100.27', 'SWT-202'),
			('West Office', 'SWT-202'),
		)
		for search_term, expected_id in search_cases:
			with self.subTest(search_term=search_term):
				response = self.client.get(reverse('device_list'), {'search': search_term})
				self.assertEqual(
					list(response.context['devices'].values_list('device_id', flat=True)),
					[expected_id],
				)

	def test_filters_by_type_and_status_and_preserves_selection(self):
		response = self.client.get(reverse('device_list'), {
			'device_type': Device.DeviceType.SWITCH,
			'status': Device.Status.OFFLINE,
		})

		self.assertEqual(
			list(response.context['devices'].values_list('device_id', flat=True)),
			['SWT-202'],
		)
		self.assertEqual(response.context['selected_device_type'], Device.DeviceType.SWITCH)
		self.assertEqual(response.context['selected_status'], Device.Status.OFFLINE)

	def test_invalid_filter_choices_are_ignored(self):
		response = self.client.get(reverse('device_list'), {
			'device_type': 'unknown',
			'status': 'unknown',
		})

		self.assertEqual(len(response.context['devices']), 3)
		self.assertEqual(response.context['selected_device_type'], '')
		self.assertEqual(response.context['selected_status'], '')

	def test_empty_inventory_has_an_empty_state(self):
		Device.objects.all().delete()
		response = self.client.get(reverse('device_list'))

		self.assertEqual(response.status_code, 200)
		self.assertFalse(response.context['devices'])
		self.assertContains(response, 'No devices found')


class SeedDevicesCommandTests(TestCase):
	def run_seed_command(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def test_seed_creates_expected_counts_and_filterable_devices(self):
		output = self.run_seed_command()

		self.assertIn('Created: 15', output)
		self.assertIn('Existing: 0', output)
		self.assertIn('Current total: 15', output)
		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.values('location').distinct().count(), 5)
		self.assertEqual(Device.objects.filter(location='Chennai').count(), 3)
		self.assertEqual(Device.objects.filter(device_name__icontains='database').count(), 1)

	def test_seed_command_is_idempotent(self):
		self.run_seed_command()
		output = self.run_seed_command()

		self.assertIn('Created: 0', output)
		self.assertIn('Existing: 15', output)
		self.assertIn('Current total: 15', output)
		self.assertEqual(Device.objects.count(), 15)

	def test_seed_preserves_existing_device_with_matching_id(self):
		learner_device = Device.objects.create(
			device_id='RTR-CHN-001',
			device_name='Learner Existing Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.10.10',
			status=Device.Status.OFFLINE,
			location='Learner Lab',
		)
		output = self.run_seed_command()

		learner_device.refresh_from_db()
		self.assertIn('Created: 14', output)
		self.assertIn('Existing: 1', output)
		self.assertIn('Current total: 15', output)
		self.assertEqual(learner_device.device_name, 'Learner Existing Router')
		self.assertEqual(learner_device.ip_address, '192.168.10.10')
		self.assertEqual(learner_device.status, Device.Status.OFFLINE)
		self.assertEqual(learner_device.location, 'Learner Lab')
		self.assertEqual(Device.objects.count(), 15)
