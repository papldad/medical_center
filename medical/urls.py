from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('services/', views.services_list, name='services_list'),

    path('about/', views.about_view, name='about'),
    path('privacy/', views.privacy_view, name='privacy'),
    path('news/', views.news_list_view, name='news_list'),
    path('news/<int:pk>/', views.news_detail_view, name='news_detail'),
    path('faq/', views.faq_view, name='faq'),
    path('contacts/', views.contacts_view, name='contacts'),
    path('vacancies/', views.vacancies_view, name='vacancies'),
    path('reviews/', views.reviews_view, name='reviews'),
    path('reviews/add/', views.review_create_view, name='review_create'),
    path('promos/', views.promos_view, name='promos'),
    path('html-demo/', views.html_demo_view, name='html_demo'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('statistics/', views.statistics_view, name='statistics'),

    # Clients CRUD
    path('clients/', views.client_list, name='client_list'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:pk>/update/', views.client_update, name='client_update'),
    path('clients/<int:pk>/delete/', views.client_delete, name='client_delete'),

    # Doctors CRUD
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/create/', views.doctor_create, name='doctor_create'),

    # Doctor personal dashboard
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),

    # External API
    path('api-data/', views.external_api_data, name='external_api_data'),

    path('banner-settings/', views.banner_settings_update, name='banner_settings'),
    path('js-demo/', views.js_demo_view, name='js_demo'),
]