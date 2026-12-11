from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        remember_me = request.POST.get('remember_me')

        # Since Django User model has username, let's authenticate by username or email
        from django.contrib.auth.models import User
        user = None
        user_by_email = User.objects.filter(email__iexact=email).first()
        if user_by_email:
            user = authenticate(request, username=user_by_email.username, password=password)
        if not user:
            user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            if not remember_me:
                request.session.set_expiry(0)
            messages.success(request, f"Selamat datang kembali, {user.first_name or user.username}!")
            return redirect('dashboard:index')
        else:
            messages.error(request, "Email pengurus atau kata sandi yang Anda masukkan salah.")

    return render(request, 'admin/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, "Anda telah berhasil keluar dari sesi pengurus.")
    return redirect('accounts:login')
