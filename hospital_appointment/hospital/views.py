from datetime import datetime
from django.utils import timezone
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Appointment, DoctorAvailability, DoctorCertificate, DoctorProfile, PatientProfile, AdminProfile  # create these models based on role
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import update_session_auth_hash
from .models import DoctorExperience  # Make sure this model is added
from twilio.rest import Client
from django.http import HttpResponseForbidden
from .models import (
    MedicalHistory,
    MedicalReport,
    Prescription,
    DoctorNote,
    PatientProfile,  # if not already imported
)
from django.db.models import OuterRef, Subquery
from django.shortcuts import render
from .models import Appointment, Feedback, DoctorProfile
from django.db.models import Avg
from .models import ContactMessage
CUTOFF_DATE = datetime(2025, 7, 10)



def send_sms_to_patient(phone, name, date, time):
    if not phone.startswith('+'):
        phone = '+91' + phone
        print(phone)
    account_sid = 'ACe4ccf806fb37c4eb8bff67d11668c00a'  # 🔁 Replace with real Twilio SID
    auth_token = 'b31fd169e261767a11bc335bd4dd188f'    # 🔁 Replace with real Twilio token
    client = Client(account_sid, auth_token)

    message_body = f"Hello {name}, your appointment has been confirmed on {date} at {time}."
    
    message = client.messages.create(
        body=message_body,
        from_='+12513254546',  # 🔁 Your Twilio phone number
        to= phone       
        
    )



def home(request):
    return render(request, 'home.html')


def patient_reviews(request):
    return render(request, 'patient-reviews.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message_text = request.POST.get('message')

        if name and email and message_text:
            ContactMessage.objects.create(
                name=name,
                email=email,
                message=message_text
            )
            messages.success(request, "Your message has been sent successfully.")
            return redirect('contact')  # Replace 'contact' with your URL name
        else:
            messages.error(request, "All fields are required.")
    
    return render(request, 'contact.html')


def department(request):
    return render(request, 'department.html')


# ================= User Signup =================

def signup(request):
    if request.method == 'POST':
        
        role = request.POST.get('role')
        name = request.POST.get('name')
        email = request.POST.get('email')
        specialization = request.POST.get('specialization')
        phone = request.POST.get('phone')
        password = request.POST.get('password')

        # Basic validation
        if not role or not name or not email or not phone or not password:
            messages.error(request, "All fields are required")
            return redirect('signup')

        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, "User already exists")
            return redirect('signup')

        # Create user
        user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
        user.save()

        # Create profile based on role
        if role == 'doctor':
            print("ji")
            DoctorProfile.objects.create(user=user, phone=phone, specialization=specialization)
        elif role == 'patient':
            PatientProfile.objects.create(user=user, phone=phone)
        elif role == 'admin':
            AdminProfile.objects.create(user=user, phone=phone)

        messages.success(request, "Registration successful. Please log in.")
        return redirect('login')

    return render(request, 'signup.html')


# ================= User Login =================

def login(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if not role or not email or not password:
            messages.error(request, "All fields are required.")
            return redirect('login')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            try:
                if role == 'doctor' and hasattr(user, 'doctorprofile'):
                    if user.doctorprofile.approved:
                        auth_login(request, user)
                        return redirect('doctor_home')
                    else:
                        messages.error(request, "Doctor not yet approved by admin.")
                elif role == 'patient' and hasattr(user, 'patientprofile'):
                    auth_login(request, user)
                    return redirect('patient_home')
                elif role == 'admin' and hasattr(user, 'adminprofile'):
                    auth_login(request, user)
                    return redirect('admin_dashboard')
                elif role == 'admin' and hasattr(user, 'adminprofile'):
                    # ✅ No approval check for admin
                    auth_login(request, user)
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, "Role mismatch or profile does not exist.")
            except Exception as e:
                messages.error(request, f"Error: {str(e)}")
        else:
            messages.error(request, "Invalid email or password.")
    return render(request, 'login.html')

# ================= Admin Views =================

def approve_user(request):
   
    return redirect('admin_dashboard')

