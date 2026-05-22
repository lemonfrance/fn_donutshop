from django.db import models
from donuts.models import Customer
from django.core.validators import MinLengthValidator
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    username = models.CharField(unique=True,validators=[MinLengthValidator(8)],max_length=15)
    password = models.CharField(validators=[MinLengthValidator(8)],max_length=15)
    customer_id = models.ForeignKey(Customer, default='0', on_delete=models.CASCADE)
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['customer_id','password']

    def __str__(self):
        return self.username
    