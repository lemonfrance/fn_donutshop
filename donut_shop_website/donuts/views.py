from django.shortcuts import get_object_or_404
from .models import Flavour, Type
from .serializers import TypeSerializer, FlavourSerializer, CustomerSerializer
from .serializers import OrderFormsetSerializer,CustomerOrderFormSerializer
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import viewsets

"""
All views below are accessible to EVERYONE.
For every view, as specified in settings.py:
authentication_classes = [SessionAuthentication]
permission_classes = [AllowAny]
renderer_classes = [TemplateHTMLRenderer]
"""

class HomeView(APIView):
    template_name='index.html'
    def get(self, request):
        return Response(template_name=self.template_name)

class DonutsViewset(viewsets.ReadOnlyModelViewSet):
    queryset = Flavour.objects.all()
    serializer_class = FlavourSerializer
    def list(self, request):
        flavour_serializer = self.get_serializer(self.queryset, many=True)
        types = Type.objects.all()
        type_serializer = TypeSerializer(types, many=True)
        return Response({
            "flavours": flavour_serializer.data,
            "types": type_serializer.data
        }, template_name='donuts.html')
    def retrieve(self, request, pk=None):
        flavour = get_object_or_404(self.queryset, pk=pk)
        serializer = self.get_serializer(flavour)
        return Response(serializer.data,template_name='details.html')

class OrderView(APIView):
    template_name = 'order.html'
    def get(self, request):
        context = {
            'customer_form': CustomerSerializer(),
            'orderedDonuts_formset': OrderFormsetSerializer()
        }
        return Response(context,template_name=self.template_name)
    
    def post(self, request):
        # CUSTOMER/ORDER
        user = request.user
        data = request.data.copy()
        #if logged in, include user in input data
        if user.is_authenticated: 
            data['user'] = user.customer_id.id #existent customer id
        #if guest, leave input as is
        customer_order = CustomerOrderFormSerializer(data=data)
        customer_order.is_valid(raise_exception=True)
        customer_order.save()
        return Response({"message":"Order successful!"},template_name="successfulOrder.html", status=status.HTTP_201_CREATED)

class OrderSuccessView(APIView):
    template_name='successfulOrder.html'
    def get(self, request):
        return Response(template_name=self.template_name)

class ContactView(APIView):
    template_name='contact.html'
    def get(self, request):
        return Response(template_name=self.template_name)
    