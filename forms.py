from django import forms
from .models import Score, Team


class ScoreForm(forms.ModelForm):
    team_code = forms.CharField(label='Team code', max_length=20)

    class Meta:
        model = Score
        fields = ['team_code', 'activity', 'points', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Brief comment explaining the score'}),
        }

    def __init__(self, *args, assessor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.assessor = assessor
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
        if assessor and hasattr(assessor, 'assessorprofile'):
            assigned = assessor.assessorprofile.assigned_activities.all()
            if assigned.exists():
                self.fields['activity'].queryset = assigned
        self.fields['team_code'].widget.attrs.update({'placeholder': 'Example: CB001'})

    def clean_team_code(self):
        code = self.cleaned_data['team_code'].strip().upper()
        try:
            self.cleaned_data['team'] = Team.objects.get(code=code, is_active=True)
        except Team.DoesNotExist:
            raise forms.ValidationError('No active team found with this code.')
        return code

    def clean_points(self):
        points = self.cleaned_data['points']
        activity = self.cleaned_data.get('activity')
        if activity and points > activity.max_points:
            raise forms.ValidationError(f'Maximum score for this activity is {activity.max_points}.')
        if points < 0:
            raise forms.ValidationError('Score cannot be negative.')
        return points

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.team = self.cleaned_data['team']
        obj.assessor = self.assessor
        if commit:
            obj.save()
        return obj
