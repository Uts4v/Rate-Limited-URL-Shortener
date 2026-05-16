from django.db import models

class ShortURL(models.Model):
    alias = models.CharField(max_length=6, unique=True)
    original_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.alias} -> {self.original_url}"
    
class Click(models.Model):
    url = models.ForeignKey(
        ShortURL,
        on_delete=models.CASCADE,
        related_name='clicks'
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Click on {self.url.alias} at {self.timestamp}"