from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from decimal import Decimal
from participants.models import Employee

"""Модель категории ТМЦ"""
class TMCCategory(models.Model):
    name = models.CharField('Название категории', max_length=100)
    code = models.CharField('Код категории', max_length=10, unique=True)
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активна', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Категория ТМЦ'
        verbose_name_plural = 'Категории ТМЦ'
        ordering = ['name']

    def __str__(self):
        return self.name

"""Модель подкатегории ТМЦ"""
class TMCSubcategory(models.Model):
    category = models.ForeignKey(TMCCategory, on_delete=models.CASCADE, verbose_name='Категория')
    name = models.CharField('Название подкатегории', max_length=100)
    code = models.CharField('Код подкатегории', max_length=10, unique=True)
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активна', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Подкатегория ТМЦ'
        verbose_name_plural = 'Подкатегории ТМЦ'
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.category.name} - {self.name}"

"""Модель ТМЦ"""
class TMC(models.Model):
    subcategory = models.ForeignKey(TMCSubcategory, on_delete=models.CASCADE, verbose_name='Подкатегория')
    code = models.CharField('Код ТМЦ', max_length=20, unique=True)
    name = models.CharField('Наименование', max_length=200)
    description = models.TextField('Описание', blank=True)
    specifications = models.TextField('Технические характеристики', blank=True)
    unit = models.CharField('Единица измерения', max_length=20)
    purchase_price = models.DecimalField('Цена закупки', max_digits=10, decimal_places=2, 
                                       validators=[MinValueValidator(Decimal('0.01'))])
    sale_price = models.DecimalField('Цена продажи', max_digits=10, decimal_places=2, 
                                   validators=[MinValueValidator(Decimal('0.01'))])
    own_price = models.DecimalField('Собственная цена', max_digits=10, decimal_places=2, 
                                  validators=[MinValueValidator(Decimal('0.01'))])
    is_multi_component = models.BooleanField('Многокомпонентный', default=False)
    weight = models.DecimalField('Вес (кг)', max_digits=8, decimal_places=3, null=True, blank=True)
    dimensions = models.CharField('Габариты', max_length=100, blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                                 verbose_name='Создал', related_name='supply_tmc_created')

    class Meta:
        verbose_name = 'ТМЦ'
        verbose_name_plural = 'ТМЦ'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"

"""Модель рецепта многокомпонентного ТМЦ"""
class TMCRecipe(models.Model):
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ', related_name='recipe')
    component = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='Компонент', related_name='used_in')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                 validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Рецепт ТМЦ'
        verbose_name_plural = 'Рецепты ТМЦ'
        ordering = ['tmc', 'component']
        unique_together = ['tmc', 'component']

    def __str__(self):
        return f"{self.tmc.name} - {self.component.name} ({self.quantity})"

"""Модель склада"""
class Warehouse(models.Model):
    name = models.CharField('Название склада', max_length=100)
    code = models.CharField('Код склада', max_length=10, unique=True)
    address = models.TextField('Адрес')
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Склад'
        verbose_name_plural = 'Склады'
        ordering = ['name']

    def __str__(self):
        return self.name

"""Модель ТМЦ на складе"""
class WarehouseTMC(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, default=Decimal('0.00'))
    min_quantity = models.DecimalField('Минимальное количество', max_digits=10, decimal_places=2, 
                                     default=Decimal('0.00'))
    max_quantity = models.DecimalField('Максимальное количество', max_digits=10, decimal_places=2, 
                                     default=Decimal('0.00'))
    average_price = models.DecimalField('Средняя цена', max_digits=10, decimal_places=2, 
                                      default=Decimal('0.00'))
    last_updated = models.DateTimeField('Последнее обновление', auto_now=True)

    class Meta:
        verbose_name = 'ТМЦ на складе'
        verbose_name_plural = 'ТМЦ на складах'
        ordering = ['warehouse', 'tmc']
        unique_together = ['warehouse', 'tmc']

    def __str__(self):
        return f"{self.warehouse.name} - {self.tmc.name} ({self.quantity})"