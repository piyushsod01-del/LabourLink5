import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Worker


# 🏠 HOME PAGE
def home(request):
    return render(request, 'index.html')


# ================= SIGNUP =================
def signup(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # 🔴 Password match check
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        # 🔴 Username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        # ✅ Create user
        User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created successfully. Please login.")
        return redirect('login')

    return render(request, 'signup.html')


# ================= LOGIN =================
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('register')  # 👈 Login ke baad registration
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


# ================= LOGOUT =================
def logout_view(request):
    logout(request)
    return redirect('home')


# 📝 WORKER REGISTER (Login Required)
@login_required
def register(request):
    if request.method == "POST":

        name = request.POST.get('name')
        phone = request.POST.get('phone')
        work_type = request.POST.get('work_type')
        city = request.POST.get('city')
        daily_rate = request.POST.get('daily_rate')
        id_type = request.POST.get('id_type')
        id_number = request.POST.get('id_number')
        id_proof = request.FILES.get('id_proof')

        # 🔴 Phone Validation
        if not phone or len(phone) != 10 or not phone.isdigit():
            messages.error(request, "Enter valid 10 digit mobile number")
            return redirect('register')

        # 🔴 ID Type Required
        if not id_type:
            messages.error(request, "Select Aadhaar or PAN")
            return redirect('register')

        # 🔴 Aadhaar Validation
        if id_type == "aadhaar":
            if not id_number or len(id_number) != 12 or not id_number.isdigit():
                messages.error(request, "Enter valid 12 digit Aadhaar number")
                return redirect('register')

        # 🔴 PAN Validation
        if id_type == "pan":
            if not id_number or len(id_number) != 10:
                messages.error(request, "Enter valid PAN number")
                return redirect('register')

        if not id_proof:
            messages.error(request, "Upload ID proof image")
            return redirect('register')

        # 🔵 Generate OTP
        otp = random.randint(1000, 9999)

        request.session['otp'] = str(otp)
        request.session['worker_data'] = {
            "name": name,
            "phone": phone,
            "work_type": work_type,
            "city": city,
            "daily_rate": daily_rate,
            "id_type": id_type,
            "id_number": id_number,
        }

        print("🔐 OTP is:", otp)

        messages.success(request, "OTP generated. Check terminal.")
        return redirect('verify_otp')

    return render(request, 'register.html')


# 🔐 OTP VERIFY
def verify_otp(request):
    if request.method == "POST":

        entered_otp = request.POST.get('otp')

        if entered_otp == request.session.get('otp'):

            data = request.session.get('worker_data')

            Worker.objects.create(
                name=data['name'],
                phone=data['phone'],
                work_type=data['work_type'],
                city=data['city'],
                daily_rate=data['daily_rate'],
                id_type=data['id_type'],
                id_number=data['id_number'],
                is_verified=False
            )

            request.session.flush()

            messages.success(request, "Registration Successful. Waiting for admin verification.")
            return redirect('home')

        else:
            messages.error(request, "Invalid OTP")

    return render(request, 'verify_otp.html')

# 🔎 SEARCH WORKERS
def search_workers(request):
    workers = Worker.objects.all()

    city = request.GET.get('city', '').strip()
    work_type = request.GET.get('work_type', '').strip()

    if city:
        workers = workers.filter(city__icontains=city)

    if work_type:
        workers = workers.filter(work_type__icontains=work_type)

    return render(request, 'search.html', {'workers': workers})