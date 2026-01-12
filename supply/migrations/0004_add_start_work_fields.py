# Generated manually to add start work fields

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('supply', '0003_auto_20250809_0820'),
    ]

    operations = [
        migrations.AddField(
            model_name='supplyrequest',
            name='started_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Дата взятия в работу'),
        ),
        migrations.AddField(
            model_name='supplyrequest',
            name='started_by',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='supply_requests_started', to=settings.AUTH_USER_MODEL, verbose_name='В работу взял'),
        ),
    ]
