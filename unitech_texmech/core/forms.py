from django import forms
from .models import Customer, Item, DocumentNumberSeries

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['company_name', 'address', 'state', 'gst_number', 'phone_number', 'email_address']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'address': forms.Textarea(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm', 'rows': 3}),
            'state': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'gst_number': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent uppercase'}),
            'phone_number': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'email_address': forms.EmailInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
        }

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['item_description', 'hsn_code', 'default_unit_price', 'default_gst_rate']
        widgets = {
            'item_description': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'hsn_code': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent'}),
            'default_unit_price': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent', 'step': '0.01'}),
            'default_gst_rate': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent', 'step': '0.01'}),
        }

class DocumentNumberSeriesForm(forms.ModelForm):
    class Meta:
        model = DocumentNumberSeries
        fields = ['document_type', 'prefix', 'financial_year', 'current_sequence', 'padding_digits', 'format_template']
        widgets = {
            'document_type': forms.Select(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm bg-no-repeat'}),
            'prefix': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent'}),
            'financial_year': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'}),
            'current_sequence': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent'}),
            'padding_digits': forms.NumberInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent'}),
            'format_template': forms.TextInput(attrs={'class': 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm font-accent'}),
        }
