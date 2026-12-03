from django.contrib import admin
from django.utils.html import format_html
from .models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
	list_display = ('device_id', 'device_name', 'device_type', 'ip_address', 'status_badge', 'location')
	search_fields = ('device_id', 'device_name', 'ip_address')
	list_filter = ('device_type', 'status')
	ordering = ('device_id',)

	@admin.display(description='Status', ordering='status')
	def status_badge(self, obj):
		status_class = obj.status.lower()
		return format_html(
			'<span class="np-status np-status--{}">{}</span>',
			status_class,
			obj.get_status_display(),
		)


admin.site.site_header = 'NetPulse Network Operations'
admin.site.site_title = 'NetPulse Admin'
admin.site.index_title = 'Fleet overview'
