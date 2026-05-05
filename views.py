from collections import defaultdict
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import redirect, render
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from .forms import ScoreForm
from .models import Category, CompetitionActivity, Score, Team


def build_rankings(group_by_subcategory=False):
    rows = []
    totals = Team.objects.filter(is_active=True).annotate(total=Sum('scores__points'), entries=Count('scores'))
    for team in totals:
        category = Category.BAND if team.subcategory.is_band else team.category
        key = team.subcategory.name if group_by_subcategory and not team.subcategory.is_band else category
        rows.append({
            'team': team,
            'category': category,
            'group': key,
            'subcategory': team.subcategory.name,
            'total': team.total or Decimal('0'),
            'entries': team.entries,
        })
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['group']].append(row)
    ranked = []
    for group, items in grouped.items():
        items.sort(key=lambda x: (x['total'], x['entries']), reverse=True)
        for index, item in enumerate(items, start=1):
            item['rank'] = index
            ranked.append(item)
    return sorted(ranked, key=lambda x: (str(x['group']), x['rank']))


@login_required
def dashboard(request):
    context = {
        'team_count': Team.objects.filter(is_active=True).count(),
        'score_count': Score.objects.count(),
        'activity_count': CompetitionActivity.objects.filter(is_active=True).count(),
        'latest_scores': Score.objects.select_related('team', 'activity', 'assessor')[:8],
        'top_teams': build_rankings()[:10],
    }
    return render(request, 'competition/dashboard.html', context)


@login_required
def score_create(request):
    if request.method == 'POST':
        form = ScoreForm(request.POST, assessor=request.user)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Score submitted successfully.')
                return redirect('score_create')
            except IntegrityError:
                messages.error(request, 'This assessor has already submitted a score for this team and activity.')
    else:
        form = ScoreForm(assessor=request.user)
    return render(request, 'competition/score_form.html', {'form': form})


@login_required
def score_list(request):
    scores = Score.objects.select_related('team', 'activity', 'assessor').all()
    category = request.GET.get('category')
    if category:
        scores = scores.filter(team__category=category)
    return render(request, 'competition/score_list.html', {'scores': scores, 'categories': Category.choices})


@login_required
def rankings(request):
    broad = build_rankings(group_by_subcategory=False)
    sub = build_rankings(group_by_subcategory=True)
    return render(request, 'competition/rankings.html', {'broad_rankings': broad, 'subcategory_rankings': sub})


@login_required
def export_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = 'All Scores'
    headers = ['Team Code', 'Team Name', 'Category', 'Subcategory', 'Activity', 'Assessor', 'Points', 'Comment', 'Submitted']
    ws.append(headers)
    for score in Score.objects.select_related('team', 'team__subcategory', 'activity', 'assessor'):
        ws.append([
            score.team.code,
            score.team.name,
            score.team.get_category_display(),
            score.team.subcategory.name,
            str(score.activity),
            score.assessor.get_full_name() or score.assessor.username,
            float(score.points),
            score.comment,
            score.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    ws2 = wb.create_sheet('Broad Rankings')
    ws2.append(['Rank', 'Group', 'Team Code', 'Team Name', 'Subcategory', 'Total Score', 'Entries'])
    for row in build_rankings(False):
        ws2.append([row['rank'], row['group'], row['team'].code, row['team'].name, row['subcategory'], float(row['total']), row['entries']])

    ws3 = wb.create_sheet('Subcategory Rankings')
    ws3.append(['Rank', 'Group', 'Team Code', 'Team Name', 'Category', 'Total Score', 'Entries'])
    for row in build_rankings(True):
        ws3.append([row['rank'], row['group'], row['team'].code, row['team'].name, row['category'], float(row['total']), row['entries']])

    for sheet in wb.worksheets:
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill('solid', fgColor='D9EAD3')
            cell.alignment = Alignment(horizontal='center')
        for col in sheet.columns:
            width = max(len(str(cell.value)) if cell.value is not None else 0 for cell in col) + 2
            sheet.column_dimensions[col[0].column_letter].width = min(width, 45)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="scout_competition_results.xlsx"'
    wb.save(response)
    return response
