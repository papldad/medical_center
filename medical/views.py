from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Sum, Avg, F
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from datetime import timezone as dt_timezone
import calendar
import statistics
import requests
import json
from .models import (Client, Doctor, Service, Sale, AppointmentSchedule, PlannedVisit, 
                     Department, DoctorCategory, Diagnosis, ClientCard, Article, FaqItem, ContactEmployee, Vacancy, Review, PromoCode, Partner, BannerSettings)
from .forms import ClientForm, DoctorForm, ServiceForm, SaleForm, AppointmentForm



# Проверки ролей
def is_superuser(user):
    return user.is_superuser

def is_doctor(user):
    return hasattr(user, 'doctor_profile')

# Аутентификация
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('services_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('services_list')

# Каталог услуг (для всех)
def services_list(request):
    services = Service.objects.select_related('department').all()
    
    # Фильтрация
    category = request.GET.get('category')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    search = request.GET.get('search')
    
    if category:
        services = services.filter(department_id=category)
    if min_price:
        services = services.filter(price__gte=min_price)
    if max_price:
        services = services.filter(price__lte=max_price)
    if search:
        services = services.filter(name__icontains=search)
    
    # Сортировка
    sort_by = request.GET.get('sort', 'name')
    services = services.order_by(sort_by)
    
    departments = Department.objects.all()
    
    return render(request, 'services/list.html', {
        'services': services,
        'departments': departments,
    })

# Dashboard (только авторизованные)
@login_required
def dashboard_view(request):
    # Статистика
    total_clients = Client.objects.count()
    total_doctors = Doctor.objects.count()
    total_services = Service.objects.count()
    total_sales = Sale.objects.count()
    
    # Последние посещения
    recent_visits = PlannedVisit.objects.select_related('client', 'doctor', 'service')\
        .order_by('-visit_date')[:10]
    
    # Ближайшие записи
    upcoming_appointments = AppointmentSchedule.objects.filter(
        is_booked=False, 
        date__gte=timezone.now().date()
    ).select_related('doctor').order_by('date', 'start_time')[:5]
    
    # Статистика продаж
    sales_stats = Sale.objects.aggregate(
        total_revenue=Sum('services__price'),
        avg_sale=Avg('services__price')
    )
    
    # Популярные услуги
    popular_services = Service.objects.annotate(
        sales_count=Count('sales')
    ).order_by('-sales_count')[:5]
    
    # Доходы по отделениям
    dept_revenue = Department.objects.annotate(
        revenue=Sum('services__sales__services__price')
    ).order_by('-revenue')[:5]
    
    context = {
        'total_clients': total_clients,
        'total_doctors': total_doctors,
        'total_services': total_services,
        'total_sales': total_sales,
        'recent_visits': recent_visits,
        'upcoming_appointments': upcoming_appointments,
        'total_revenue': sales_stats.get('total_revenue') or 0,
        'avg_sale': sales_stats.get('avg_sale') or 0,
        'popular_services': popular_services,
        'dept_revenue': dept_revenue,
    }
    
    if request.user.is_superuser:
        return render(request, 'dashboard_admin.html', context)
    else:
        # Для врачей - свой dashboard
        return render(request, 'dashboard_doctor.html', context)

# Статистика (только суперпользователь)
@user_passes_test(is_superuser)
def statistics_view(request):
    # Клиенты в алфавитном порядке
    clients_alpha = Client.objects.order_by('last_name', 'first_name')
    
    # Общая сумма продаж
    total_sales_sum = Sale.objects.aggregate(total=Sum('services__price'))['total'] or 0
    
    # Статистика по продажам (среднее, медиана)
    sales_prices = [sale.services.aggregate(total=Sum('price'))['total'] or 0 
                    for sale in Sale.objects.all()]
    
    sales_stats = {}
    if sales_prices:
        sales_stats = {
            'mean': round(statistics.mean(sales_prices), 2),
            'median': round(statistics.median(sales_prices), 2),
            'mode': statistics.mode(sales_prices) if len(sales_prices) > 1 else sales_prices[0] if sales_prices else 0
        }
    
    # 4. Статистика по возрасту клиентов
    from datetime import date
    ages = [(date.today() - client.birth_date).days // 365 for client in Client.objects.all()]
    
    age_stats = {}
    if ages:
        age_stats = {
            'mean': round(statistics.mean(ages), 1),
            'median': statistics.median(ages),
        }
    
    # 5. Популярность услуг по категориям
    service_popularity = Department.objects.annotate(
        service_count=Count('services'),
        total_sales=Count('services__sales')
    ).order_by('-total_sales')
    
    # 6. Доходность по категориям
    service_profitability = Department.objects.annotate(
        total_revenue=Sum('services__sales__services__price')
    ).order_by('-total_revenue')
    
    # 7. Текущая дата и время
    now = timezone.now()
    user_timezone = timezone.get_current_timezone()
    utc_time = now.astimezone(dt_timezone.utc)
    
    # 8. Календарь
    cal = calendar.HTMLCalendar().formatmonth(now.year, now.month)
    
    context = {
        'clients_alpha': clients_alpha,
        'total_sales_sum': total_sales_sum,
        'sales_stats': sales_stats,
        'age_stats': age_stats,
        'service_popularity': service_popularity,
        'service_profitability': service_profitability,
        'now': now,
        'user_timezone': user_timezone,
        'utc_time': utc_time,
        'calendar': cal,
    }
    
    return render(request, 'statistics.html', context)

# CRUD для клиентов (суперпользователь)
@user_passes_test(is_superuser)
def client_list(request):
    clients = Client.objects.all()
    
    # Поиск
    search = request.GET.get('search')
    if search:
        clients = clients.filter(last_name__icontains=search) | \
                  clients.filter(first_name__icontains=search) | \
                  clients.filter(phone__icontains=search)
    
    # Сортировка
    sort_by = request.GET.get('sort', 'last_name')
    clients = clients.order_by(sort_by)
    
    return render(request, 'clients/list.html', {'clients': clients})

@user_passes_test(is_superuser)
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Клиент успешно создан!')
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'clients/form.html', {'form': form, 'title': 'Добавить клиента'})

@user_passes_test(is_superuser)
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Клиент успешно обновлён!')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'clients/form.html', {'form': form, 'title': 'Редактировать клиента'})

@user_passes_test(is_superuser)
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Клиент удалён!')
        return redirect('client_list')
    return render(request, 'clients/confirm_delete.html', {'client': client})

# CRUD для врачей (суперпользователь)
@user_passes_test(is_superuser)
def doctor_list(request):
    doctors = Doctor.objects.select_related('department', 'category').all()
    return render(request, 'doctors/list.html', {'doctors': doctors})

@user_passes_test(is_superuser)
def doctor_create(request):
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Врач успешно создан!')
            return redirect('doctor_list')
    else:
        form = DoctorForm()
    return render(request, 'doctors/form.html', {'form': form, 'title': 'Добавить врача'})

# Личный кабинет врача
@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.filter(last_name=request.user.last_name).first()
    
    if not doctor:
        messages.error(request, 'Профиль врача не найден.')
        return redirect('dashboard')
    
    # Расписание врача
    schedule = AppointmentSchedule.objects.filter(doctor=doctor)\
        .filter(date__gte=timezone.now().date())\
        .order_by('date', 'start_time')
    
    # Записавшиеся клиенты
    visits = PlannedVisit.objects.filter(doctor=doctor)\
        .select_related('client', 'service')\
        .order_by('visit_date')
    
    # Итоговая стоимость услуг
    total_revenue = visits.aggregate(total=Sum('service__price'))['total'] or 0
    
    return render(request, 'doctor/dashboard.html', {
        'doctor': doctor,
        'schedule': schedule,
        'visits': visits,
        'total_revenue': total_revenue,
    })

# API интеграция
def external_api_data(request):
    try:
        response = requests.get('https://www.nbrb.by/api/exrates/rates?periodicity=0')
        exchange_rates = response.json()[:5]
    except:
        exchange_rates = []
    
    try:
        response = requests.get('https://api.open-meteo.com/v1/forecast?latitude=53.9&longitude=27.56&current_weather=true')
        weather = response.json()
    except:
        weather = {}
    
    return render(request, 'api_data.html', {
        'exchange_rates': exchange_rates,
        'weather': weather,
    })

def about_view(request):
    return render(request, 'about.html')

def privacy_view(request):
    return render(request, 'privacy.html')

def news_list_view(request):
    articles = Article.objects.all()
    return render(request, 'news_list.html', {'articles': articles})

def news_detail_view(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'news_detail.html', {'article': article})

def faq_view(request):
    items = FaqItem.objects.all()
    return render(request, 'faq.html', {'items': items})

def contacts_view(request):
    employees = ContactEmployee.objects.all()
    return render(request, 'contacts.html', {'employees': employees})

def vacancies_view(request):
    vacancies = Vacancy.objects.all()
    return render(request, 'vacancies.html', {'vacancies': vacancies})

def reviews_view(request):
    reviews = Review.objects.select_related('user').all()
    return render(request, 'reviews.html', {'reviews': reviews})

@login_required
def review_create_view(request):
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        rating = request.POST.get('rating', '')
        if len(text) >= 10 and rating in ('1', '2', '3', '4', '5'):
            Review.objects.create(user=request.user, text=text, rating=int(rating))
            messages.success(request, 'Спасибо! Отзыв сохранён.')
        else:
            messages.error(request, 'Заполните текст (мин. 10 символов) и выберите оценку.')
    return redirect('reviews')

def html_demo_view(request):
    return render(request, 'html_demo.html')

def home_view(request):
    services = Service.objects.select_related('department').order_by('?')[:6]
    latest_article = Article.objects.order_by('-published_date').first()
    partners = Partner.objects.all()
    banner_settings = BannerSettings.objects.first()
    if not banner_settings:
        banner_settings = BannerSettings.objects.create()
    return render(request, 'home.html', {
        'services': services,
        'latest_article': latest_article,
        'partners': partners,
        'banner_interval': banner_settings.interval,
    })

@user_passes_test(is_superuser)
def banner_settings_update(request):
    if request.method == 'POST':
        obj = BannerSettings.objects.first()
        if not obj:
            obj = BannerSettings()
        value = request.POST.get('interval')
        if value and value.isdigit():
            obj.interval = int(value)
            obj.save()
            messages.success(request, 'Интервал сохранён.')
    return redirect('home')

def promos_view(request):
    active = PromoCode.objects.filter(is_active=True)
    archived = PromoCode.objects.filter(is_active=False)
    services = Service.objects.all()
    promos_json = json.dumps({p.code: float(p.discount_percent) for p in active})
    return render(request, 'promos.html', {
        'active': active,
        'archived': archived,
        'services': services,
        'promos_json': promos_json,
    })

def js_demo_view(request):
    return render(request, 'js_demo.html')