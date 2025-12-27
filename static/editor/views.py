from django.shortcuts import render,redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from editor.forms import CreationUserForm,EditorForm
from editor.forms import UserLogin
from editor.models import Editor,Category, Translation
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .translation_utils import get_or_create_translation
import logging
import traceback

# Set up logging
logger = logging.getLogger(__name__)

def registerPage(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        template_name= 'register.html'
        
        if request.method=='POST':
            form= CreationUserForm(request.POST)
            
            if form.is_valid():
                form.save()
                messages.success(request,'Register Successfull')
                return redirect('sign-in')
            else:
                print(form)
                print(form.errors)
                

        else:
            form =CreationUserForm()
        context = {'form':form}
        return render(request, template_name,context)

def loginpage(request):
    template_name='login.html'
    if request.method == 'POST':
        form= UserLogin(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            #user = User.objects.get(email=email)
            #print(user.username,user.password)
            users= authenticate(request,username=username,password = password)
            print(users)
            if users is not None:
                login(request,users)
                return redirect('news')
                #return HttpResponse('Login Successfull')
            else:
                messages.error(request,'Invalid email or password')
    else:
        form=UserLogin()
    context={'loginForm':form}

    return render(request,template_name,context)



def logoutuser(request):
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('sign-in')
    
@login_required(login_url='sign-in')

def about(request):
    return render(request,'aboutus.html')

@login_required(login_url='sign-in')
def service(request):
    return render(request,'services.html')

@login_required(login_url='sign-in')
def contact(request):
    return render(request,'contact.html')


@login_required(login_url='sign-in')
def news_home(request):
    categories = Category.objects.all()
    editors = Editor.objects.all().order_by('-date_of_update')
    return render(request, 'news.html', {'forms': editors, 'categories': categories})
    
@login_required(login_url='sign-in')
def news_by_category(request, pk):
    categories = Category.objects.all()
    category = get_object_or_404(Category, id=pk)
    print(category)
    editors = Editor.objects.filter(categories=category).order_by('-date_of_update')
    return render(request, 'news.html', {'forms': editors, 'categories': categories, 'selected_category': category})


@login_required(login_url='sign-in')
def news_detail(request, pk):
    news_item = get_object_or_404(Editor, pk=pk)
    language = request.GET.get('lang', 'en')
    
    try:
        if language != 'en':
            translation = get_or_create_translation(news_item, language)
            context = {
                'news_item': news_item,
                'translation': translation,
                'current_language': language,
                'available_languages': Translation.LANGUAGE_CHOICES
            }
        else:
            context = {
                'news_item': news_item,
                'current_language': 'en',
                'available_languages': Translation.LANGUAGE_CHOICES
            }
        
        return render(request, 'news_detail.html', context)
    except Exception as e:
        logger.error(f"Error in news_detail view: {str(e)}")
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('news')

@login_required(login_url='sign-in')
def translate_news(request, pk):
    if request.method == 'POST':
        language = request.POST.get('language')
        news_item = get_object_or_404(Editor, pk=pk)
        
        logger.info(f"Translation request for news {pk} to language {language}")
        logger.info(f"News item details - Title: {news_item.title[:50]}...")
        
        try:
            translation = get_or_create_translation(news_item, language)
            
            # Check if translation was successful
            if translation:
                logger.info(f"Translation object created/retrieved for news {pk}")
                if translation.translated_title and translation.translated_content:
                    logger.info(f"Translation successful for news {pk} to language {language}")
                    return JsonResponse({
                        'success': True,
                        'translated_title': translation.translated_title,
                        'translated_subtitle': translation.translated_subtitle,
                        'translated_content': translation.translated_content
                    })
                else:
                    error_msg = "Translation was created but content is empty"
                    logger.error(error_msg)
                    return JsonResponse({
                        'success': False,
                        'error': error_msg
                    })
            else:
                error_msg = "Translation service failed to create translation object"
                logger.error(error_msg)
                return JsonResponse({
                    'success': False,
                    'error': error_msg
                })
        except Exception as e:
            error_msg = f"Translation error: {str(e)}"
            logger.error(error_msg)
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(traceback.format_exc())
            return JsonResponse({
                'success': False,
                'error': error_msg
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})






    
