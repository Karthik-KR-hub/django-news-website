from django.contrib import admin
from django.urls import path 
from django.urls import include
from django.conf import settings  
from django.conf.urls.static import static 
from editor import views
from editor.views import registerPage,loginpage,logoutuser
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('signup/',registerPage,name='sign-up'),
    path('signin/',loginpage,name='sign-in'),
    path('logout/',logoutuser,name='logout'),
    path('aboutus/',views.about,name='about-us'),
    path('service/',views.service,name='service'),
    path('contact/',views.contact,name='contact'),
    path('news/',views.news_home,name='news'),
    path('news/<int:pk>/', views.news_detail, name='news_detail'),
    path('news/<int:pk>/translate/', views.translate_news, name='translate_news'),
    path('news/category/<int:pk>/', views.news_by_category, name='news_by_category'),
]
