from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home, name='home'),
    path('patient-reviews/', views.patient_reviews, name='patient-reviews'),
    path('about', views.about, name='about'),
    path('contact', views.contact, name='contact'),
    path('department/', views.department, name='department'),
    # Authentication
    path('login', views.login, name='login'),
    path('signup', views.signup, name='signup'),

    # Admin Section
    path('admin_dashboard', views.admin_dashboard, name='admin_dashboard'),
    path('admin_feedback', views.admin_feedback, name='admin_feedback'),
    path('admin_logout', views.admin_logout, name='admin_logout'),
    path('admin_reports', views.admin_reports, name='admin_reports'),
    path('approve-user/<int:profile_id>/', views.approve_user, name='approve_user'),

    # Management
    path('manage-patients/', views.manage_patients, name='manage_patients'),
    path('edit-patient/<int:patient_id>/', views.edit_patient, name='edit_patient'),
    path('delete-patient/<int:patient_id>/', views.delete_patient, name='delete_patient'),
    
    path('manage-doctors/', views.manage_doctors, name='manage_doctors'),
    path('edit-doctor/<int:doctor_id>/', views.edit_doctor, name='edit_doctor'),
    path('delete-doctor/<int:doctor_id>/', views.delete_doctor, name='delete_doctor'),  # 👈 Must be here!

    # path('manage_appointments', views.manage_appointments, name='manage-appointments'),
    path('appointments/', views.manage_appointments, name='manage_appointments'),

    path('appointments/delete/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),
    path('appointments/edit/<int:appointment_id>/', views.edit_appointment, name='edit_appointment'),
         
    # Patient Section
    path('patient_dashboard', views.patient_dashboard, name='patient_dashboard'),
    path('appointment-booking/', views.appointment_booking, name='appointment-booking'),
    # path('book_appointment', views.book_appointment, name='book_appointment'),
    path('my-appointments/', views.my_appointments, name='my-appointments'),
    path('cancel_appointment/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('medical_history', views.medical_history, name='medical-history'),
    path('settings_and_logout', views.settings_and_logout, name='settings-and-logout'),
    path('patient_home', views.patient_home, name='patient_home'),
    path('view-doctors/', views.view_doctors, name='view-doctors'),

    # Doctor Section
    path('doctor-home', views.doctor_home, name='doctor_home'),
    # path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),  
    # path("dashboard/", views.doctor_dashboard, name="doctor-dashboard"), 
    path('doctor-logout', views.doctor_logout, name='doctor-logout'),

    # Appointment management URLs
    # path('appointments/add/', views.add_appointment, name='add_appointment'),

    path('appointments/edit/<int:id>/', views.edit_appointment, name='edit_appointment'),
    path('appointments/delete/<int:id>/', views.delete_appointment, name='delete_appointment'),
    # path('dashboard/messages/', views.view_messages, name='view_messages'),
    path('messages/', views.view_messages, name='view_messages'),
    
]
