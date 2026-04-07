import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponse
from .models import User, Document
from .forms_users import CustomUserCreationForm, CustomUserChangeForm

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@user_passes_test(is_admin)
def settings_dashboard(request):
    """A main settings hub for reports and users"""
    return render(request, 'settings/dashboard.html')

@user_passes_test(is_admin)
def user_list(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'settings/user_list.html', {'users': users})

@user_passes_test(is_admin)
def user_create(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('user_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'settings/user_form.html', {'form': form, 'title': 'Add User'})

@user_passes_test(is_admin)
def user_edit(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            return redirect('user_list')
    else:
        form = CustomUserChangeForm(instance=user_obj)
    return render(request, 'settings/user_form.html', {'form': form, 'title': 'Edit User'})

@user_passes_test(is_admin)
def export_documents_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="documents_export.csv"'

    writer = csv.writer(response)
    writer.writerow(['Document Type', 'Document Number', 'Date', 'Customer', 'Net Value', 'CGST', 'SGST', 'IGST', 'Total Value', 'Status'])

    for doc in Document.objects.all().order_by('-document_date'):
        writer.writerow([
            doc.get_document_type_display(),
            doc.document_number or 'DRAFT',
            doc.document_date.strftime('%Y-%m-%d') if doc.document_date else '',
            doc.customer.company_name if doc.customer else '',
            doc.total_net_value,
            doc.total_cgst,
            doc.total_sgst,
            doc.total_igst,
            doc.total_invoice_value,
            doc.get_status_display()
        ])

    return response
