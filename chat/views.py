from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from .models import PrivateRoom, Message
from django.contrib.auth import authenticate, login, logout

@login_required
def room_view(request, room_name):
    room = get_object_or_404(PrivateRoom, name=room_name)
    if not room.has_access(request.user):
        return HttpResponseForbidden("ဤအခန်းသို့ ဝင်ရောက်ခွင့် မရှိပါ။")
    messages = room.messages.all()
    return render(request, 'chat/room.html', {'room': room, 'messages': messages})

@login_required
@require_POST
def upload_voice_note(request, room_name):
    room = get_object_or_404(PrivateRoom, name=room_name)
    if not room.has_access(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)

    audio_file = request.FILES.get('voice')
    duration = request.POST.get('duration', '0:01')
    if not audio_file:
        return JsonResponse({'error': 'No audio file'}, status=400)

    msg = Message.objects.create(
        room=room,
        sender=request.user,
        voice_file=audio_file,
        duration=duration
    )
    return JsonResponse({
        'audio_url': msg.voice_file.url,
        'duration': msg.duration,
        'time': msg.timestamp.strftime('%I:%M %p')
    })

def login_view(request):
    next_url = request.GET.get('next') or request.POST.get('next') or '/room/ourchat/'
    error = None
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username', '').strip(), password=request.POST.get('password', ''))
        if user:
            login(request, user)
            return redirect(next_url)
        error = 'Username သို့မဟုတ် Password မှားနေပါသည်။'
    return render(request, 'chat/login.html', {'next': next_url, 'error': error})

def logout_view(request):
    logout(request)
    return redirect('/login/?next=/room/ourchat/')
