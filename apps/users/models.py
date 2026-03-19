from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model.  Extending AbstractUser now means we can add
    fields later (e.g. plan tier, API key) without a painful migration.
    No extra fields needed for this project beyond what Django provides.
    """
    email = models.EmailField(unique=True)

    # Use email as the login field
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email