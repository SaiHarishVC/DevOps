from django.db import models


class Calculation(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    expression = models.CharField(max_length=200)
    result = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
