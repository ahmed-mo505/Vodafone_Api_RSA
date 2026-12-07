from django.shortcuts import render
from django.http.response import JsonResponse

from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response
from .serializers import CustomerSerializer, PlanSerializer, SubscriptionSerializer

from .models import Customer , Plan , Subscription

# 1: FBV --> function based view

#  (1) static data no models no restframework
def FBV(request):
    customers = [
        {
            'id': 1,
            'name': "ali",
            'phone': "010010001000"
        },
        {
            'id': 2,
            'name': "fawzy",
            'phone': "0121212121212"
        }
    ]
    return JsonResponse(customers, safe=False)

#  (2) data from models no restframework
def get_all_customers(request):
    data = Customer.objects.all()
    response = {
        'customers' : list(data.values())
    }
    
    return JsonResponse(response)

# get by name
def get_customer_by_name(request, name):
    
    data = Customer.objects.filter(name = name)
    
    response = {
        'customer' : list(data.values())
    }
    
    return JsonResponse(response)


def get_all_plans(request):
    data = Plan.objects.all()
    response = {
        'plan' : list(data.values())
    }
    
    return JsonResponse(response)

# get , post
# pk query , put , delete


# FBV (get and post)
#5
# get , post
@api_view(['GET','POST'])
def FBV_get_post_customer(request):
    
    #get
    if request.method == 'GET':
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers , many=True)
        return Response(serializer.data)
        
    #post
    if request.method == 'POST':
        deserializer = CustomerSerializer(data = request.data)
        if deserializer.is_valid():
            deserializer.save()
            return Response(deserializer.data ,status= status.HTTP_201_CREATED)
        return Response(status= status.HTTP_400_BAD_REQUEST)



# getby put delete
@api_view(['GET', 'PUT', 'DELETE'])
def FBV_getby_put_delete_customer(request, pk):

    try:
        customer = Customer.objects.get(pk=pk)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    # GET
    if request.method == 'GET':
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)

    # PUT
    elif request.method == 'PUT':
        serializer = CustomerSerializer(customer, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE
    elif request.method == 'DELETE':
        customer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    


#Mixins GET POST
from rest_framework import generics, mixins

class Mixins_Customer_List(mixins.ListModelMixin,mixins.CreateModelMixin,generics.GenericAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

#Generics

# Get all plans + Create new plan
class PlanListCreate(generics.ListCreateAPIView):

    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    
# Get plan by ID + Update + Delete
class PlanDetail(generics.RetrieveUpdateDestroyAPIView):

    queryset = Plan.objects.all()
    serializer_class = PlanSerializer


#Viewsets
from rest_framework import viewsets
from rest_framework.authentication import BasicAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated

class SubscriptionViewSet(viewsets.ModelViewSet):

    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    
    # authentication_classes = [BasicAuthentication]
    # permission_classes = [IsAuthenticated]

#----------------------------------------------------------------------------
from decimal import Decimal, InvalidOperation

from django.shortcuts import get_object_or_404
from django.db import IntegrityError
#Vodafone apis

#1- Create and list customers and plans. Done

#2-Subscribe a customer to a plan.
@api_view(['POST'])
def subscribe_customer(request):

    customer_id = request.data.get('customer')
    plan_id = request.data.get('plan')

    customer = get_object_or_404(Customer, pk=customer_id)
    plan = get_object_or_404(Plan, pk=plan_id)

    # Check if the customer already subscribed
    if Subscription.objects.filter(
        customer=customer,
        plan=plan
    ).exists():

        return Response(
            {'error': 'Customer already subscribed to this plan'},
            status=status.HTTP_400_BAD_REQUEST
        )

    deserializer = SubscriptionSerializer(data=request.data)

    if deserializer.is_valid():
        deserializer.save(is_paid=False)

        return Response(
            deserializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        deserializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

#3-Pay for a subscription.
@api_view(['PUT'])
def pay_subscription(request, pk):

    subscription = get_object_or_404(Subscription, pk=pk)

    subscription.is_paid = True
    subscription.save()

    return Response(
        {'message': 'Payment successful'},
        status=status.HTTP_200_OK
    )

#4-Cancel a subscription.
@api_view(['PUT'])
def cancel_subscription(request, pk):

    subscription = get_object_or_404(Subscription, pk=pk)

    if not subscription.is_paid:
        return Response(
            {'error': 'Subscription is not active'},
            status=status.HTTP_400_BAD_REQUEST
        )

    subscription.is_paid = False
    subscription.save()

    return Response(
        {'message': 'Subscription cancelled successfully'},
        status=status.HTTP_200_OK
    )



#5- List the subscribers of a specific plan.
@api_view(['GET'])
def plan_subscribers(request, pk):

    plan = get_object_or_404(Plan, pk=pk)

    customers = Customer.objects.filter(
        subscriptions__plan=plan,
        #subscriptions__is_paid=True
    ).distinct()

    serializer = CustomerSerializer(customers, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


#6- List customers who have not yet paid.
@api_view(['GET'])
def unpaid_customers(request):

    customers = Customer.objects.filter(
        subscriptions__is_paid=False
    ).distinct()

    serializer = CustomerSerializer(customers, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)