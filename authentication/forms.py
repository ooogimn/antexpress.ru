from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from .models import User, UserProfile, VerificationCode


class CustomUserCreationForm(UserCreationForm):
    """Форма создания пользователя с расширенными полями"""
    
    # Основные поля
    first_name = forms.CharField(
        label='Имя',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите имя'})
    )
    last_name = forms.CharField(
        label='Фамилия',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите фамилию'})
    )
    middle_name = forms.CharField(
        label='Отчество',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите отчество'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@email.com'})
    )
    
    # Способы аутентификации
    phone = forms.CharField(
        label='Телефон',
        max_length=20,
        required=False,
        validators=[
            RegexValidator(regex=r'^\+7\d{10}$', message='Телефон должен быть в формате +7XXXXXXXXXX')
        ],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7XXXXXXXXXX'})
    )
    telegram_id = forms.IntegerField(
        label='ID в Telegram',
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Введите ваш Telegram ID'})
    )
    yandex_email = forms.EmailField(
        label='Яндекс почта',
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@yandex.ru'})
    )
    
    # Дополнительная информация
    position = forms.CharField(
        label='Должность',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите должность'})
    )
    department = forms.CharField(
        label='Подразделение',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите подразделение'})
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'middle_name', 'email', 
                 'phone', 'telegram_id', 'yandex_email', 'position', 'department', 
                 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Введите логин'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Введите пароль'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Подтвердите пароль'})
    
    def clean(self):
        cleaned_data = super().clean()
        phone = cleaned_data.get('phone')
        telegram_id = cleaned_data.get('telegram_id')
        yandex_email = cleaned_data.get('yandex_email')
        
        # Проверяем, что указан хотя бы один способ аутентификации
        if not any([phone, telegram_id, yandex_email]):
            raise forms.ValidationError(
                'Необходимо указать хотя бы один способ аутентификации (телефон, Telegram ID или Яндекс почту)'
            )
        
        return cleaned_data


class PhoneLoginForm(forms.Form):
    """Форма входа по телефону"""
    phone = forms.CharField(
        label='Телефон',
        max_length=20,
        validators=[
            RegexValidator(regex=r'^\+7\d{10}$', message='Телефон должен быть в формате +7XXXXXXXXXX')
        ],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7XXXXXXXXXX'})
    )
    verification_code = forms.CharField(
        label='Код подтверждения',
        max_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите код из SMS'})
    )
    
    def clean_phone(self):
        phone = self.cleaned_data['phone']
        try:
            user = User.objects.get(phone=phone, is_phone_verified=True)
            return phone
        except User.DoesNotExist:
            raise forms.ValidationError('Пользователь с таким телефоном не найден или телефон не подтвержден')


class TelegramLoginForm(forms.Form):
    """Форма входа через Telegram"""
    telegram_id = forms.IntegerField(
        label='Telegram ID',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Введите ваш Telegram ID'})
    )
    
    def clean_telegram_id(self):
        telegram_id = self.cleaned_data['telegram_id']
        try:
            user = User.objects.get(telegram_id=telegram_id, is_telegram_verified=True)
            return telegram_id
        except User.DoesNotExist:
            raise forms.ValidationError('Пользователь с таким Telegram ID не найден или не подтвержден')


class YandexLoginForm(forms.Form):
    """Форма входа через Яндекс"""
    yandex_email = forms.EmailField(
        label='Яндекс почта',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@yandex.ru'})
    )
    verification_code = forms.CharField(
        label='Код подтверждения',
        max_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите код из письма'})
    )
    
    def clean_yandex_email(self):
        yandex_email = self.cleaned_data['yandex_email']
        try:
            user = User.objects.get(yandex_email=yandex_email, is_yandex_verified=True)
            return yandex_email
        except User.DoesNotExist:
            raise forms.ValidationError('Пользователь с такой Яндекс почтой не найден или не подтвержден')


class CustomAuthenticationForm(AuthenticationForm):
    """Кастомная форма аутентификации"""
    
    username = forms.CharField(
        label='Логин или Email',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин или email'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )
    
    def clean_username(self):
        username = self.cleaned_data['username']
        # Проверяем, может ли это быть email
        if '@' in username:
            try:
                user = User.objects.get(email=username)
                return user.username
            except User.DoesNotExist:
                raise forms.ValidationError('Пользователь с таким email не найден')
        return username


class VerificationCodeForm(forms.Form):
    """Форма для ввода кода верификации"""
    code = forms.CharField(
        label='Код подтверждения',
        max_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите код'})
    )
    
    def __init__(self, *args, **kwargs):
        self.verification_type = kwargs.pop('verification_type', None)
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
    
    def clean_code(self):
        code = self.cleaned_data['code']
        if self.user and self.verification_type:
            try:
                verification = VerificationCode.objects.get(
                    user=self.user,
                    verification_type=self.verification_type,
                    code=code,
                    is_used=False,
                    is_expired=False
                )
                return code
            except VerificationCode.DoesNotExist:
                raise forms.ValidationError('Неверный код подтверждения или код истек')
        return code


class UserProfileForm(forms.ModelForm):
    """Форма профиля пользователя"""
    
    class Meta:
        model = UserProfile
        fields = ['role', 'email_notifications', 'telegram_notifications', 'sms_notifications', 
                 'theme', 'language', 'avatar', 'bio']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-control'}),
            'theme': forms.Select(attrs={'class': 'form-control'}),
            'language': forms.Select(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PasswordChangeForm(forms.Form):
    """Форма смены пароля"""
    current_password = forms.CharField(
        label='Текущий пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите текущий пароль'})
    )
    new_password1 = forms.CharField(
        label='Новый пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите новый пароль'})
    )
    new_password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Подтвердите новый пароль'})
    )
    
    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
    
    def clean_current_password(self):
        current_password = self.cleaned_data['current_password']
        if not self.user.check_password(current_password):
            raise forms.ValidationError('Неверный текущий пароль')
        return current_password
    
    def clean_new_password2(self):
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError('Пароли не совпадают')
        return password2
    
    def save(self, commit=True):
        self.user.set_password(self.cleaned_data['new_password1'])
        if commit:
            self.user.save()
        return self.user


class AuthMethodForm(forms.Form):
    """Форма выбора способа аутентификации"""
    AUTH_CHOICES = [
        ('username', 'Логин и пароль'),
        ('phone', 'Телефон'),
        ('telegram', 'Telegram'),
        ('yandex', 'Яндекс'),
    ]
    
    auth_method = forms.ChoiceField(
        label='Способ входа',
        choices=AUTH_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    ) 