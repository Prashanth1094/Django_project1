from django.urls import path,include
from . import  views

urlpatterns = [
    path("",views.home_page),
    path("register/", views.register),
    path("login/", views.login),
    path("update_password/", views.update_password),
]

