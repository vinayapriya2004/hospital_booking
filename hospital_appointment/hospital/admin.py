# from django.contrib import admin
# from django.contrib.auth.models import User
# from django.contrib import admin
# from .models import (
#     DoctorProfile,
#     PatientProfile,
#     AdminProfile,
#     DoctorExperience,
#     DoctorCertificate,
#     DoctorAvailability,
#     Appointment,
#     MedicalHistory,
#     MedicalReport,
#     Prescription,
#     DoctorNote
# )



# # Optional: Customize the admin display
# class DoctorProfileAdmin(admin.ModelAdmin):
#     list_display = ('user', 'specialization', 'phone', 'approved')

# class PatientProfileAdmin(admin.ModelAdmin):
#     list_display = ('user', 'phone')

# class AdminProfileAdmin(admin.ModelAdmin):
#     list_display = ('user', 'phone' , 'approved')
# class AppointmentAdmin(admin.ModelAdmin):
#     list_display = ('doctor', 'patient', 'appointment_date', 'appointment_time')  # update as needed


# @admin.register(DoctorExperience)
# class DoctorExperienceAdmin(admin.ModelAdmin):
#     list_display = ['doctor', 'title', 'hospital', 'start_year', 'end_year']

# @admin.register(DoctorCertificate)
# class DoctorCertificateAdmin(admin.ModelAdmin):
#     list_display = ['doctor', 'name', 'file']

# @admin.register(DoctorAvailability)
# class DoctorAvailabilityAdmin(admin.ModelAdmin):
#     list_display = ['doctor', 'day', 'start_time', 'end_time']


# @admin.register(MedicalHistory)
# class MedicalHistoryAdmin(admin.ModelAdmin):
#     list_display = ['patient', 'description', 'diagnosed_on']

# @admin.register(MedicalReport)
# class MedicalReportAdmin(admin.ModelAdmin):
#     list_display = ['patient', 'title', 'report_date']

# @admin.register(Prescription)
# class PrescriptionAdmin(admin.ModelAdmin):
#     list_display = ['patient', 'medicine_name', 'dosage', 'frequency']

# @admin.register(DoctorNote)
# class DoctorNoteAdmin(admin.ModelAdmin):
#     list_display = ['doctor', 'patient', 'created_at']  # ✅ Fixed line

# # Register the models
# admin.site.register(DoctorProfile, DoctorProfileAdmin)
# admin.site.register(PatientProfile, PatientProfileAdmin)
# admin.site.register(AdminProfile, AdminProfileAdmin)

# # Doctor Info
# admin.site.register(DoctorExperience)
# admin.site.register(DoctorCertificate)
# admin.site.register(DoctorAvailability)

# admin.site.register(Appointment)

# # -------- Medical Records Section --------
# @admin.register(MedicalHistory)
# class MedicalHistoryAdmin(admin.ModelAdmin):
#     list_display = ('patient', 'description', 'diagnosed_on')

# @admin.register(MedicalReport)
# class MedicalReportAdmin(admin.ModelAdmin):
#     list_display = ('patient', 'title', 'report_date')

# @admin.register(Prescription)
# class PrescriptionAdmin(admin.ModelAdmin):
#     list_display = ('patient', 'medicine_name', 'dosage', 'frequency')

# @admin.register(DoctorNote)
# class DoctorNoteAdmin(admin.ModelAdmin):
#     list_display = ('patient', 'note', 'created_at')
from django.contrib import admin
from .models import (
    DoctorProfile,
    Feedback,
    PatientProfile,
    AdminProfile,
    DoctorExperience,
    DoctorCertificate,
    DoctorAvailability,
    Appointment,
    MedicalHistory,
    MedicalReport,
    Prescription,
    DoctorNote
)
from .models import ContactMessage
# Optional Utility: Show Doctor's Full Name in list_display
def get_doctor_full_name(obj):
    try:
        return obj.doctor.user.get_full_name() or obj.doctor.user.username
    except:
        return "-"
get_doctor_full_name.short_description = 'Doctor Name'


# ========== Admin Classes ==========

class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'phone', 'approved')

class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone')

class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'approved')

class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'patient', 'date', 'time', 'status')

class DoctorExperienceAdmin(admin.ModelAdmin):
    list_display = [get_doctor_full_name, 'title', 'hospital', 'start_year', 'end_year']

class DoctorCertificateAdmin(admin.ModelAdmin):
    list_display = [get_doctor_full_name, 'name', 'file']

class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = [get_doctor_full_name, 'day', 'start_time', 'end_time']

class MedicalHistoryAdmin(admin.ModelAdmin):
    list_display = ['patient', 'description', 'diagnosed_on']

class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ['patient', 'title', 'report_date']

class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['patient', 'medicine_name', 'dosage', 'frequency', 'prescribed_on']

class DoctorNoteAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'patient', 'note']

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'patient', 'rating', 'date_submitted')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')


# ========== Model Registrations ==========

admin.site.register(DoctorProfile, DoctorProfileAdmin)
admin.site.register(PatientProfile, PatientProfileAdmin)
admin.site.register(AdminProfile, AdminProfileAdmin)
admin.site.register(Appointment, AppointmentAdmin)

admin.site.register(DoctorExperience, DoctorExperienceAdmin)
admin.site.register(DoctorCertificate, DoctorCertificateAdmin)
admin.site.register(DoctorAvailability, DoctorAvailabilityAdmin)

admin.site.register(MedicalHistory, MedicalHistoryAdmin)
admin.site.register(MedicalReport, MedicalReportAdmin)
admin.site.register(Prescription, PrescriptionAdmin)
admin.site.register(DoctorNote, DoctorNoteAdmin)
