from django.db import models

class Airline(models.Model):
    key = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    url = models.URLField()
    logo = models.CharField(max_length=200)
    priority = models.IntegerField(default=999)
    requires_proxy = models.BooleanField(default=False)
    requires_captcha = models.BooleanField(default=False)
    timeout = models.IntegerField(default=30)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['priority']

    def __str__(self):
        return self.name

class ScrapeLog(models.Model):
    airline = models.ForeignKey(Airline, on_delete=models.CASCADE)
    search_params = models.JSONField()
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    flights_found = models.IntegerField(default=0)
    search_time = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']