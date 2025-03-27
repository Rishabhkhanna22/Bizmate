from django.views.generic.base import TemplateView

from hiring.helpers import UserIsJobseekerMixin, get_chatbot_response

"""View for rendering and handling the FAQ chatbot page"""
class ChatbotView(UserIsJobseekerMixin, TemplateView):
    """View for FAQ chatbot page."""
    template_name = "chatbot.html"

    def post(self, request, *args, **kwargs):
        """Handles POST requests. This is triggered when the user submits a message to the chatbot.
        It updates the context with chatbot messages and renders the updated page."""
        context = self.get_context_data(**kwargs)
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        """Builds the context for the template. If a POST request is made,
        it retrieves the user input, gets a chatbot response, and adds both to the messages."""
        messages = []

        # If the user has submitted a message
        if self.request.method == 'POST':
            user_input = self.request.POST.get('user_input', '')
            messages.append({'sender': 'user', 'text': user_input})

            # Get the chatbot's response
            response = get_chatbot_response(user_input)
            messages.append({'sender': 'bot', 'text': response})
        return {**super().get_context_data(**kwargs), "chatbot_messages": messages}
