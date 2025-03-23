from django.shortcuts import render
from hiring.helpers import UserIsAuthenticatedMixin
from django.views.generic.base import TemplateView

# View for FAQ chatbot page
def get_chatbot_response(user_input):
    # Define keyword-response pairs with variations
    keyword_responses = {
        'apply': {
            'keywords': ['apply', 'application', 'applications', 'applying'],
            'response': "To apply for a job, go to the job listing, click on the job title, and then click the 'Apply' button.",
        },
        'profile': {
            'keywords': ['profile', 'edit'],
            'response': "You can edit your profile by clicking on the arrow in the top right corner, then clicking 'Profile'.",
        },
        'login': {
            'keywords': ['login', 'log in', 'sign in', 'logon', 'log on'],
            'response': "To log in, click on 'Sign In' in the top-right corner of the page.",
        },
        'signup': {
            'keywords': ['signup', 'sign up', 'register', 'create account'],
            'response': "To sign up, click on 'Sign In' in the top-right corner and then select 'Sign up' at the bottom.",
        },
        'job': {
            'keywords': ['job', 'jobs', 'job listing', 'job listings'],
            'response': "You can browse job listings by clicking on 'Home' in the navigation bar to find recommended jobs or you can search for jobs by clicking on 'Search' in the navigation bar.",
        },
        'notification': {
            'keywords': ['notification', 'notifications', 'alert', 'alerts'],
            'response': "You can view your notifications by clicking on the bell icon in the top-right corner.",
        },
        'help': {
            'keywords': ['help', 'support', 'assistance'],
            'response': "If you need further assistance, please contact our support team at support@bizmate.com.",
        },
    }

    user_input = user_input.strip().lower()

    # Collect all matching responses
    matching_responses = []
    for keyword_data in keyword_responses.values():
        if any(keyword in user_input for keyword in keyword_data['keywords']):
            matching_responses.append(keyword_data['response'])

    # Generate a combined response if multiple keywords are found
    if matching_responses:
        return " ".join(matching_responses)
    else:
        return "I'm sorry, I don't understand your question. Please try rephrasing or contact our support team at support@bizmate.com."

class ChatbotView(UserIsAuthenticatedMixin, TemplateView):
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
        return {**super().get_context_data(**kwargs), "messages": messages}

