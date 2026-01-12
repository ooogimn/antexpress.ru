# Generated manually to fix missing smr_id field in supply_invoice table

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('production', '0003_materialrequest_description_materialrequest_title'),
        ('supply', '0011_rename_supply_acti_created_event_t_0dbadb_idx_supply_acti_event_t_0dbadb_idx_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='invoice',
            name='smr',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='supply_invoices', to='production.смр', verbose_name='Проект СМР'),
        ),
    ]
