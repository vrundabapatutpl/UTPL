import logging
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Document

logger = logging.getLogger(__name__)

@login_required
def document_print(request, pk):
    document = get_object_or_404(Document, pk=pk)
    
    context = {
        'doc': document,
        'doc_name': dict(Document.TYPE_CHOICES).get(document.document_type),
        'items': document.items.all().order_by('sort_order', 'id')
    }
    
    # If the user requests ?html=true, just render the HTML for debugging
    if request.GET.get('html'):
        return render(request, 'print/document_print.html', context)
    
    html_string = render(request, 'print/document_print.html', context).content.decode('utf-8')
    
    try:
        import weasyprint
        pdf_file = weasyprint.HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()
        response = HttpResponse(pdf_file, content_type='application/pdf')
        filename = f"{document.document_type}_{str(document.document_number).replace('/', '_') or document.pk}.pdf"
        response['Content-Disposition'] = f'inline; filename="{filename}"'
        return response
    except ImportError as e:
        logger.error(f"Weasyprint is not installed natively (e.g. missing brew install weasyprint): {e}")
        return render(request, 'print/document_print.html', context)
    except Exception as e:
        logger.error(f"Weasyprint error: {e}")
        # Fallback to browser HTML print
        return render(request, 'print/document_print.html', context)
