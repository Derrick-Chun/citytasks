from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from datetime import timedelta

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    sla_hours = models.PositiveIntegerField(default=72)  # e.g., Pothole 72h, Streetlight 48h
    def __str__(self): return self.name

class Request(models.Model):
    NEW="NEW"; INPROG="IN_PROGRESS"; RES="RESOLVED"
    STATUS_CHOICES = [(NEW,"New"), (INPROG,"In Progress"), (RES,"Resolved")]
    LOW="LOW"; MED="MED"; HIGH="HIGH"
    PRIORITY_CHOICES = [(LOW,"Low"),(MED,"Medium"),(HIGH,"High")]

    title = models.CharField(max_length=140)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=MED)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=NEW)

    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="requests_created"
    )
    assignees = models.ManyToManyField(User, blank=True, related_name="requests_assigned")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sla_due = models.DateTimeField(editable=False, null=True, blank=True)

    def save(self, *args, **kwargs):
        creating = self.pk is None
        super().save(*args, **kwargs)
        if creating and not self.sla_due:
            self.sla_due = self.created_at + timedelta(hours=self.category.sla_hours)
            super().save(update_fields=['sla_due'])

    @property
    def sla_state(self):
        now = timezone.now()
        if self.status == self.RES:
            return "met" if now <= self.sla_due else "breached"
        if now > self.sla_due:
            return "breached"
        window = (self.sla_due - self.created_at).total_seconds()
        if now > self.sla_due - timedelta(seconds=window * 0.25):
            return "at_risk"
        return "ok"

    def __str__(self): return f"#{self.id} {self.title}"

class StatusUpdate(models.Model):
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name="updates")
    status = models.CharField(max_length=15, choices=Request.STATUS_CHOICES)
    note = models.TextField(blank=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['created_at']
