from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Count, Q
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import Request, Category, StatusUpdate

def is_staff(user): return user.is_authenticated and user.is_staff

@login_required
@ensure_csrf_cookie
def home(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'city/home.html', {'categories': categories})

@login_required
def request_new(request):
    if request.method == 'POST':
        title = request.POST.get('title','').strip()
        description = request.POST.get('description','').strip()
        category_id = request.POST.get('category')
        priority = request.POST.get('priority','MED')
        if not (title and description and category_id):
            categories = Category.objects.all()
            return render(request, 'city/request_new.html', {'categories': categories, 'error': 'All fields required.'})
        r = Request.objects.create(
            title=title,
            description=description,
            category=Category.objects.get(pk=category_id),
            priority=priority,
            created_by=request.user
        )
        StatusUpdate.objects.create(request=r, status=Request.NEW, note='Created', changed_by=request.user)
        return redirect('request_detail', pk=r.pk)
    return render(request, 'city/request_new.html', {'categories': Category.objects.all()})

@login_required
@ensure_csrf_cookie
def request_detail(request, pk):
    r = get_object_or_404(
        Request.objects.select_related('category').prefetch_related('assignees','updates'), pk=pk
    )
    return render(request, 'city/request_detail.html', {'r': r})

@user_passes_test(is_staff)
def dashboard(request):
    counts = Request.objects.aggregate(
        total=Count('id'),
        new=Count('id', filter=Q(status=Request.NEW)),
        inprog=Count('id', filter=Q(status=Request.INPROG)),
        res=Count('id', filter=Q(status=Request.RES)),
    )
    categories = Category.objects.all()
    return render(request, 'city/dashboard.html', {'counts': counts, 'categories': categories})
