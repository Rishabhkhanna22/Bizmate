from hiring.helpers.authentication import _signup
from hiring.helpers.authorisation import (
    redirect_if_user_logged_in, redirect_if_user_is_admin, redirect_if_user_not_admin,
    redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_is_jobseeker,
    UserIsAuthenticatedMixin,
    UserIsJobseekerMixin, UserIsNotJobseekerMixin,
    UserIsEmployerMixin, UserIsNotEmployerMixin, UserIsAdminMixin
)
from hiring.helpers.recommendation import recommend_employers, recommend_jobs, recommend_jobseekers
from hiring.helpers.admin import get_sector_counts, get_company_counts, log_admin_action
from hiring.helpers.chatbot import get_chatbot_response
