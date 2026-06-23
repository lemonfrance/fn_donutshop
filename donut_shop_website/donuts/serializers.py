from .models import Type, Flavour, Customer, Order, Ordered_Donuts
from django.shortcuts import get_object_or_404
from rest_framework import serializers

# model serializers
class FlavourSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flavour 
        fields = ['id','name','description','image']

class TypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Type 
        fields = ['id','name','description','price','image']

    # customer displayed form serializer
class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer 
        fields = ['id','firstName','lastName','address','phoneNo','email']
        #form display
        extra_kwargs = {
            'firstName': {'label': 'First Name'},
            'lastName': {'label': 'Last Name'},
            'address': {'style': {'base_template': 'textarea.html'}},
            'phoneNo': {'label': 'Phone Number',
                        'style':{'input_type': 'tel', 'placeholder':"example: +64211234567",
                                 'help_text':"You are required to enter a valid NZ phone number."}}
        }

class OrderSerializer(serializers.ModelSerializer):
    custID = CustomerSerializer()
    class Meta:
        model = Order 
        fields = ['id','custID','date']

class Ordered_DonutsListSerializer(serializers.ListSerializer):
    def create(self, validated_data):
        order_items = []
        for item in validated_data:
            o_id = item.pop('orderID')['id']
            t_id = item.pop('typeID')['id']
            f_id = item.pop('flavorID')['id']
            order_items += [
                Ordered_Donuts(
                orderID = get_object_or_404(Order,pk=o_id),
                typeID = get_object_or_404(Type,pk=t_id),
                flavorID = get_object_or_404(Flavour,pk=f_id),
                quantity = item.pop('quantity')
                )]
        return Ordered_Donuts.objects.bulk_create(order_items)

class Ordered_DonutsSerializer(serializers.ModelSerializer):
    orderID = OrderSerializer()
    typeID = TypeSerializer()
    flavorID = FlavourSerializer()
    quantity = serializers.IntegerField(min_value=1)
    class Meta:
        model = Ordered_Donuts 
        fields = ['id','orderID','typeID','flavorID','quantity']
        list_serializer_class = Ordered_DonutsListSerializer
    def validate_quantity(self, value):
        if value<1:
            raise serializers.ValidationError("Non-zero value required for 'quantity'.")
        return value

# order items displayed form serializer
class OrderFormsetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ordered_Donuts 
        fields = ['id','typeID','flavorID','quantity'] #orderID excluded
        extra_kwargs = {
            'typeID': {'label': 'Donut Type'},
            'flavorID': {'label': 'Donut Flavour'},
            'quantity' : {'min_value': 1}
        }
    def validate_quantity(self, value):
        if value<1:
            raise serializers.ValidationError("Non-zero value required for 'quantity'.")
        return value

# serializer for POST input processing
class CustomerOrderFormSerializer(serializers.Serializer):
    user = CustomerSerializer(required=False, allow_null=True)
    customer = CustomerSerializer()
    typeID = serializers.IntegerField(min_value=1)
    flavorID = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)

    def to_internal_value(self, data):
        #convert customer input to a json representation
        cust_data = {'firstName':data.get('firstName'),
                     'lastName':data.get('lastName'),
                     'address':data.get('address'),
                     'phoneNo':data.get('phoneNo'),
                     'email':data.get('email')}
        #convert order input to lists of type,flavour,integer json representations
        #type and flavour never empty; autofilled in form.
        qtys_data = []
        for q in data.getlist('quantity'):
            if q!="": #eliminate empty strings from quantity data
                qtys_data += [int(q)]
        return {'user':data.get('user'),
                'customer':cust_data,
                'typeID':data.getlist('typeID'),
                'flavorID':data.getlist('flavorID'),
                'quantity':qtys_data}
    
    def validate(self, data):
        user = data['user']
        cust_data = data['customer']
        type_list = data['typeID'] #NO NEED TO VALIDATE
        flavor_list = data['flavorID'] #NO NEED TO VALIDATE
        qty_list = data['quantity'] #validate length

        if user==None:
            customer = CustomerSerializer(data=cust_data)
            order = OrderSerializer(data={'custID':cust_data})
            # valid customer
            if not (customer.is_valid() and order.is_valid()):
                print("Customer input invalid; cannot create order.")
                raise serializers.ValidationError("Customer input invalid; cannot create order.")
        else: #if authenticated, get existent customer object
            data['user'] = get_object_or_404(Customer,pk=user)

        # valid order items
        if not(len(type_list)==len(flavor_list)==len(qty_list)):
            print("Ordered items input invalid; cannot create order.")
            raise serializers.ValidationError("Order input invalid; cannot create order.")
        return data
    
    def create(self, validated_data):
        #=== CREATE/ASSIGN CUSTOMER ===#
        user = validated_data['user']
        if user==None: #if guest, create new customer
            cust_data = validated_data.pop('customer')
            customer = Customer.objects.create(**cust_data)
        else: #if user authenticated, get existent customer from 'user' in data
            customer = validated_data.pop('user')
        #=== CREATE ORDER ===#
        order = Order.objects.create(custID=customer)
        #=== CREATE ORDERED DONUTS (ORDER ITEMS) ===#
        #convert input to a list of ordered_donuts json representations
        type_ids = validated_data.pop('typeID')
        flavor_ids = validated_data.pop('flavorID')
        qtys = validated_data.pop('quantity')
        order_items = []
        # same order id, but different donut types/flavours/quantities for each item
        order_data = OrderSerializer(instance=order).data
        for t,f,quantity in zip(type_ids,flavor_ids,qtys):
            type_data = TypeSerializer(get_object_or_404(Type,pk=t)).data
            flavour = FlavourSerializer(get_object_or_404(Flavour,pk=f)).data
            #reformat data for creation
            order_items += [
                {'orderID': order_data, #constant value in this loop
                'typeID': type_data,
                'flavorID': flavour,
                'quantity': quantity}
                ]
        orderlist = Ordered_DonutsListSerializer.create(self, order_items)
        return {'customer':customer,'order':order,'orderlist':orderlist}
    