def admin_dashboard(request):
    # Get total counts
    total_doctors = DoctorProfile.objects.count()
    total_patients = PatientProfile.objects.count()

    # Upcoming Appointments
    today = timezone.now().date()
    upcoming_appointments = Appointment.objects.filter(date__gte=today).count()

    # Recent 5 appointments (latest first)
    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-date')[:5]

    context = {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'upcoming_appointments': upcoming_appointments,
        'recent_appointments': recent_appointments
    }
    return render(request, 'admin_dashboard.html', context)


def admin_contact_messages(request):
    return render(request, 'admin-contact-messages.html')

def admin_feedback(request):
    feedbacks = Feedback.objects.select_related('doctor__user', 'patient__user').all()

    context = {
        'feedbacks': feedbacks,
    }
    return render(request, 'admin-feedback.html', context)


def admin_logout(request):
    return render(request, 'admin-logout.html')


def admin_contact_message(request):
    return render(request, 'admin_contact_message.html')



def admin_reports(request):
    total_appointments = Appointment.objects.count()
    completed_appointments = Appointment.objects.filter(status='completed').count()

    # pending feedbacks = completed appointments without feedback
    feedback_doctor_ids = Feedback.objects.values_list('doctor_id', flat=True).distinct()
    completed_appointments_with_feedback = Appointment.objects.filter(
        status='completed', doctor_id__in=feedback_doctor_ids
    ).count()
    pending_feedbacks = completed_appointments - completed_appointments_with_feedback

    doctor_stats = []
    for doctor in DoctorProfile.objects.all():
        appointments = Appointment.objects.filter(doctor=doctor)
        completed = appointments.filter(status='completed')
        feedbacks = Feedback.objects.filter(doctor=doctor)

        # Determine feedback summary
        if feedbacks.exists():
            avg_rating = feedbacks.aggregate(avg=Avg('rating'))['avg']
            if avg_rating >= 4.5:
                summary = "Excellent"
            elif avg_rating >= 3:
                summary = "Positive"
            else:
                summary = "Mixed"
        else:
            summary = "No Feedback"

        doctor_stats.append({
            'name': f"Dr. {doctor.user.get_full_name()}",
            'appointments': appointments.count(),
            'completed': completed.count(),
            'feedback': summary
        })

    context = {
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'pending_feedbacks': pending_feedbacks,
        'doctor_stats': doctor_stats
    }
    return render(request, 'admin-reports.html', context)



# ================= Doctor Views =================

def doctor_home(request):
    return render(request, 'doctor-home.html')


def doctor_logout(request):
    return render(request, 'doctor-logout.html')


# ================= Patient Views =================

def patient_home(request):
    return render(request, 'patient_home.html')


def patient_dashboard(request):
    return render(request, 'patient_dashboard.html')



def view_doctors(request):
    doctors = DoctorProfile.objects.filter(approved=True)
    return render(request, 'view-doctors.html', {'doctors': doctors})


def book_appointment(request):
    
    return render(request, 'book_appointment.html')


