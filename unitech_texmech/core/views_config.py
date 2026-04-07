from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from .models import DocumentNumberSeries
from .forms import DocumentNumberSeriesForm

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@user_passes_test(is_admin)
def series_list(request):
    series = DocumentNumberSeries.objects.all()
    return render(request, 'series_list.html', {'series': series})

@user_passes_test(is_admin)
def series_create(request):
    if request.method == 'POST':
        form = DocumentNumberSeriesForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.updated_by = request.user
            s.save()
            return redirect('series_list')
    else:
        form = DocumentNumberSeriesForm(initial={'format_template': '{prefix}/{fy}/{seq}'})
    return render(request, 'series_form.html', {'form': form, 'title': 'Configure Number Series'})

@user_passes_test(is_admin)
def series_edit(request, pk):
    s = get_object_or_404(DocumentNumberSeries, pk=pk)
    if request.method == 'POST':
        form = DocumentNumberSeriesForm(request.POST, instance=s)
        if form.is_valid():
            s = form.save(commit=False)
            s.updated_by = request.user
            s.save()
            return redirect('series_list')
    else:
        form = DocumentNumberSeriesForm(instance=s)
    return render(request, 'series_form.html', {'form': form, 'title': 'Edit Number Series'})
