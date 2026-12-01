from django.contrib import admin
from .models import (
    Department, DoctorCategory, DoctorSpecialization, Diagnosis, Service, 
    Doctor, Client, ClientCard, ClientDiagnosis, Sale, AppointmentSchedule, PlannedVisit,
    Article, FaqItem, ContactEmployee, Vacancy, Review, PromoCode, Partner, BannerSettings
)


# Регистрация новых моделей:
admin.site.register(Article)
admin.site.register(FaqItem)
admin.site.register(ContactEmployee)
admin.site.register(Vacancy)
admin.site.register(Review)
admin.site.register(PromoCode)
admin.site.register(Partner)
admin.site.register(BannerSettings)