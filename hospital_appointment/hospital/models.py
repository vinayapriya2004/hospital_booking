
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    specialization = models.CharField(max_length=100)
    approved = models.BooleanField(default=False)
    bio = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True) 

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, null=True, blank=True)
    age = models.PositiveIntegerField(default=0)
    # age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=(('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')))
    # address = models.TextField()

    def __str__(self):
        return self.user.get_full_name() or self.user.username



class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    approved = models.BooleanField(default=False)

class DoctorExperience(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    hospital = models.CharField(max_length=100)
    start_year = models.IntegerField()
    end_year = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} at {self.hospital}"
    
class DoctorCertificate(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    file = models.FileField(upload_to='certificates/')

    def __str__(self):
        return self.name   
    
class DoctorAvailability(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    day = models.CharField(max_length=20)
    start_time = models.TimeField(null=True, blank=True)  # allow null to avoid prompt
    end_time = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.doctor.user.first_name} - {self.day}: {self.start_time} to {self.end_time}"
    


class Appointment(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)


    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    department = models.CharField(max_length=100)
    address = models.TextField(blank=True, null=True)
    

    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)

    reason = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('waiting_list', 'Waiting List'),
        ('not_available', 'Not Available')
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')


    # def __str__(self):
    #     return f"{self.name} - {self.doctor.user.get_full_name()}"
    def __str__(self):
        return f"{self.patient.user.username} with {self.doctor.user.username} on {self.date} at {self.time}"


class MedicalHistory(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    description = models.TextField(max_length=255)
    diagnosed_on = models.DateField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.description}"

    
class MedicalReport(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='reports/')
    report_date = models.DateField()

    def __str__(self):
        return f"{self.title} - {self.patient.user.get_full_name()}"

class Prescription(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    medicine_name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    prescribed_on = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine_name} - {self.patient.user.get_full_name()}"

class DoctorNote(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    doctor = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.TextField()
    date = models.DateTimeField(auto_now_add=True) 
   

    def __str__(self):
        return f"Note by Dr. {self.doctor.get_full_name()} for {self.patient.user.get_full_name()}"


class Feedback(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    rating = models.IntegerField()
    feedback_text = models.TextField()
    date_submitted = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.patient.username} for {self.doctor}"

# contact/models.py
# from django.db import models

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"
