from django.urls import path
from . import views

app_name = 'accounts' # Important for namespacing

urlpatterns = [
    path('login/register/',views.register,name='register'),
    path('login/',views.login_view,name='login'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('dashboard/invoice/<int:id>/<str:date>',views.invoice,name='invoice'),
    path('logout/',views.logout_view,name='logout')
]
