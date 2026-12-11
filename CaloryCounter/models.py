from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class Profile(models.Model):
    GENDERS = (
        ('Male', 'Male'),
        ('Female', 'Female'),
    )
    ACTIVITY = (
        ('1.2', 'Little or no exercise'),
        ('1.375', 'Light exercise (1-3 days a week)'),
        ('1.55', 'Moderate exercise (3-5 days a week)'),
        ('1.725', 'Hard exercise (6-7 days a week)'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    age = models.IntegerField(validators=[MinValueValidator(1)])
    gender = models.CharField(max_length=10, choices=GENDERS)
    height = models.FloatField(validators=[MinValueValidator(1)])   
    weight = models.FloatField(validators=[MinValueValidator(1)])  
    activity = models.CharField(max_length=10, choices=ACTIVITY)

    def bmr(self):
        if self.gender == 'Male':
            result = 66.47 + (13.75 * self.weight) + (5.003 * self.height) - (6.755 * self.age)
        else:
            result = 655.1 + (9.563 * self.weight) + (1.850 * self.height) - (4.676 * self.age)
        return round(result)

    def daily_calories(self):
        return round(self.bmr() * float(self.activity))

    def __str__(self):
        return self.name


class FoodEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=100)
    calories = models.IntegerField(validators=[MinValueValidator(1)])
    date = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f'{self.item_name} ({self.calories})'
