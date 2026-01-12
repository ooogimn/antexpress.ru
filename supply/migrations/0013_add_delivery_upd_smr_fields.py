# Generated manually to fix missing smr_id fields in delivery and upd tables

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('production', '0003_materialrequest_description_materialrequest_title'),
        ('supply', '0012_add_smr_to_invoice_force'),
    ]

    operations = [
        migrations.AddField(
            model_name='delivery',
            name='smr',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='supply_deliveries', to='production.смр', verbose_name='Проект СМР'),
        ),
        migrations.AddField(
            model_name='upd',
            name='smr',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='supply_upds', to='production.смр', verbose_name='Проект СМР'),
        ),
    ]
