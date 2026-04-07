from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from decimal import Decimal
from .models import Document, DocumentLineItem, Customer
from .forms_documents import DocumentForm, DocumentLineItemFormSet
from .services import generate_next_document_number, calculate_taxes

@login_required
def document_list(request, doc_type):
    q = request.GET.get('q', '')
    if request.user.role == 'admin':
        documents = Document.objects.filter(document_type=doc_type)
    else:
        documents = Document.objects.filter(document_type=doc_type, created_by=request.user)
        
    if q:
        documents = documents.filter(customer__company_name__icontains=q)
        
    documents = documents.order_by('-created_at')
    
    context = {
        'documents': documents,
        'doc_type': doc_type,
        'doc_name': dict(Document.TYPE_CHOICES).get(doc_type),
        'q': q
    }
    return render(request, 'document_list.html', context)

@login_required
def document_create(request, doc_type):
    if request.method == 'POST':
        form = DocumentForm(request.POST)
        formset = DocumentLineItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                document = form.save(commit=False)
                document.document_type = doc_type
                document.created_by = request.user
                
                # Assign number upon creation
                if not document.document_number:
                    doc_num = generate_next_document_number(doc_type)
                    if doc_num:
                        document.document_number = doc_num

                document.save()
                
                # Recalculate totals before saving
                total_net = total_cgst = total_sgst = total_igst = Decimal('0.00')
                
                line_items = formset.save(commit=False)
                for item in line_items:
                    item.document = document
                    item.save()
                    total_net += item.net_value or 0
                    total_cgst += item.cgst_amount or 0
                    total_sgst += item.sgst_amount or 0
                    total_igst += item.igst_amount or 0
                
                for item in formset.deleted_objects:
                    item.delete()
                    
                document.total_net_value = total_net
                document.total_cgst = total_cgst
                document.total_sgst = total_sgst
                document.total_igst = total_igst
                document.total_invoice_value = total_net + total_cgst + total_sgst + total_igst + (document.pf_charges or 0)
                document.save()
                
            return redirect('document_list', doc_type=doc_type)
    else:
        initial_data = {}
        if doc_type != 'quotation':
            initial_data['currency'] = 'INR'
            
        form = DocumentForm(initial=initial_data)
        formset = DocumentLineItemFormSet()

    context = {
        'form': form,
        'formset': formset,
        'doc_type': doc_type,
        'doc_name': dict(Document.TYPE_CHOICES).get(doc_type),
        'title': f'Create {dict(Document.TYPE_CHOICES).get(doc_type)}'
    }
    return render(request, 'document_form.html', context)

@login_required
def document_edit(request, doc_type, pk):
    if request.user.role == 'admin':
        document = get_object_or_404(Document, pk=pk, document_type=doc_type)
    else:
        document = get_object_or_404(Document, pk=pk, document_type=doc_type, created_by=request.user)
        
    if request.method == 'POST':
        form = DocumentForm(request.POST, instance=document)
        formset = DocumentLineItemFormSet(request.POST, instance=document)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                doc = form.save()
                
                total_net = total_cgst = total_sgst = total_igst = Decimal('0.00')
                
                line_items = formset.save(commit=False)
                for item in line_items:
                    item.document = doc
                    item.save()
                    total_net += item.net_value or 0
                    total_cgst += item.cgst_amount or 0
                    total_sgst += item.sgst_amount or 0
                    total_igst += item.igst_amount or 0
                
                for item in formset.deleted_objects:
                    item.delete()
                    
                doc.total_net_value = total_net
                doc.total_cgst = total_cgst
                doc.total_sgst = total_sgst
                doc.total_igst = total_igst
                doc.total_invoice_value = total_net + total_cgst + total_sgst + total_igst + (doc.pf_charges or 0)
                doc.save()
                
            return redirect('document_list', doc_type=doc_type)
    else:
        form = DocumentForm(instance=document)
        # Prefill customer search visual field
        form.initial['customer_search'] = document.customer.company_name if document.customer else ''
        formset = DocumentLineItemFormSet(instance=document)

    context = {
        'form': form,
        'formset': formset,
        'doc_type': doc_type,
        'doc_name': dict(Document.TYPE_CHOICES).get(doc_type),
        'title': f'Edit {dict(Document.TYPE_CHOICES).get(doc_type)}'
    }
    return render(request, 'document_form.html', context)

@login_required
def hx_calculate_taxes(request):
    """Fallback JSON endpoint, will integrate with Alpine on frontend"""
    try:
        qty = Decimal(request.GET.get('quantity', '0'))
        price = Decimal(request.GET.get('unit_price', '0'))
        rate = Decimal(request.GET.get('gst_rate', '0'))
        is_interstate = request.GET.get('transaction_type') == 'inter'
        
        result = calculate_taxes(price, qty, rate, is_interstate)
        
        return JsonResponse({
            'net_value': str(result['net_value']),
            'cgst_amount': str(result['cgst_amount']),
            'sgst_amount': str(result['sgst_amount']),
            'igst_amount': str(result['igst_amount']),
            'line_total': str(result['line_total'])
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
