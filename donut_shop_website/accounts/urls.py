from django.urls import path
from rest_framework import routers
from . import views

app_name = 'accounts' # Important for namespacing

router = routers.DefaultRouter()
router.register(r'dashboard', views.DashboardViewSet, basename='dashboard') #includes list and retrieve

urlpatterns = [
    path('register/',views.RegisterView.as_view(),name='register'),
    path('login/',views.LoginView.as_view(),name='login'),
    path('logout/',views.LogoutView.as_view(),name='logout')
]

urlpatterns = urlpatterns + router.urls
