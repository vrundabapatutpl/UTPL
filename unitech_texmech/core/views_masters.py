from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Customer, Item
from .forms import CustomerForm, ItemForm

@login_required
def customer_list(request):
    customers = Customer.objects.all().order_by('-created_at')
    return render(request, 'customer_list.html', {'customers': customers})

@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'customer_form.html', {'form': form, 'title': 'Add Customer'})

@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customer_form.html', {'form': form, 'title': 'Edit Customer'})

@login_required
def item_list(request):
    items = Item.objects.all().order_by('-created_at')
    return render(request, 'item_list.html', {'items': items})

@login_required
def item_create(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.created_by = request.user
            item.save()
            return redirect('item_list')
    else:
        form = ItemForm()
    return render(request, 'item_form.html', {'form': form, 'title': 'Add Product'})

@login_required
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('item_list')
    else:
        form = ItemForm(instance=item)
    return render(request, 'item_form.html', {'form': form, 'title': 'Edit Product'})

@login_required
def customer_search(request):
    query = request.GET.get('q', '')
    if query:
        customers = Customer.objects.filter(company_name__icontains=query)[:10]
    else:
        customers = Customer.objects.none()
    return render(request, 'partials/customer_search_results.html', {'customers': customers})

@login_required
def item_search(request):
    query = request.GET.get('q', '')
    if query:
        items = Item.objects.filter(item_description__icontains=query)[:10]
    else:
        items = Item.objects.none()
    return render(request, 'partials/item_search_results.html', {'items': items})
