
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('home/', views.home_view, name='home'),
    path('logout/', views.logout_view, name='logout'),
       path('coach/new/', views.enter_new_coach_view, name='enter_new_coach'),
    path('coach/search/', views.search_coach_view, name='search_coach'),
]
