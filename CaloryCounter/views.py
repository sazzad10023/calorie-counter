from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .forms import RegisterForm, LoginForm, ProfileForm, FoodForm
from .models import Profile, FoodEntry


def home(request):
    return render(request, 'home.html')

def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
        )
        login(request, user)
        return redirect('profile')
    return render(request, 'register.html', {'form': form})


def user_login(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']

        if '@' in username:
            found = User.objects.filter(email=username).first()
            if found:
                username = found.username

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        form.add_error(None, 'Wrong username/email or password.')
    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    my_profile = Profile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=my_profile)
    if form.is_valid():
        new_profile = form.save(commit=False)
        new_profile.user = request.user
        new_profile.save()
        messages.success(request, 'Your details are saved.')
        return redirect('dashboard')
    return render(request, 'profile.html', {'form': form})


@login_required
def dashboard(request):
    my_profile = Profile.objects.filter(user=request.user).first()
    if my_profile is None:
        messages.info(request, 'Please fill in your details first.')
        return redirect('profile')

    today = timezone.localdate()
    entries = FoodEntry.objects.filter(user=request.user, date=today)

    consumed = sum(e.calories for e in entries)
    needed = my_profile.daily_calories()
    remaining = needed - consumed

    if remaining >= 0:
        message = f'You can eat {remaining} more calories today.'
    else:
        message = f'You are over by {-remaining} calories today.'

    percent = 0
    if needed > 0:
        percent = min(round(consumed * 100 / needed), 100)

    lose = max(needed - 500, my_profile.bmr())
    gain = needed + 500

    return render(request, 'dashboard.html', {
        'profile': my_profile,
        'today': today,
        'entries': entries,
        'bmr': my_profile.bmr(),
        'needed': needed,
        'consumed': consumed,
        'message': message,
        'percent': percent,
        'lose': lose,
        'gain': gain,
    })


@login_required
def add_food(request):
    form = FoodForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, 'Food added.')
        return redirect('dashboard')
    return render(request, 'add_food.html', {'form': form})


@login_required
def delete_food(request, food_id):
    entry = get_object_or_404(FoodEntry, id=food_id, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, 'Food deleted.')
    return redirect('dashboard')