@login_required
def doctor_dashboard(request):
    # 🩺 Get Doctor Profile
    try:
        doctor_profile = DoctorProfile.objects.get(user=request.user)
    except DoctorProfile.DoesNotExist:
        messages.error(request, "Doctor profile not found.")
        return redirect("doctor:home")

    # 📋 Fetch All Related Records
    experiences = DoctorExperience.objects.filter(doctor=doctor_profile)
    certificates = DoctorCertificate.objects.filter(doctor=doctor_profile)
    availabilities = DoctorAvailability.objects.filter(doctor=doctor_profile)
    appointments = Appointment.objects.filter(doctor=doctor_profile).order_by('-id')
    patients = PatientProfile.objects.all()

    # 🧑‍⚕️ Handle Selected Patient for Medical Records
    selected_patient_id = request.GET.get('patient_id')
    selected_patient = None
    medical_history = reports = prescriptions = notes = None

    if selected_patient_id:
        try:
            selected_patient = PatientProfile.objects.get(id=selected_patient_id)
            medical_history = MedicalHistory.objects.filter(patient=selected_patient)
            reports = MedicalReport.objects.filter(patient=selected_patient)
            prescriptions = Prescription.objects.filter(patient=selected_patient)
            notes = DoctorNote.objects.filter(patient=selected_patient)
        except PatientProfile.DoesNotExist:
            messages.error(request, "Selected patient not found.")

    # 📝 Handle POST Submissions
    if request.method == "POST":
        post_data = request.POST
        files_data = request.FILES

        # 🔧 Update Doctor Profile
        if "update_profile" in post_data:
            user = request.user
            user.first_name = post_data.get("first_name")
            user.email = post_data.get("email")
            user.save()

            doctor_profile.bio = post_data.get("bio")
            if files_data.get("profile_image"):
                doctor_profile.profile_image = files_data.get("profile_image")
            doctor_profile.save()

            # 🔐 Handle Password Change
            current_password = post_data.get("current_password")
            new_password = post_data.get("new_password")
            confirm_password = post_data.get("confirm_password")

            if current_password and new_password and confirm_password:
                if user.check_password(current_password):
                    if new_password == confirm_password:
                        user.set_password(new_password)
                        user.save()
                        update_session_auth_hash(request, user)
                        messages.success(request, "Password updated successfully.")
                    else:
                        messages.error(request, "New passwords do not match.")
                else:
                    messages.error(request, "Current password is incorrect.")
            else:
                messages.success(request, "Profile updated.")
            return redirect("/doctor/dashboard/")

        # ➕ Add Experience
        elif "add_experience" in post_data:
            DoctorExperience.objects.create(
                doctor=doctor_profile,
                title=post_data.get("title"),
                hospital=post_data.get("hospital"),
                start_year=post_data.get("start_year"),
                end_year=post_data.get("end_year") or None
            )
            messages.success(request, "Experience added.")
            return redirect("/doctor/dashboard/")

        # 📄 Upload Certificate
        elif "add_certificate" in post_data:
            file = files_data.get("file")
            if file:
                DoctorCertificate.objects.create(
                    doctor=doctor_profile,
                    name=post_data.get("name"),
                    file=file
                )
                messages.success(request, "Certificate uploaded.")
            else:
                messages.error(request, "Certificate file required.")
            return redirect("/doctor/dashboard/")

        # 📅 Add Availability
        elif "add_availability" in post_data:
            DoctorAvailability.objects.create(
                doctor=doctor_profile,
                day=post_data.get("day"),
                start_time=post_data.get("start_time"),
                end_time=post_data.get("end_time")
            )
            messages.success(request, "Availability added.")
            return redirect("/doctor/dashboard/")

        # 🔄 Update Appointment
        elif "update_appointment_time" in post_data:
            try:
                appointment = Appointment.objects.get(
                    id=post_data.get("appointment_id"),
                    doctor=doctor_profile
                )
                appointment.date = post_data.get("date")
                appointment.time = post_data.get("time")
                appointment.status = post_data.get("status")
                appointment.save()
                messages.success(request, "Appointment updated.")
            except Appointment.DoesNotExist:
                messages.error(request, "Appointment not found.")
            return redirect("/doctor/dashboard/")

        # 🗒️ Save Doctor Note
        elif "save_note" in post_data:
            patient_id = post_data.get("note_patient_id")
            note_text = post_data.get("note_text")
            try:
                patient = PatientProfile.objects.get(id=patient_id)
                DoctorNote.objects.create(
                    doctor=request.user,
                    patient=patient,
                    note=note_text
                )
                messages.success(request, "Note saved.")
            except PatientProfile.DoesNotExist:
                messages.error(request, "Patient not found.")
            return redirect(f"{request.path}?patient_id={patient_id}")

        # 🧾 Add Medical History
        elif "add_medical_history" in post_data:
            patient_id = post_data.get("patient_id")
            try:
                patient = PatientProfile.objects.get(id=patient_id)
                MedicalHistory.objects.create(
                    patient=patient,
                    description=post_data.get("condition"),
                    diagnosed_on=post_data.get("diagnosis_date")
                )
                messages.success(request, "Medical history added.")
            except PatientProfile.DoesNotExist:
                messages.error(request, "Patient not found.")
            return redirect(f"{request.path}?patient_id={patient_id}")

        # 📑 Add Report
        elif "add_report" in post_data:
            patient_id = post_data.get("patient_id")
            try:
                patient = PatientProfile.objects.get(id=patient_id)
                MedicalReport.objects.create(
                    patient=patient,
                    title=f"{post_data.get('report_type')} - {post_data.get('details')}",
                    report_date=post_data.get("report_date"),
                    file=files_data.get("file")
                )
                messages.success(request, "Medical report added.")
            except PatientProfile.DoesNotExist:
                messages.error(request, "Patient not found.")
            return redirect(f"{request.path}?patient_id={patient_id}")

        # 💊 Add Prescription
        elif "add_prescription" in post_data:
            patient_id = post_data.get("patient_id")
            try:
                patient = PatientProfile.objects.get(id=patient_id)
                Prescription.objects.create(
                    patient=patient,
                    medicine_name=post_data.get("medication"),
                    dosage=post_data.get("dosage"),
                    frequency=post_data.get("frequency")
                )
                messages.success(request, "Prescription added.")
            except PatientProfile.DoesNotExist:
                messages.error(request, "Patient not found.")
            return redirect(f"{request.path}?patient_id={patient_id}")

    # 📦 Final Context for Template Rendering
    context = {
        "doctor": doctor_profile,
        "experiences": experiences,
        "certificates": certificates,
        "availabilities": availabilities,
        "appointments": appointments,
        "patients": patients,
        "selected_patient": selected_patient,
        "medical_history": medical_history,
        "reports": reports,
        "prescriptions": prescriptions,
        "notes": notes,
    }
    return render(request, "doctor-dashboard.html", context)


