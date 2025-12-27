from django.db import models
from django.conf import settings


class Category(models.Model):
    category= models.CharField(max_length=100)
    def __str__(self):
        return self.category

class Editor(models.Model):
    title= models.CharField(max_length=100)
    subtitle = models.CharField(max_length=100)
    categories = models.ForeignKey(Category, on_delete=models.CASCADE)
    news =models.CharField(max_length=10000,null=True, blank=True)
    reporter_names = models.CharField(max_length=100)
    date_of_update = models.DateField()
    image = models.ImageField(upload_to='editor/images', default="editor/images/default.jpg")
    
    def __str__(self):
        return self.title

class Translation(models.Model):
    LANGUAGE_CHOICES = [
        ('hi', 'Hindi'),
        ('kn', 'Kannada'),
    ]
    
    news = models.ForeignKey(Editor, on_delete=models.CASCADE, related_name='translations')
    language_code = models.CharField(max_length=2, choices=LANGUAGE_CHOICES)
    translated_title = models.CharField(max_length=100)
    translated_subtitle = models.CharField(max_length=100)
    translated_content = models.TextField()
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('news', 'language_code')

    def __str__(self):
        return f"{self.news.title} - {self.get_language_code_display()}"


