from django.views.generic.base import TemplateView

from hiring.helpers import UserIsJobseekerMixin, get_chatbot_response


class ChatbotView(UserIsJobseekerMixin, TemplateView):
    """View for FAQ chatbot page."""
    template_name = "chatbot.html"

    def post(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        messages = []
        if self.request.method == 'POST':
            user_input = self.request.POST.get('user_input', '')
            messages.append({'sender': 'user', 'text': user_input})

            # Get the chatbot's response
            response = get_chatbot_response(user_input)
            messages.append({'sender': 'bot', 'text': response})
        return {**super().get_context_data(**kwargs), "chatbot_messages": messages}
