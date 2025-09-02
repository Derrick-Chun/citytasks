from django.http import JsonResponse, HttpResponseForbidden, HttpResponseBadRequest
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from django.views.decorators.http import require_GET, require_POST

from .models import Request, Category, StatusUpdate


def is_staff(user):
    return user.is_authenticated and user.is_staff


def _req_to_dict(r: Request):
    return {
        'id': r.id,
        'title': r.title,
        'category': r.category.name,
        'category_id': r.category_id,
        'priority': r.priority,
        'status': r.status,
        'sla_due': r.sla_due.isoformat() if r.sla_due else None,
        'sla_state': r.sla_state,
    }


@login_required
@require_GET
def requests_list(request):
    q = Request.objects.select_related('category').order_by('-created_at')

    status = request.GET.get('status') or None
    prio = request.GET.get('priority') or None
    cat = request.GET.get('category') or None

    if status:
        q = q.filter(status=status)
    if prio:
        q = q.filter(priority=prio)
    if cat:
        q = q.filter(category_id=cat)

    p = Paginator(q, 10)
    page = p.get_page(request.GET.get('page') or 1)

    return JsonResponse({
        'results': [_req_to_dict(r) for r in page.object_list],
        'page': page.number,
        'num_pages': p.num_pages,
    })


@login_required
@require_GET
def request_detail(request, pk):
    r = get_object_or_404(Request.objects.select_related('category'), pk=pk)
    updates = [
        {
            'status': u.status,
            'note': u.note,
            'by': (u.changed_by.username if u.changed_by else None),
            'at': u.created_at.isoformat()
        }
        for u in r.updates.all().order_by('created_at')
    ]
    data = _req_to_dict(r)
    data['updates'] = updates
    data['assignees'] = [u.username for u in r.assignees.all()]
    return JsonResponse(data)


@login_required
@require_POST
def request_create(request):
    title = request.POST.get('title', '').strip()
    description = request.POST.get('description', '').strip()
    category_id = request.POST.get('category')
    priority = request.POST.get('priority', 'MED')

    if not (title and description and category_id):
        return HttpResponseBadRequest("Missing fields")

    r = Request.objects.create(
        title=title,
        description=description,
        category=Category.objects.get(pk=category_id),
        priority=priority,
        created_by=request.user
    )
    StatusUpdate.objects.create(
        request=r, status=Request.NEW, note='Created', changed_by=request.user
    )
    return JsonResponse({'id': r.id, 'ok': True})


@login_required
@require_POST
def request_add_update(request, pk):
    r = get_object_or_404(Request, pk=pk)

    # Only staff or an assignee can update
    if not (request.user.is_staff or request.user in r.assignees.all()):
        return HttpResponseForbidden("Not allowed")

    status = request.POST.get('status') or r.status
    note = request.POST.get('note', '').strip()

    if status not in dict(Request.STATUS_CHOICES):
        return HttpResponseBadRequest("Invalid status")

    r.status = status
    r.save(update_fields=['status', 'updated_at'])
    StatusUpdate.objects.create(
        request=r, status=status, note=note, changed_by=request.user
    )
    return JsonResponse({'ok': True})


@login_required
@user_passes_test(is_staff)
@require_POST
def request_assign(request, pk):
    r = get_object_or_404(Request, pk=pk)
    user_id = request.POST.get('user_id')

    target = request.user if not user_id else get_object_or_404(
        r.assignees.model, pk=user_id
    )

    if target in r.assignees.all():
        r.assignees.remove(target)
        action = 'removed'
    else:
        r.assignees.add(target)
        action = 'added'

    return JsonResponse({
        'ok': True,
        'action': action,
        'assignees': [u.username for u in r.assignees.all()]
    })


# ---------- NEW: summary endpoint for SLA counters ----------
@login_required
@require_GET
def requests_summary(request):
    from collections import Counter
    qs = Request.objects.all()
    counts = Counter(r.sla_state for r in qs)
    for k in ['ok', 'at_risk', 'breached', 'met']:
        counts.setdefault(k, 0)
    return JsonResponse({
        'ok': counts['ok'],
        'at_risk': counts['at_risk'],
        'breached': counts['breached'],
        'met': counts['met'],
    })
