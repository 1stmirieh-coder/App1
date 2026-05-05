from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from competition.models import AssessorProfile, Category, CompetitionActivity, CompetitionDay, ActivityType, Subcategory, Team


class Command(BaseCommand):
    help = 'Create sample data for demo/testing.'

    def handle(self, *args, **options):
        # Days and activities
        for day_no in [1, 2, 3]:
            day, _ = CompetitionDay.objects.get_or_create(number=day_no, defaults={'name': f'Day {day_no}'})
            for activity_type in [ActivityType.MORNING_INSPECTION, ActivityType.BASE, ActivityType.PROJECT]:
                CompetitionActivity.objects.get_or_create(day=day, activity_type=activity_type, name='', defaults={'max_points': 100})

        subcats = [
            ('Chipukizi Boys', Category.CHIPUKIZI, 'CB', False),
            ('Chipukizi Girls', Category.CHIPUKIZI, 'CG', False),
            ('Chipukizi Boys Drills', Category.CHIPUKIZI, 'CBD', False),
            ('Chipukizi Girls Drills', Category.CHIPUKIZI, 'CGD', False),
            ('Chipukizi Boys Special', Category.CHIPUKIZI, 'CBS', False),
            ('Mwamba Boys', Category.MWAMBA, 'MB', False),
            ('Mwamba Girls', Category.MWAMBA, 'MG', False),
            ('Mwamba Boys Drills', Category.MWAMBA, 'MBD', False),
            ('Mwamba Girls Drills', Category.MWAMBA, 'MGD', False),
            ('Jasiri Boys', Category.JASIRI, 'JB', False),
            ('Jasiri Girls', Category.JASIRI, 'JG', False),
            ('Jasiri Male Band', Category.BAND, 'JMB', True),
            ('Mwamba Male Band', Category.BAND, 'MMB', True),
            ('Chipukizi Girls Band', Category.BAND, 'CGB', True),
        ]
        created = {}
        for name, category, prefix, is_band in subcats:
            obj, _ = Subcategory.objects.get_or_create(category=category, code_prefix=prefix, defaults={'name': name, 'is_band': is_band})
            created[prefix] = obj

        sample_teams = [
            ('CB001', 'Chipukizi Boys Team 1', Category.CHIPUKIZI, 'CB'),
            ('CG001', 'Chipukizi Girls Team 1', Category.CHIPUKIZI, 'CG'),
            ('MB001', 'Mwamba Boys Team 1', Category.MWAMBA, 'MB'),
            ('JG001', 'Jasiri Girls Team 1', Category.JASIRI, 'JG'),
            ('JMB001', 'Jasiri Male Band 1', Category.BAND, 'JMB'),
            ('MMB001', 'Mwamba Male Band 1', Category.BAND, 'MMB'),
        ]
        for code, name, category, prefix in sample_teams:
            Team.objects.get_or_create(code=code, defaults={'name': name, 'category': category, 'subcategory': created[prefix]})

        admin, _ = User.objects.get_or_create(username='admin', defaults={'is_staff': True, 'is_superuser': True})
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password('admin12345')
        admin.save()

        assessor, _ = User.objects.get_or_create(username='assessor', defaults={'first_name': 'Demo', 'last_name': 'Assessor'})
        assessor.set_password('assessor12345')
        assessor.save()
        profile, _ = AssessorProfile.objects.get_or_create(user=assessor, defaults={'display_name': 'Demo Assessor'})
        profile.assigned_activities.set(CompetitionActivity.objects.filter(day__number__lte=2))

        self.stdout.write(self.style.SUCCESS('Demo data created. Admin: admin/admin12345, Assessor: assessor/assessor12345'))
