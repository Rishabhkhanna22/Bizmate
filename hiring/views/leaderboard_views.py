from django.shortcuts import render
from hiring.models import Leaderboard

def leaderboard_view(request):
    leaderboard = Leaderboard.objects.all().order_by('-points')
    return render(request, 'leaderboard.html', {'leaderboard': leaderboard})
