"""
URL configuration for vodafone_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path , include
from API import views
from rest_framework.routers import DefaultRouter


from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from rest_framework.authtoken.views import obtain_auth_token

router = DefaultRouter()

router.register('subscriptions', views.SubscriptionViewSet)


urlpatterns = [
    path('admin/', admin.site.urls),

    path('FBV/', views.FBV),

    path('get_all_customers/', views.get_all_customers),
    path('get_all_plans/', views.get_all_plans),

    path('get_customer_by_name/<str:name>/', views.get_customer_by_name),

    #GET POST using restframework
    path('FBV_get_post_customer/', views.FBV_get_post_customer),
    
    #GET-PK PUT DELETE using restframework
    path('FBV_getby_put_delete_customer/<int:pk>/', views.FBV_getby_put_delete_customer),
    
    #GET POST using MIXINS
    path('Mixins_Customer_List/', views.Mixins_Customer_List.as_view()),
    
    # Generics
    path('plans/', views.PlanListCreate.as_view()),
    path('plans/<int:pk>/', views.PlanDetail.as_view()),
    
    
    #viewsets
    path('viewset/', include(router.urls)),
    
    
    # subscribe a customer to a plan
    path('FBV_subscribe_customer', views.subscribe_customer),
    
    #3-Pay for a subscription.
    path('pay_subscription/<int:pk>/', views.pay_subscription),
    
    #4-Cancel a subscription.
    path('cancel_subscription/<int:pk>/', views.cancel_subscription),
    
    #5- List the subscribers of a specific plan.
    path('plan_subscribers/<int:pk>/', views.plan_subscribers),
    
    #6- List customers who have not yet paid.
    path('unpaid_customers/', views.unpaid_customers),
    
    
    #login logout user
    path('api-auth', include('rest_framework.urls')),
    
    
    # Token auth
    path('api_token', obtain_auth_token),
    

    # Generate OpenAPI Schema
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    # Swagger UI
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # ReDoc UI
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

]