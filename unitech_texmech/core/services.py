from decimal import Decimal
from django.db import transaction
from .models import DocumentNumberSeries

def generate_next_document_number(doc_type):
    with transaction.atomic():
        # Select for update to prevent race conditions
        series = DocumentNumberSeries.objects.select_for_update().filter(document_type=doc_type).first()
        if not series:
            return None # Let the view handle the error UI
        
        series.current_sequence += 1
        series.save()
        
        seq_str = str(series.current_sequence).zfill(series.padding_digits)
        return series.format_template.format(prefix=series.prefix, fy=series.financial_year, seq=seq_str)

def calculate_taxes(unit_price, quantity, gst_rate, is_interstate):
    unit_price = Decimal(str(unit_price or 0))
    quantity = Decimal(str(quantity or 0))
    gst_rate = Decimal(str(gst_rate or 0))

    net_value = (unit_price * quantity).quantize(Decimal('0.01'))
    
    if is_interstate:
        igst_amount = (net_value * (gst_rate / Decimal('100'))).quantize(Decimal('0.01'))
        cgst_amount = Decimal('0.00')
        sgst_amount = Decimal('0.00')
    else:
        half_rate = gst_rate / Decimal('2')
        cgst_amount = (net_value * (half_rate / Decimal('100'))).quantize(Decimal('0.01'))
        sgst_amount = cgst_amount
        igst_amount = Decimal('0.00')
        
    line_total = net_value + cgst_amount + sgst_amount + igst_amount
    return {
        'net_value': net_value,
        'cgst_amount': cgst_amount,
        'sgst_amount': sgst_amount,
        'igst_amount': igst_amount,
        'line_total': line_total
    }