@login_required
def appointment_booking(request):
    doctors = DoctorProfile.objects.filter(approved=True)
    selected_doctor_id = request.POST.get('selected_doctor') or None
    department = ''
    availability = []

    if selected_doctor_id:
        try:
            selected_doctor = DoctorProfile.objects.get(id=selected_doctor_id)
            department = selected_doctor.specialization
            availability = DoctorAvailability.objects.filter(doctor=selected_doctor)

            # Final submission (after selecting doctor)
            if request.method == 'POST' and 'final_submit' in request.POST:
                patient = PatientProfile.objects.get(user=request.user)

                Appointment.objects.create(
                    patient=patient,
                    doctor=selected_doctor,
                    name=request.POST.get('name'),
                    email=request.POST.get('email'),
                    phone=request.POST.get('phone'),
                    age=request.POST.get('age'),
                    gender=request.POST.get('gender'),
                    department=department,
                    address=request.POST.get('address'),
                    date=request.POST.get('appointment_date'),
                    time=request.POST.get('appointment_time'),
                    reason=request.POST.get('reason'),
                    status='Pending'
                )

                messages.success(request, "Appointment booked successfully.")
                return redirect('patient_home')

        except DoctorProfile.DoesNotExist:
            messages.error(request, "Doctor not found.")
        except PatientProfile.DoesNotExist:
            messages.error(request, "Patient profile not found.")
        except Exception as e:
            messages.error(request, f"Error: {e}")
            return redirect('appointment-booking')

    return render(request, 'appointment-booking.html', {
        'doctors': doctors,
        'selected_doctor_id': int(selected_doctor_id) if selected_doctor_id else None,
        'department': department,
        'availability': availability,
    })


def appointment_success(request):
    return render(request, "appointment_success.html") 




def edit_appointment(request):
    
    return render(request, 'edit_appointment.html')


def delete_appointment(request):
    
    return render(request, 'delete_appointment.html')
from django.utils.timezone import now

