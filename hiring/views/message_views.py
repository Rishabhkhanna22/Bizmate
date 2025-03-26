from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Message, Conversation, Notification
from hiring.helpers import UserIsAuthenticatedMixin
from django.views.generic.list import ListView

class MessageListView(UserIsAuthenticatedMixin, ListView):
    model = Conversation
    template_name = "message_list.html"
    context_object_name = "conversations"
    ordering = "-created_at"

    def get_queryset(self):
        conversations = super().get_queryset().filter(participants=self.request.user)
        conversation_data = []
        for conversation in conversations:
            if other_user := conversation.participants.exclude(id=self.request.user.id).first():
                conversation_data.append({
                    "conversation": conversation,
                    "other_user": other_user
                })

        return conversation_data

@login_required
def conversation_detail(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    conversation = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()

    if not conversation:
        return HttpResponseForbidden("You do not have permission to access this conversation.")

    Notification.objects.filter(
        recipient=request.user,
        type=Notification.MESSAGE,
        message__conversation=conversation,
        is_read=False
    ).update(is_read=True)
    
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
            message = Message.objects.create(
                conversation=conversation,
                sender=sender,
                receiver=recipient,
                content=content
            )

            existing_notification = Notification.objects.filter(
                type=Notification.MESSAGE,
                recipient=recipient,
                is_read=False,
                message__conversation=conversation
            ).exists()

            if not existing_notification:
                Notification.objects.create(
                    type=Notification.MESSAGE,
                    recipient=recipient,
                    message=message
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
