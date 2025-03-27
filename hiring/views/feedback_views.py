from django.shortcuts import render
from django.http import HttpResponse
import openai
import os
from hiring.models import Jobseeker

# Set the OpenAI API key from environment variables
openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_feedback(resume_text, job_title):
    prompt = f"""
    Analyze this resume for the job title '{job_title}' and provide structured feedback.
    Respond in this format:

    Strengths:
    - (List key strengths)

    Weaknesses:
    - (List key weaknesses)

    Improvements:
    - (Give direct suggestions)

    Resume:
    {resume_text}
    """

    # Use OpenAI to generate response using text-davinci-003 model
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=600
    )

    return response['choices'][0]['text']

def resume_feedback(request):
    """View that handles POST requests to generate and return resume feedback.
    Requires jobseeker_id and job_title in the POST body."""
    feedback_parts = {}

    if request.method == "POST":
        jobseeker_id = request.POST.get('jobseeker_id')
        job_title = request.POST.get('job_title', 'Any Job Title')

        try:
            # Fetch the jobseeker from DB
            jobseeker = Jobseeker.objects.get(id=jobseeker_id)
            resume_text = jobseeker.parsed_cv_data

            if not resume_text:
                return HttpResponse("No parsed resume data found", status=400)

            # Generate AI feedback from resume
            feedback = generate_feedback(resume_text, job_title)

            # Parse feedback into sections
            feedback_parts = {
                'strengths': feedback.split("Weaknesses:")[0],
                'weaknesses': feedback.split("Weaknesses:")[1].split("Improvements:")[0],
                'improvements': feedback.split("Improvements:")[1]
            }

        except Jobseeker.DoesNotExist:
            return HttpResponse("Jobseeker not found", status=404)

        except Exception as e:
            return HttpResponse("Error generating feedback. Please try again later.", status=500)

    return render(request, 'resume_feedback.html', {"feedback_parts": feedback_parts})
