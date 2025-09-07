from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import UserForm, ProfileForm
from django.core import signing
from django.core.mail import send_mail
from django.conf import settings
from .forms import SignUpForm, ProfileForm
from django.contrib.auth.models import User
from django.core.signing import BadSignature, SignatureExpired
from projects.models import Project, Donation

# 1) Signup
def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            token = signing.dumps({'user_id': user.pk}, salt='email-activate')
            activate_url = request.build_absolute_uri(reverse('accounts:activate', args=[token]))
            send_mail(
                'Account Activation',
                f'Click the link to activate your account (valid for 24 hours): {activate_url}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            messages.success(request, 'Registration successful — check your email to activate your account.')
            return redirect('accounts:login')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})

# 2) Activate
def activate_view(request, token):
    try:
        data = signing.loads(token, salt='email-activate', max_age=60*60*24)
        user_id = data.get('user_id')
        user = User.objects.get(pk=user_id)
        user.is_active = True
        user.save()
        user.profile.email_verified = True
        user.profile.save()
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, 'Account activated, you are now logged in.')
        return redirect('accounts:profile')
    except SignatureExpired:
        messages.error(request, 'Activation link has expired.')
    except (BadSignature, User.DoesNotExist):
        messages.error(request, 'Invalid activation link.')
    return redirect('accounts:signup')

# 3) Login
def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get("next")
            if next_url:
                return redirect(next_url)
            return redirect("accounts:profile")
        else:
            return render(request, "accounts/login.html", {
                "error": "Invalid email or password"
            })

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect('accounts:login')

# 4) Profile view
@login_required
def profile_view(request):
    user = request.user
    profile = user.profile  

    try:
        from crowdfunding.models import Project 
        projects = Project.objects.filter(owner=user)
    except Exception:
        projects = []

    try:
        from crowdfunding.models import Donation
        donations = Donation.objects.filter(user=user)
    except Exception:
        donations = []

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'projects': projects,
        'donations': donations
    })

# 5) Edit profile
@login_required
def edit_profile(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('accounts:profile')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)

    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

# 6) Delete account (requires password)
@login_required
def delete_account(request):
    if request.method == 'POST':
        password = request.POST.get('password')
        if request.user.check_password(password):
            request.user.delete()
            messages.success(request, 'Your account has been deleted successfully.')
            return redirect('home:homepage')  
        else:
            messages.error(request, 'Incorrect password. Please try again.')
    return render(request, 'accounts/delete_account.html')

# 7) View projects
@login_required
def profile(request):
    user = request.user
    projects = user.created_projects.all()  
    donations = user.donations.all() 
    
    return render(request, "accounts/profile.html", {
        "profile": user.profile,
        "projects": projects,
        "donations": donations,
    })

# --------------------------------- #

@login_required
def edit_profile(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        user_form.fields['email'].disabled = True
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('accounts:profile')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)
        user_form.fields['email'].disabled = True  

    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


