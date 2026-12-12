
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


# Login View

def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:

            return render(request, 'portal/login.html', {
                'error': 'Invalid username or password.'
            })

    return render(request, 'portal/login.html')


# Home View

@login_required(login_url='login')
def home_view(request):

    return render(request, 'portal/home.html')


# Logout View

@require_POST
@login_required(login_url='login')
def logout_view(request):

    logout(request)

    return redirect('login')

@login_required(login_url='login')
def enter_new_coach_view(request):
    return render(request, 'portal/enter_new_coach.html')


@login_required(login_url='login')
def search_coach_view(request):
    return render(request, 'portal/search_coach.html')