@login_required
def medical_history(request):
    patient = request.user.patientprofile

    # Only show recent or future records
    histories = MedicalHistory.objects.filter(
        patient=patient,
        diagnosed_on__gte=now().date()
    ).order_by('-diagnosed_on')

    reports = MedicalReport.objects.filter(
        patient=patient,
        report_date__gte=now().date()
    ).order_by('-report_date')

    prescriptions = Prescription.objects.filter(
        patient=patient,
        prescribed_on__gte=now().date()
    ).order_by('-prescribed_on')

    notes = DoctorNote.objects.filter(
        patient=patient,
        date__gte=now()
    ).order_by('-date')

    context = {
        'histories': histories,
        'reports': reports,
        'prescriptions': prescriptions,
        'notes': notes,
    }
    return render(request, 'medical-history.html', context)



def settings_and_logout(request):
    return render(request, 'settings-and-logout.html')



def manage_patients(request):
    if request.method == "POST":
        name = request.POST.get("pname")
        age = request.POST.get("age")
        email = request.POST.get("pemail")

        if not age or not age.isdigit():
            messages.error(request, "Invalid age entered.")
            return redirect('manage_patients')

        if User.objects.filter(email=email).exists():
            messages.error(request, "A user with this email already exists.")
        else:
            user = User.objects.create_user(username=email, email=email, first_name=name)
            PatientProfile.objects.create(user=user, age=int(age))
            messages.success(request, "Patient added successfully.")

        return redirect('manage_patients')

    # ✅ Only patients with appointments
    patient_ids = Appointment.objects.values_list('patient__id', flat=True).distinct()

    # ✅ Subquery to get latest age from latest appointment per patient
    latest_appt = Appointment.objects.filter(patient=OuterRef('pk')).order_by('-created_at')
    patients = PatientProfile.objects.filter(id__in=patient_ids).select_related('user').annotate(
        latest_age=Subquery(latest_appt.values('age')[:1])
    )

    return render(request, 'manage-patients.html', {'patients': patients})


def edit_patient(request, patient_id):
    patient = get_object_or_404(PatientProfile, id=patient_id)
    if request.method == "POST":
        name = request.POST.get("name")
        age = request.POST.get("age")
        email = request.POST.get("email")

        user = patient.user
        user.first_name = name
        user.email = email
        user.username = email
        user.save()

        patient.age = int(age)
        patient.save()

        messages.success(request, "Patient updated successfully.")
    return redirect('manage_patients')


def delete_patient(request, patient_id):
    patient = get_object_or_404(PatientProfile, id=patient_id)
    if request.method == "POST":
        user = patient.user
        patient.delete()
        user.delete()
        messages.success(request, "Patient deleted successfully.")
    return redirect('manage_patients')

