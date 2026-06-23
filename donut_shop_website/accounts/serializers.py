from rest_framework import serializers
from .models import CustomUser
from donuts.models import Customer, Order, Ordered_Donuts
from donuts.serializers import CustomerSerializer,TypeSerializer,FlavourSerializer
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

# user view serializer
class UserOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order 
        fields = ['id','custID','date']

class UserOrderDetailSerializer(serializers.ModelSerializer):
    typeID = TypeSerializer()
    flavorID = FlavourSerializer()
    item_price = serializers.IntegerField()
    class Meta:
        model = Ordered_Donuts 
        fields = ['id','orderID','typeID','flavorID','quantity','item_price']
    
# form serializers
class RegisterSerializer(serializers.ModelSerializer):
    firstName = serializers.CharField(
        label="First Name")
    lastName = serializers.CharField(
        label="Last Name")
    address = serializers.CharField(
        style={'base_template': 'textarea.html'
               })
    phoneNo = serializers.CharField(
        label="Phone Number", 
        style={'input_type': 'tel',
               'region':'NZ',
               'help_text':"You are required to enter a valid NZ phone number."})
    email = serializers.EmailField(
        style={'placeholder':'you@example.com',
               'help_text':"A valid email is in the format 'you@example.com'."})
    username = serializers.CharField(
        style={'placeholder':'8-15 characters',
               'help_text':'A valid username requires 8-15 characters.'})
    password = serializers.CharField(
        style={'input_type': 'password',
               'placeholder':'8-15 characters',
               'help_text':'A valid password requires 8-15 characters.'})
    password_confirm = serializers.CharField(
        label="Confirm Password",
        style={'input_type': 'password',
               'placeholder':'Re-enter password.',
               'help_text':'Must be identical to your password.'})
    
    class Meta:
        model = CustomUser 
        fields = ['firstName','lastName','address','phoneNo','email', #customer
                  'username','password','password_confirm']
        extra_kwargs = {
            'password': {
                'trim_whitespace':False,
                'write_only':True
                },
            'password_confirm': {
                'trim_whitespace':False,
                'write_only':True
                }}
        
    def validate(self, data):
        #REQs: customer input valid, password and re-password identical
        customer = CustomerSerializer(data=data)
        username = data['username']
        password = data['password']
        password_confirm = data['password_confirm']
        username = CustomUser.objects.filter(username=username)
        # account details empty
        if username=="":
            print("Account details EMPTY.")
            raise ValidationError("Account details EMPTY.")
        # username should be UNIQUE
        if username.exists():
            print("Username already EXISTS.")
            raise ValidationError("Username already EXISTS.")
        # password fields should be identical
        if password != password_confirm:
            print("Both password fields NOT identical.")
            raise ValidationError("Both password fields NOT identical.")
        # all customer details valid
        if not customer.is_valid():
            print("Customer details invalid; cannot create account.")
            raise ValidationError("Customer details invalid; cannot create account.")
        return data
    
    def create(self, validated_data):
        #create customer from input
        cust_input = {
            'firstName':validated_data['firstName'],
            'lastName':validated_data['lastName'],
            'address':validated_data['address'],
            'phoneNo':validated_data['phoneNo'],
            'email':validated_data['email']
        }
        customer = Customer.objects.create(**cust_input)
        #create user
        user = CustomUser.objects.create_user(
            username = validated_data['username'],
            password = validated_data['password'],
            customer_id = customer
        )
        return user

class LoginSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    password = serializers.CharField(
        style={'input_type': 'password'},
        trim_whitespace=False,
        write_only=True
        )
    def validate(self, data):
        username = data['username']
        password = data['password']
        if username and password:
            user = authenticate(request=self.context.get('request'),
                                username=username, password=password)
            if not user:
                raise serializers.ValidationError("Incorrect login credentials.")
        else:
            raise serializers.ValidationError('Fields "username" and "password" required.')
        data['user'] = user
        return data
    