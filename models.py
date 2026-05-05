from django.conf import settings
from django.db import models


class Category(models.TextChoices):
    CHIPUKIZI = 'CHIPUKIZI', 'Chipukizi'
    MWAMBA = 'MWAMBA', 'Mwamba'
    JASIRI = 'JASIRI', 'Jasiri'
    BAND = 'BAND', 'Band'


class Gender(models.TextChoices):
    BOYS = 'BOYS', 'Boys'
    GIRLS = 'GIRLS', 'Girls'
    MALE = 'MALE', 'Male'
    FEMALE = 'FEMALE', 'Female'
    MIXED = 'MIXED', 'Mixed'
    NOT_APPLICABLE = 'NA', 'Not applicable'


class Subcategory(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices)
    code_prefix = models.CharField(max_length=10, help_text='Example: CB, CGD, CBS, JMB')
    is_band = models.BooleanField(default=False)

    class Meta:
        ordering = ['category', 'name']
        unique_together = [('category', 'code_prefix')]

    def __str__(self):
        return f'{self.name} ({self.code_prefix})'


class Team(models.Model):
    code = models.CharField(max_length=20, unique=True, help_text='Example: CB001, CGD001, JMB001')
    name = models.CharField(max_length=160)
    category = models.CharField(max_length=20, choices=Category.choices)
    subcategory = models.ForeignKey(Subcategory, on_delete=models.PROTECT, related_name='teams')
    region = models.CharField(max_length=120, blank=True)
    school_or_group = models.CharField(max_length=160, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'code']

    def __str__(self):
        return f'{self.code} - {self.name}'

    @property
    def ranking_category(self):
        return Category.BAND if self.subcategory.is_band else self.category


class CompetitionDay(models.Model):
    number = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return self.name or f'Day {self.number}'


class ActivityType(models.TextChoices):
    MORNING_INSPECTION = 'MORNING_INSPECTION', 'Morning Inspection'
    BASE = 'BASE', 'Base'
    PROJECT = 'PROJECT', 'Project'
    OTHER = 'OTHER', 'Other'


class CompetitionActivity(models.Model):
    day = models.ForeignKey(CompetitionDay, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=30, choices=ActivityType.choices)
    name = models.CharField(max_length=120, blank=True)
    max_points = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['day__number', 'activity_type', 'id']
        unique_together = [('day', 'activity_type', 'name')]

    def __str__(self):
        label = self.name or self.get_activity_type_display()
        return f'{label} {self.day.number}'


class AssessorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=120, blank=True)
    assigned_activities = models.ManyToManyField(CompetitionActivity, blank=True)

    def __str__(self):
        return self.display_name or self.user.get_full_name() or self.user.username


class Score(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='scores')
    activity = models.ForeignKey(CompetitionActivity, on_delete=models.CASCADE, related_name='scores')
    assessor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='scores_given')
    points = models.DecimalField(max_digits=6, decimal_places=2)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = [('team', 'activity', 'assessor')]

    def __str__(self):
        return f'{self.team.code} - {self.activity}: {self.points}'
