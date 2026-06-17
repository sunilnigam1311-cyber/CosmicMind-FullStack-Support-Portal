from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ACADEMIC_CHOICES = [
        ('school', 'School Student'),
        ('college', 'College Student'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=100)
    academic_status = models.CharField(max_length=10, choices=ACADEMIC_CHOICES)
    standard_or_degree = models.CharField(max_length=100, help_text="e.g., 10th Standard or B.Tech")
    academic_year = models.CharField(max_length=50, help_text="e.g., 2026 or 1st Year")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return self.full_name

class IssueTopic(models.Model):
    keyword = models.CharField(max_length=100, unique=True, help_text="Lowercase keyword (e.g., 'parents-fight')")
    title = models.CharField(max_length=200, help_text="Friendly headline for the issue")

    def __str__(self):
        return self.title

class SolutionStrategy(models.Model):
    # The ForeignKey links MULTIPLE separate solution cards to ONE single topic above
    topic = models.ForeignKey(IssueTopic, on_delete=models.CASCADE, related_name='strategies')
    strategy_name = models.CharField(max_length=200, help_text="e.g., Immediate Physical Boundary")
    solution_text = models.TextField()

    def __str__(self):
        return f"{self.topic.title} - {self.strategy_name}"
    
    