from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Book, BookReturn

# Create your views here.

@login_required
def return_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        # Create a new book return record
        BookReturn.objects.create(
            book=book,
            student=request.user,
            message=f"{request.user.username} has returned {book.title} to the library."
        )
        
        messages.success(request, f'Successfully returned "{book.title}" to the library.')
        return redirect('book_list')  # We'll create this URL pattern later
        
    return render(request, 'library/return_book.html', {'book': book})
