from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Message, Conversation


@login_required
def message_list(request):
    conversations = Conversation.objects.filter(participants=request.user)

    conversation_data = []
    for conversation in conversations:
        other_user = conversation.participants.exclude(id=request.user.id).first()
        if other_user:
            conversation_data.append({
                "conversation": conversation,
                "other_user": other_user
            })

    return render(request, 'message_list.html', {
        'conversations': conversation_data
        })

@login_required
def conversation_detail(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    conversation = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()
    
    if not conversation:
        return HttpResponseForbidden("You do not have permission to access this conversation.")
    
    messages = Message.objects.filter(conversation=conversation).order_by('timestamp')

    return render(request, 'conversation_detail.html', {
        'conversation': conversation, 
        'messages': messages,
        'other_user': other_user
        })

@login_required
def send_message(request, user_id):
    sender = request.user
    recipient = get_object_or_404(User, id=user_id)

    conversation = Conversation.objects.filter(participants=sender).filter(participants=recipient).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.set([sender, recipient])  

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(conversation=conversation, 
                                   sender=sender, 
                                   receiver=recipient,
                                   content=content, 
                                   )
            return redirect("message_detail", user_id=recipient.id)

    return render(request, "send_message.html", {
        "recipient": recipient, 
        "conversation": conversation
        })

@login_required
def start_conversation(request):
    query = request.GET.get("query", "")
    users = User.objects.exclude(id=request.user.id)

    if query:
        users = users.filter(username__icontains=query)

    return render(request, "start_conversation.html", {"users": users})