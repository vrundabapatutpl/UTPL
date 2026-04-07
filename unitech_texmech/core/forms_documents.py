from django import forms
from django.forms import inlineformset_factory
from .models import Document, DocumentLineItem

class DocumentForm(forms.ModelForm):
    customer_search = forms.CharField(
        required=False, 
        widget=forms.TextInput(attrs={
            'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm',
            'placeholder': 'Search customer company name...',
            'hx-get': '/customers/search/',
            'hx-trigger': 'keyup changed delay:500ms',
            'hx-target': '#customer-search-results',
            'autocomplete': 'off'
        })
    )
    
    class Meta:
        model = Document
        fields = ['customer', 'document_date', 'custom_field_1', 'custom_field_2', 'pf_charges', 'currency', 'exchange_rate', 'transaction_type', 'status']
        widgets = {
            'customer': forms.HiddenInput(attrs={'id': 'id_customer_hidden'}),
            'document_date': forms.DateInput(attrs={'type': 'date', 'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'custom_field_1': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'custom_field_2': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'pf_charges': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent', 'step': '0.01'}),
            'currency': forms.Select(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'exchange_rate': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent', 'step': '0.0001'}),
            'transaction_type': forms.Select(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'status': forms.Select(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
        }

class DocumentLineItemForm(forms.ModelForm):
    item_search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm item-search-input',
            'placeholder': 'Search product...',
            'autocomplete': 'off'
        })
    )

    class Meta:
        model = DocumentLineItem
        fields = ['item', 'item_description', 'hsn_code', 'quantity', 'unit_price', 'gst_rate', 'sort_order']
        widgets = {
            'item': forms.HiddenInput(attrs={'class': 'item-id-hidden'}),
            'item_description': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm row-desc'}),
            'hsn_code': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent row-hsn'}),
            'quantity': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent row-qty calc-trigger', 'step': '0.01'}),
            'unit_price': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent row-price calc-trigger', 'step': '0.01'}),
            'gst_rate': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent row-gstrate calc-trigger', 'step': '0.01'}),
            'sort_order': forms.HiddenInput(attrs={'class': 'row-sort'}),
        }

DocumentLineItemFormSet = inlineformset_factory(
    Document, DocumentLineItem, form=DocumentLineItemForm,
    extra=1, can_delete=True
)
