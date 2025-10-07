from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.contrib import messages # type: ignore
from django.contrib.auth import authenticate, login, logout # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore
from django.contrib.auth.models import User # type: ignore
from .models import Product
from django.views.decorators.csrf import csrf_protect # type: ignore
from django.views.generic import ListView, DetailView # type: ignore
from .models import Vehicle
from django.db.models import Q # type: ignore
from django.views.generic import FormView, TemplateView # type: ignore
from django.urls import reverse_lazy # type: ignore
from django.contrib import messages # type: ignore
from .models import Contact
from .forms import ContactForm
from .models import CartItem
def base(request):
    products = Product.objects.all()  # or filtered
    return render(request, 'app/index.html', {'products': products})

def home_view(request):
    return render(request, 'app/home.html')


@csrf_protect

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("app:home")  # ✅ Redirect after successful login
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'app/login.html')

    

def logout_view(request):
    logout(request)
    return redirect('app:login')

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken. Please choose a different one.")
            return render(request, "app/register.html")

        user = User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created successfully! Please log in.")
        return redirect("app:login")

    return render(request, "app/register.html")


@login_required
def mycart(request):
    cart = request.session.get('cart', {})
    product_ids = [int(k) for k in cart.keys()]  # Convert keys to integers
    products = Product.objects.filter(id__in=product_ids)

    cart_items = []
    total_price = 0

    for product in products:
        quantity = cart.get(str(product.id), 0)
        item_total = product.price * quantity
        total_price += item_total

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'item_total': item_total,
        })

    return render(request, 'app/mycart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })
@login_required
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    return redirect('app:mycart')
@login_required
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('app:mycart')
@login_required
def increase_quantity(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session['cart'] = cart
    return redirect('app:mycart')
@login_required
def decrease_quantity(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        if cart[product_id] > 1:
            cart[product_id] -= 1
        else:
            del cart[product_id]

    request.session['cart'] = cart
    return redirect('app:mycart') 



def products(request):
    products_list = Product.objects.all()
    return render(request, "app/products.html", {'products': products_list})

def details(request, products_id):
    product = get_object_or_404(Product, id=products_id)
    return render(request, "app/details.html", {'product': product})

def search(request):
    query = request.GET.get('q')
    results = []
    if query:
        results = Product.objects.filter(
            name__icontains=query
        ) | Product.objects.filter(
            brand__name__icontains=query
        ) | Product.objects.filter(
            category__name__icontains=query
        )
    return render(request, 'app/search.html', {'results': results})



class InventoryListView(ListView):
    model = Vehicle
    template_name = 'app/inventory.html'
    context_object_name = 'vehicles'
    paginate_by = 9
    
    def get_queryset(self):
        queryset = super().get_queryset().filter(available=True)
        
        # Search functionality
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(make__icontains=search_query) |
                Q(model__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Filter by category
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        # Filter by price range
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Vehicle.CATEGORY_CHOICES
        context['selected_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('search', '')
        context['min_price'] = self.request.GET.get('min_price', '')
        context['max_price'] = self.request.GET.get('max_price', '')
        return context

class VehicleDetailView(DetailView):
    model = Vehicle
    template_name = 'app/vehicle_detail.html'
    context_object_name = 'vehicle'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get 3 similar vehicles (same category)
        context['similar_vehicles'] = Vehicle.objects.filter(
            category=self.object.category,
            available=True
        ).exclude(pk=self.object.pk)[:3]
        return context
    
class ContactView(FormView):
    template_name = 'app/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('app:contact_thanks')
    
    def form_valid(self, form):
        # Save the contact form data
        Contact.objects.create(
            name=form.cleaned_data['name'],
            email=form.cleaned_data['email'],
            phone=form.cleaned_data['phone'],
            subject=form.cleaned_data['subject'],
            message=form.cleaned_data['message']
        )
        messages.success(self.request, 'Your message has been sent successfully!')
        return super().form_valid(form)

class ContactThanksView(TemplateView):
    template_name = 'app/contact_thanks.html'

def checkout(request):
    if request.method == 'POST':
        # Process the checkout (you'll need to implement this)
        cart_items = CartItem.objects.filter(user=request.user)
        
        # For now, we'll just clear the cart
        cart_items.delete()
        
        messages.success(request, "Your order has been placed successfully!")
        return redirect('app:order_confirmation')
    
    # If GET request, show checkout page
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price
    }
    return render(request, 'app/checkout.html', context)

def order_confirmation(request):
    return render(request, 'app/order_confirmation.html')    


def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price
    }
    return render(request, 'app/cart.html', context)

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'app/product_detail.html', {'product': product})