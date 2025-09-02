from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from city.models import Category, Request, StatusUpdate

class SummaryAndPermsTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user('staff', password='x', is_staff=True)
        self.alex = User.objects.create_user('alex', password='x', is_staff=False)
        self.cat = Category.objects.create(name='Pothole', sla_hours=72)

    def test_summary_counts(self):
        # login as staff
        self.client.login(username='staff', password='x')
        # create two requests
        r1 = Request.objects.create(title='A', description='d', category=self.cat, created_by=self.staff)
        StatusUpdate.objects.create(request=r1, status=Request.NEW, note='created', changed_by=self.staff)
        r2 = Request.objects.create(title='B', description='d', category=self.cat, created_by=self.staff)
        StatusUpdate.objects.create(request=r2, status=Request.NEW, note='created', changed_by=self.staff)
        # breach r2 by backdating
        r2.created_at = timezone.now() - timedelta(hours=self.cat.sla_hours + 1)
        r2.sla_due = r2.created_at + timedelta(hours=self.cat.sla_hours)
        r2.save(update_fields=['created_at','sla_due'])
        # call summary
        resp = self.client.get('/api/requests/summary/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertGreaterEqual(data['ok'] + data['at_risk'] + data['breached'] + data['met'], 2)
        self.assertGreaterEqual(data['breached'], 1)

    def test_update_requires_staff_or_assignee(self):
        self.client.login(username='alex', password='x')
        r = Request.objects.create(title='C', description='d', category=self.cat, created_by=self.alex)
        # allow because alex is explicitly assigned
        r.assignees.add(self.alex)
        resp = self.client.post(f'/api/requests/{r.id}/updates/', {'status': Request.INPROG, 'note':'working'})
        self.assertEqual(resp.status_code, 200)
        # remove assignment; next update should be forbidden
        r.assignees.remove(self.alex)
        resp2 = self.client.post(f'/api/requests/{r.id}/updates/', {'status': Request.RES, 'note':'done'})
        self.assertEqual(resp2.status_code, 403)


