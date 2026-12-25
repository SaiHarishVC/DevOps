from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/calculate/", views.calculate, name="calculate"),
    path("api/history/", views.history, name="history"),
]