def manage_doctors(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        specialization = request.POST.get('specialization')
        email = request.POST.get('email')
        password = "doctor123"

        if User.objects.filter(username=email).exists():
            messages.error(request, "Doctor already exists with this email.")
        else:
            user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
            DoctorProfile.objects.create(user=user, specialization=specialization)
            messages.success(request, "Doctor added successfully.")

        return redirect('manage_doctors')

    doctors = DoctorProfile.objects.all()
    return render(request, 'manage-doctors.html', {'doctors': doctors})


def edit_doctor(request, doctor_id):
    doctor = get_object_or_404(DoctorProfile, id=doctor_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        specialization = request.POST.get('specialization')
        email = request.POST.get('email')

        user = doctor.user
        user.first_name = name
        user.email = email
        user.username = email
        user.save()

        doctor.specialization = specialization
        doctor.save()

        messages.success(request, "Doctor updated successfully.")
        return redirect('manage_doctors')


def delete_doctor(request, doctor_id):
    doctor = get_object_or_404(DoctorProfile, id=doctor_id)
    if request.method == 'POST':
        doctor.user.delete()
        doctor.delete()
        messages.success(request, "Doctor deleted successfully.")
    return redirect('manage_doctors')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Appointment
from django.utils.dateparse import parse_datetime


# @login_required
# def manage_appointments(request):
#     if request.method == 'POST':
#         doctor_username = request.POST.get('doctor_name')
#         appointment_dt_raw = request.POST.get('appointment_datetime')

#         try:
#             dt_obj = datetime.strptime(appointment_dt_raw, '%Y-%m-%dT%H:%M')
#             date = dt_obj.date()
#             time = dt_obj.time()
#         except (ValueError, TypeError):
#             messages.error(request, "Invalid date or time format.")
#             return redirect('manage_appointments')

#         try:
#             doctor_user = User.objects.get(username=doctor_username)
#             doctor_profile = DoctorProfile.objects.get(user=doctor_user)
#             patient_profile = PatientProfile.objects.get(user=request.user)
#         except (User.DoesNotExist, DoctorProfile.DoesNotExist, PatientProfile.DoesNotExist):
#             messages.error(request, "Doctor or patient profile not found.")
#             return redirect('manage_appointments')

#         if doctor_user == request.user:
#             messages.error(request, "You cannot book an appointment with yourself.")
#             return redirect('manage_appointments')

#         Appointment.objects.create(
#             patient=patient_profile,
#             doctor=doctor_profile,
#             name=request.user.get_full_name(),
#             email=request.user.email,
#             phone="",
#             age=0,
#             gender="Other",
#             department="",
#             address="",
#             date=date,
#             time=time,
#             reason=""
#         )
#         messages.success(request, "Appointment added successfully.")
#         return redirect('manage_appointments')

#     doctors = DoctorProfile.objects.exclude(user=request.user)
#     appointments = Appointment.objects.all().order_by('-date', '-time')

#     return render(request, 'manage-appointments.html', {
#         'doctors': doctors,
#         'appointments': appointments
#     })



# @login_required
# def manage_appointments(request):
#     if request.method == 'POST':
#         doctor_username = request.POST.get('doctor_name')
#         appointment_dt_raw = request.POST.get('appointment_datetime')

#         try:
#             dt_obj = datetime.strptime(appointment_dt_raw, '%Y-%m-%dT%H:%M')
#             date = dt_obj.date()
#             time = dt_obj.time()
#         except (ValueError, TypeError):
#             messages.error(request, "Invalid date or time format.")
#             return redirect('manage_appointments')

#         try:
#             doctor_user = User.objects.get(username=doctor_username)
#             doctor_profile = DoctorProfile.objects.get(user=doctor_user)
#             patient_profile = PatientProfile.objects.get(user=request.user)
#         except (User.DoesNotExist, DoctorProfile.DoesNotExist, PatientProfile.DoesNotExist):
#             messages.error(request, "Doctor or patient profile not found.")
#             return redirect('manage_appointments')

#         if doctor_user == request.user:
#             messages.error(request, "You cannot book an appointment with yourself.")
#             return redirect('manage_appointments')

#         Appointment.objects.create(
#             patient=patient_profile,
#             doctor=doctor_profile,
#             name=request.user.get_full_name(),
#             email=request.user.email,
#             phone=patient_profile.phone or "",
#             age=0,
#             gender=patient_profile.gender or "Other",
#             department="",
#             address="",
#             date=date,
#             time=time,
#             reason=""
#         )
#         messages.success(request, "Appointment added successfully.")
#         return redirect('manage_appointments')

#     doctors = DoctorProfile.objects.exclude(user=request.user)
#     appointments = Appointment.objects.all().order_by('-date', '-time')

#     return render(request, 'manage-appointments.html', {
#         'doctors': doctors,
#         'appointments': appointments
#     })


# @login_required
# def delete_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
    
#     if request.user == appointment.patient.user or request.user == appointment.doctor.user:
#         # Soft delete: Mark as cancelled
#         appointment.status = 'cancelled'
#         appointment.save()
#         messages.success(request, "Appointment marked as cancelled.")
#     else:
#         messages.error(request, "You are not authorized to cancel this appointment.")
    
#     return redirect('manage_appointments')

@login_required
def manage_appointments(request):
    user = request.user

    if request.method == 'POST':
        if 'edit_id' in request.POST:
            # ====== Handle Edit Appointment ======
            appt_id = request.POST.get('edit_id')
            doctor_username = request.POST.get('doctor_name')
            appointment_dt_raw = request.POST.get('appointment_datetime')

            appointment = get_object_or_404(Appointment, id=appt_id)

            # Only the patient can edit
            if appointment.patient.user != user:
                messages.error(request, "Unauthorized access.")
                return redirect('manage_appointments')

            try:
                dt_obj = datetime.strptime(appointment_dt_raw, '%Y-%m-%dT%H:%M')
                doctor_user = User.objects.get(username=doctor_username)
                doctor_profile = DoctorProfile.objects.get(user=doctor_user)
            except Exception as e:
                messages.error(request, f"Invalid input: {e}")
                return redirect('manage_appointments')

            appointment.doctor = doctor_profile
            appointment.date = dt_obj.date()
            appointment.time = dt_obj.time()
            appointment.save()
            messages.success(request, "Appointment updated successfully.")
            return redirect('manage_appointments')

        elif 'delete_id' in request.POST:
            # ====== Handle Cancel Appointment ======
            appt_id = request.POST.get('delete_id')
            appointment = get_object_or_404(Appointment, id=appt_id)

            if appointment.patient.user == user or appointment.doctor.user == user:
                appointment.status = 'cancelled'
                appointment.save()
                messages.success(request, "Appointment cancelled successfully.")
            else:
                messages.error(request, "You are not authorized to cancel this.")
            return redirect('manage_appointments')

        else:
            # ====== Handle New Appointment ======
            doctor_username = request.POST.get('doctor_name')
            appointment_dt_raw = request.POST.get('appointment_datetime')

            try:
                dt_obj = datetime.strptime(appointment_dt_raw, '%Y-%m-%dT%H:%M')
                doctor_user = User.objects.get(username=doctor_username)
                doctor_profile = DoctorProfile.objects.get(user=doctor_user)
                patient_profile = PatientProfile.objects.get(user=user)
            except Exception as e:
                messages.error(request, f"Invalid doctor or datetime: {e}")
                return redirect('manage_appointments')

            if doctor_user == user:
                messages.error(request, "You cannot book an appointment with yourself.")
                return redirect('manage_appointments')

            Appointment.objects.create(
                patient=patient_profile,
                doctor=doctor_profile,
                name=user.get_full_name(),
                email=user.email,
                phone=patient_profile.phone or "",
                age=0,
                gender=patient_profile.gender or "Other",
                department="",
                address="",
                date=dt_obj.date(),
                time=dt_obj.time(),
                reason=""
            )
            messages.success(request, "Appointment added successfully.")
            return redirect('manage_appointments')

    # ====== GET: Display Appointments ======
    doctors = DoctorProfile.objects.exclude(user=user)
    appointments = Appointment.objects.all().order_by('-date', '-time')
    return render(request, 'manage-appointments.html', {
        'doctors': doctors,
        'appointments': appointments
    })
@login_required
def my_appointments(request):
    if not hasattr(request.user, 'patientprofile'):
        return HttpResponseForbidden("Access denied: Patients only.")

    patient_profile = request.user.patientprofile
    appointments = Appointment.objects.filter(patient=patient_profile).order_by('-created_at')

    return render(request, 'my-appointments.html', {'appointments': appointments})

# ================= Custom Error Page =================

def custom_404_view(request, exception):
    return render(request, '404.html', status=404)


@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if appointment.patient.user != request.user:
        messages.error(request, "You are not authorized to cancel this appointment.")
        return redirect('my_appointments')

    appointment.status = 'cancelled'
    appointment.save()
    messages.success(request, "Appointment cancelled successfully.")
    return redirect('my-appointments')

# @login_required
# def view_messages(request):
#     if not request.user.is_staff:
#         return redirect('home')
#     messages_list = ContactMessage.objects.all().order_by('-created_at')
#     return render(request, 'admin/view_messages.html', {'messages': messages_list})

@login_required
def view_messages(request):
    messages = ContactMessage.objects.all().order_by('-created_at')
    return render(request, 'view_messages.html', {'messages': messages})

