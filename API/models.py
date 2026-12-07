from django.utils.http import MAX_URL_LENGTH
from django.db import models

# Create your models here.

class Customer(models.Model):
    name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=15, unique=True)

    def __str__(self):
        return f"{self.name} - {self.phone_number}"


class Plan(models.Model):
    name = models.CharField(max_length=100, unique=True)
    monthly_price = models.DecimalField(max_digits=8, decimal_places=2)
    data_mb = models.PositiveIntegerField(help_text="Data allowance in MB")

    def __str__(self):
        return f"{self.name} ({self.monthly_price} EGP)"


class Subscription(models.Model):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="subscriptions"
    )
    # A plan with subscriptions cannot be deleted (Rule 10)
    plan = models.ForeignKey(
        Plan, on_delete=models.PROTECT, related_name="subscriptions"
    )
    # Paid = actively subscribed, unpaid = not subscribed (Rules 5 and 6)
    is_paid = models.BooleanField(default=False)

    class Meta:
        # A customer cannot subscribe to the same plan twice (Rule 4)
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "plan"], name="unique_customer_plan"
            )
        ]

    @property
    def is_subscribed(self):
        return self.is_paid

    def __str__(self):
        status = "subscribed" if self.is_paid else "not subscribed"
        return f"{self.customer.name} -> {self.plan.name} ({status})"
    
