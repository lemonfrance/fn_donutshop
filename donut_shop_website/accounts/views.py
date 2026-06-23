from django.shortcuts import get_object_or_404
from django.contrib.auth import login, logout
from django.db.models import F, Sum
from django.core.exceptions import ValidationError
from donuts.models import Order, Ordered_Donuts
from .serializers import RegisterSerializer, LoginSerializer, UserOrderSerializer, UserOrderDetailSerializer

from rest_framework import viewsets
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

"""
Register and Login views below are accessible to EVERYONE.
For these views, as specified in settings.py:
- authentication_classes = [SessionAuthentication]
- permission_classes = [AllowAny]
- renderer_classes = [TemplateHTMLRenderer]
"""

class RegisterView(APIView):
    template_name='register.html'
    def get(self, request):
        return Response({'serializer':RegisterSerializer()}, template_name=self.template_name)
    def post(self, request):
        new_user_serializer = RegisterSerializer(data=request.data)
        new_user_serializer.is_valid(raise_exception=True)
        user = new_user_serializer.save() # Save user to SQLite database 
        login(request,user)
        return Response({'message': "User registration successful."}, template_name='dashboard.html', status=status.HTTP_201_CREATED)
    
class LoginView(APIView):
    template_name='login.html'
    def post(self, request):
        login_serializer = LoginSerializer(data=request.data)
        if login_serializer.is_valid():
            return Response({"message": "Login successful."}, self.template_name, status=status.HTTP_200_OK)
        return Response(LoginSerializer.errors, status=status.HTTP_400_BAD_REQUEST)

# authentication required
"""
Logout and Dashboard views below are accessible to SIGNED IN USERS ONLY.
For these views, as specified in settings.py:
- authentication_classes = [SessionAuthentication]
- Permission classes are overridden.
- renderer_classes = [TemplateHTMLRenderer]
"""

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    template_name = 'registration/logged_out.html'
    def post(self, request):
        logout(request)
        return Response({"message": "Logout successful."}, template_name=self.template_name, status=status.HTTP_200_OK)

class DashboardViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    def get_queryset(self,pk=None): 
        user = self.request.user
        user_custID = user.customer_id.id
        if self.action == "list":  
            return Order.objects.filter(custID=user_custID)  
        elif self.action == "retrieve":
            return Ordered_Donuts.objects.select_related(
                'typeID','flavorID').filter(orderID=pk).annotate(
                    item_price = F('quantity')*F('typeID__price'))
        return Order.objects.none() 
    def get_serializer_class(self):  
        if self.action == "list":  
            return UserOrderSerializer  
        elif self.action == "retrieve":
            return UserOrderDetailSerializer
        return super().get_serializer_class()
    def list(self, request):
        # get and display all order dates, linked to their respective invoices
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({'orders':serializer.data}, template_name='dashboard.html', status=status.HTTP_200_OK)
    def retrieve(self, request, pk=None):
        # invoice
        order = UserOrderSerializer(get_object_or_404(Order,pk=pk))
        queryset = self.get_queryset(pk=pk)
        item_totals = queryset.aggregate(total_price = Sum('item_price'),total_qty = Sum('quantity'))
        serializer = self.get_serializer(queryset,many=True)
        return Response({'items':serializer.data,
                         'order':order.data,
                         'totalPrice':item_totals['total_price'],
                         'totalQty':item_totals['total_qty']
                         }, template_name='invoice.html', status=status.HTTP_200_OK)
