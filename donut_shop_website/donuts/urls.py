from django.urls import path
from . import views
from rest_framework import routers

router = routers.DefaultRouter()
router.register(r'donuts', views.DonutsViewset)

urlpatterns =[
    path('', views.HomeView.as_view()),
    path('donuts/details/<int:pk>/', views.DonutsViewset.as_view({'get':'retrieve'})),
    path('order/', views.OrderView.as_view()),
    path('order_success', views.OrderSuccessView.as_view()),
    path('contact', views.ContactView.as_view())
]

urlpatterns = urlpatterns + router.urls