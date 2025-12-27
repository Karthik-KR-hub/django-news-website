from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    quantity = models.IntegerField(default=1)
    available = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class BookReturn(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    return_date = models.DateTimeField(auto_now_add=True)
    message = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.student.username} returned {self.book.title}"
    
    def save(self, *args, **kwargs):
        # Update book availability when returned
        self.book.available += 1
        self.book.save()
        super().save(*args, **kwargs)
