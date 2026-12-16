from django.urls import path
from django.contrib.auth.views import LoginView,LogoutView
from workspace import views
urlpatterns=[path('',views.home,name='home'),path('login/',LoginView.as_view(template_name='auth.html'),name='login'),path('register/',views.register,name='register'),path('logout/',LogoutView.as_view(),name='logout'),path('upload/',views.upload,name='upload'),path('ask/',views.ask,name='ask'),path('delete/<int:pk>/',views.delete,name='delete'),path('clear/',views.clear,name='clear')]
