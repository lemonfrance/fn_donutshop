from django.http import HttpResponse
from django.template import loader
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from donuts.forms import CustomerForm
from .forms import CustomUserCreationForm, LoginUserForm
from donuts.models import Customer, Order, Ordered_Donuts
from django.db.models import F, Sum

def register(request):
    if request.method=="POST":
        customerForm = CustomerForm(request.POST)
        newUserForm = CustomUserCreationForm(request.POST)
        if customerForm.is_valid() and newUserForm.is_valid(): 
            customer = customerForm.save()  # Save customer to SQLite database
            customerID = get_object_or_404(Customer, id = customer.pk)
            newUser = newUserForm.save(commit=False)
            newUser.customer_id = customerID
            user = newUserForm.save() # Save user to SQLite database 
            login(request, user) # Log the user in immediately after registration
            return redirect('/') 
    else: #if method == GET
        customerForm = CustomerForm()
        newUserForm = CustomUserCreationForm()
    return render(request, 'register.html', {'customer_form': customerForm, 'new_user_form': newUserForm})

# Used built-in django views for login and logout views
class CustomLoginView(LoginView):
    form_class=LoginUserForm
    template_name='registration/login.html/'

class CustomLogoutView(LogoutView):
    template_name ='registration/logged_out.html'
    next_page=None

login_view = CustomLoginView.as_view()
logout_view = CustomLogoutView.as_view()

@login_required
def dashboard(request):
    # get and display all order dates, linked to their respective invoices
    user = request.user
    user_custID = user.customer_id
    user_orders = Order.objects.filter(id = user_custID.pk)

    template = loader.get_template('dashboard.html')
    context = {'orders':user_orders}

    return HttpResponse(template.render(context,request))

@login_required
def invoice(request, id, date):
    template = loader.get_template('invoice.html')
    orderDate = date
    orderedItems = Ordered_Donuts.objects.filter(orderID=id).annotate(item_price = F('quantity')*F('typeID__price'))

    totalPrice = orderedItems.aggregate(total_price = Sum('item_price'))
    totalQty = orderedItems.aggregate(total_qty = Sum('quantity'))

    context = {
        'orderDate':orderDate,
        'orderedItems':orderedItems,
        'totalPrice':totalPrice['total_price'],
        'totalQty':totalQty['total_qty']
        }

    return HttpResponse(template.render(context,request))
