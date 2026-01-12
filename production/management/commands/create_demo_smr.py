from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from production.models import СМР, Section, Subsection, WorkType, WorkSubtype, Work, WorkMaterial
from decimal import Decimal
from datetime import date, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Создает демонстрационные данные для новой структуры СМР'

    def handle(self, *args, **options):
        self.stdout.write('Создание демонстрационных данных СМР...')

        # Получаем или создаем пользователя
        user, created = User.objects.get_or_create(
            username='demo_manager',
            defaults={
                'first_name': 'Демо',
                'last_name': 'Менеджер',
                'email': 'demo@example.com'
            }
        )

        # Создаем СМР
        smr = СМР.objects.create(
            name='Строительство жилого дома',
            description='Демонстрационный проект строительства 3-этажного жилого дома',
            address='г. Москва, ул. Примерная, д. 1',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=365),
            status='planning',
            manager=user,
            planned_cost=Decimal('15000000.00')
        )
        self.stdout.write(f'Создан СМР: {smr.name}')

        # Создаем разделы
        sections_data = [
            ('Подготовительные работы', 'Геодезические работы, подготовка территории'),
            ('Земляные работы', 'Разработка грунта, планировка'),
            ('Фундаменты', 'Устройство фундаментов и подвалов'),
            ('Стены и перегородки', 'Возведение несущих и ненесущих конструкций'),
            ('Перекрытия', 'Устройство междуэтажных перекрытий'),
            ('Кровля', 'Устройство кровельных конструкций'),
            ('Отделочные работы', 'Внутренняя и наружная отделка'),
        ]

        sections = []
        for order, (name, description) in enumerate(sections_data, 1):
            section = Section.objects.create(
                project=smr,
                name=name,
                description=description,
                order=order
            )
            sections.append(section)
            self.stdout.write(f'  Создан раздел: {section.name}')

        # Создаем подразделы для раздела "Фундаменты"
        foundation_section = sections[2]  # Фундаменты
        subsections_data = [
            ('Ленточные фундаменты', 'Монолитные ленточные фундаменты'),
            ('Плитные фундаменты', 'Монолитные плитные фундаменты'),
            ('Гидроизоляция фундаментов', 'Устройство гидроизоляции'),
        ]

        subsections = []
        for order, (name, description) in enumerate(subsections_data, 1):
            subsection = Subsection.objects.create(
                section=foundation_section,
                name=name,
                description=description,
                order=order
            )
            subsections.append(subsection)
            self.stdout.write(f'    Создан подраздел: {subsection.name}')

        # Создаем виды работ для подраздела "Ленточные фундаменты"
        ribbon_foundation = subsections[0]
        work_types_data = [
            ('Разработка грунта под фундамент', 'Ручная и механизированная разработка', 'м3'),
            ('Устройство опалубки', 'Сборка и установка опалубки', 'м2'),
            ('Армирование', 'Вязка и установка арматуры', 'т'),
            ('Бетонирование', 'Укладка и уплотнение бетона', 'м3'),
        ]

        work_types = []
        for order, (name, description, unit) in enumerate(work_types_data, 1):
            work_type = WorkType.objects.create(
                subsection=ribbon_foundation,
                name=name,
                description=description,
                unit=unit,
                order=order,
                axis_from='А-1',
                axis_to='Г-6',
                elevation=Decimal('-1.200')
            )
            work_types.append(work_type)
            self.stdout.write(f'      Создан вид работ: {work_type.name}')

        # Создаем подвиды работ для "Разработка грунта под фундамент"
        excavation_work_type = work_types[0]
        subwork_types_data = [
            ('Ручная разработка грунта', 'Разработка грунта вручную', 'м3'),
            ('Механизированная разработка', 'Разработка экскаватором', 'м3'),
        ]

        subwork_types = []
        for order, (name, description, unit) in enumerate(subwork_types_data, 1):
            subwork_type = WorkSubtype.objects.create(
                work_type=excavation_work_type,
                name=name,
                description=description,
                unit=unit,
                order=order
            )
            subwork_types.append(subwork_type)
            self.stdout.write(f'        Создан подвид работ: {subwork_type.name}')

        # Создаем работы для подвида "Ручная разработка грунта"
        manual_excavation = subwork_types[0]
        works_data = [
            ('Разработка грунта I группы', 'Разработка песчаного грунта', Decimal('50.0'), 'м3'),
            ('Разработка грунта II группы', 'Разработка суглинка', Decimal('30.0'), 'м3'),
        ]

        for name, description, quantity, unit in works_data:
            work = Work.objects.create(
                work_subtype=manual_excavation,
                name=name,
                description=description,
                quantity=quantity,
                unit=unit,
                cost_price_with_vat=Decimal('1200.00'),
                actual_price_with_vat=Decimal('1150.00'),
                calculated_price_with_vat=Decimal('1300.00'),
                client_price_with_vat=Decimal('1500.00'),
                cost_price_without_vat=Decimal('1000.00'),
                actual_price_without_vat=Decimal('958.33'),
                calculated_price_without_vat=Decimal('1083.33'),
                client_price_without_vat=Decimal('1250.00'),
            )
            self.stdout.write(f'          Создана работа: {work.name}')

        # Создаем материалы для подвида
        materials_data = [
            ('Песок для подсыпки', 'Песок средний для подготовки основания', Decimal('15.0'), 'м3'),
            ('Щебень фракция 20-40', 'Щебень для дренажного слоя', Decimal('10.0'), 'м3'),
        ]

        for name, description, quantity, unit in materials_data:
            material = WorkMaterial.objects.create(
                work_subtype=manual_excavation,
                name=name,
                description=description,
                quantity=quantity,
                unit=unit,
                cost_price_with_vat=Decimal('2500.00'),
                actual_price_with_vat=Decimal('2400.00'),
                calculated_price_with_vat=Decimal('2600.00'),
                client_price_with_vat=Decimal('3000.00'),
                cost_price_without_vat=Decimal('2083.33'),
                actual_price_without_vat=Decimal('2000.00'),
                calculated_price_without_vat=Decimal('2166.67'),
                client_price_without_vat=Decimal('2500.00'),
            )
            self.stdout.write(f'          Создан материал: {material.name}')

        # Создаем работы и материалы для вида работ "Бетонирование"
        concrete_work_type = work_types[3]
        
        # Работы для бетонирования
        concrete_works_data = [
            ('Приготовление бетонной смеси', 'Приготовление бетона В25', Decimal('120.0'), 'м3'),
            ('Подача бетонной смеси', 'Подача автобетононасосом', Decimal('120.0'), 'м3'),
            ('Укладка и уплотнение бетона', 'Укладка с вибрированием', Decimal('120.0'), 'м3'),
        ]

        for name, description, quantity, unit in concrete_works_data:
            work = Work.objects.create(
                work_type=concrete_work_type,
                name=name,
                description=description,
                quantity=quantity,
                unit=unit,
                cost_price_with_vat=Decimal('4500.00'),
                actual_price_with_vat=Decimal('4200.00'),
                calculated_price_with_vat=Decimal('4800.00'),
                client_price_with_vat=Decimal('5500.00'),
                cost_price_without_vat=Decimal('3750.00'),
                actual_price_without_vat=Decimal('3500.00'),
                calculated_price_without_vat=Decimal('4000.00'),
                client_price_without_vat=Decimal('4583.33'),
            )
            self.stdout.write(f'        Создана работа: {work.name}')

        # Материалы для бетонирования
        concrete_materials_data = [
            ('Цемент М500', 'Портландцемент М500 Д0', Decimal('25.0'), 'т'),
            ('Песок бетонный', 'Песок для бетона ГОСТ', Decimal('45.0'), 'м3'),
            ('Щебень фракция 5-20', 'Гранитный щебень', Decimal('70.0'), 'м3'),
            ('Арматура А500С', 'Рифленая арматура', Decimal('8.5'), 'т'),
        ]

        for name, description, quantity, unit in concrete_materials_data:
            material = WorkMaterial.objects.create(
                work_type=concrete_work_type,
                name=name,
                description=description,
                quantity=quantity,
                unit=unit,
                cost_price_with_vat=Decimal('15000.00'),
                actual_price_with_vat=Decimal('14500.00'),
                calculated_price_with_vat=Decimal('15500.00'),
                client_price_with_vat=Decimal('18000.00'),
                cost_price_without_vat=Decimal('12500.00'),
                actual_price_without_vat=Decimal('12083.33'),
                calculated_price_without_vat=Decimal('12916.67'),
                client_price_without_vat=Decimal('15000.00'),
            )
            self.stdout.write(f'        Создан материал: {material.name}')

        # Проверяем расчет стоимостей
        self.stdout.write('\n--- Расчет стоимостей ---')
        
        # Стоимость подвида работ
        manual_costs = manual_excavation.get_all_costs()
        self.stdout.write(f'Подвид "Ручная разработка грунта":')
        self.stdout.write(f'  Себестоимость: {manual_costs["cost_price"]:,.2f} руб.')
        self.stdout.write(f'  Клиентская: {manual_costs["client_price"]:,.2f} руб.')

        # Стоимость вида работ
        excavation_costs = excavation_work_type.get_all_costs()
        self.stdout.write(f'Вид работ "Разработка грунта под фундамент":')
        self.stdout.write(f'  Себестоимость: {excavation_costs["cost_price"]:,.2f} руб.')
        self.stdout.write(f'  Клиентская: {excavation_costs["client_price"]:,.2f} руб.')

        # Стоимость подраздела
        ribbon_costs = ribbon_foundation.get_all_costs()
        self.stdout.write(f'Подраздел "Ленточные фундаменты":')
        self.stdout.write(f'  Себестоимость: {ribbon_costs["cost_price"]:,.2f} руб.')
        self.stdout.write(f'  Клиентская: {ribbon_costs["client_price"]:,.2f} руб.')

        # Стоимость раздела
        foundation_costs = foundation_section.get_all_costs()
        self.stdout.write(f'Раздел "Фундаменты":')
        self.stdout.write(f'  Себестоимость: {foundation_costs["cost_price"]:,.2f} руб.')
        self.stdout.write(f'  Клиентская: {foundation_costs["client_price"]:,.2f} руб.')

        # Общая стоимость СМР
        smr_costs = smr.get_all_costs()
        self.stdout.write(f'Общая стоимость СМР "{smr.name}":')
        self.stdout.write(f'  Себестоимость: {smr_costs["cost_price"]:,.2f} руб.')
        self.stdout.write(f'  Факт: {smr_costs["actual_price"]:,.2f} руб.')
        self.stdout.write(f'  Расчётная: {smr_costs["calculated_price"]:,.2f} руб.')
        self.stdout.write(f'  Клиентская: {smr_costs["client_price"]:,.2f} руб.')

        self.stdout.write(self.style.SUCCESS('\nДемонстрационные данные успешно созданы!'))
        self.stdout.write(self.style.SUCCESS('Перейдите в админ-панель для просмотра структуры СМР.')) 