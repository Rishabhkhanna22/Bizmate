from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic import View, TemplateView

from hiring.models import Message, Conversation, Notification
from hiring.helpers import UserIsAuthenticatedMixin

"""View to list conversations of a user"""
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

"""View to show the messages of a conversation"""
class ConversationDetailView(UserIsAuthenticatedMixin, DetailView):
    model = Conversation
    template_name = 'conversation_detail.html'

    def get_other_user(self):
        return get_object_or_404(User, id=self.kwargs['user_id'])

    def get_queryset(self):
        other_user = self.get_other_user()
        return Conversation.objects.filter(participants=self.request.user).filter(participants=other_user)

    def get_object(self):
        conversation = self.get_queryset().first()
        if not conversation or self.request.user not in conversation.participants.all():
            raise PermissionDenied("You do not have permission to access this conversation.")

        # Mark message notifications as read
        Notification.objects.filter(
            recipient=self.request.user,
            type=Notification.MESSAGE,
            message__conversation=conversation,
            is_read=False
        ).update(is_read=True)

        return conversation

    def get_messages(self):
        return Message.objects.filter(conversation=self.object).order_by('timestamp')

    def get_context_data(self, **kwargs):
        return {
            **super().get_context_data(**kwargs),
            'messages': self.get_messages(),
            'other_user': self.get_other_user()
        }

"""View to send a message from one user to another"""
class SendMessageView(UserIsAuthenticatedMixin, View):
    model = Message

    def get_sender(self):
        return self.request.user

    def get_recipient(self):
        return get_object_or_404(User, id=self.kwargs['user_id'])

    def get_conversation(self, sender, recipient):
        conversation = Conversation.objects.filter(participants=sender).filter(participants=recipient).first()
        if not conversation:
            conversation = Conversation.objects.create()
            conversation.participants.set([sender, recipient])
        return conversation

    def post(self, request, *args, **kwargs):
        sender = self.get_sender()
        recipient = self.get_recipient()
        conversation = self.get_conversation(sender, recipient)

        if content := request.POST.get("content"):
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

    def get(self, request, *args, **kwargs):
        return render(request, "send_message.html", {
            "recipient": self.get_recipient(),
            "conversation": self.get_conversation(self.get_sender(), self.get_recipient())
        })

"""View for a user to start a conversation with another user"""
class StartConversationView(UserIsAuthenticatedMixin, TemplateView):
    template_name = "start_conversation.html"

    def get_query(self):
        return self.request.GET.get("query", "")

    def get_users(self):
        return User.objects.exclude(id=self.request.user.id).filter(username__icontains=self.get_query())

    def get_context_data(self, **kwargs):
        return {
            **super().get_context_data(**kwargs),
            "users": self.get_users()
        }
