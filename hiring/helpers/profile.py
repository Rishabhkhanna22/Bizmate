import fitz


def parse_cv(jobseeker):
    # Extracts data from a jobseeker's CV 
    if jobseeker.cv_file:
        try:
            doc = fitz.open(jobseeker.cv_file.path) 
            extracted_text = "\n".join([page.get_text() for page in doc]) 
            jobseeker.parsed_cv_data = extracted_text  
            jobseeker.save() 
            print(f"Parsed CV for {jobseeker.user.username}")
        except Exception as e:
            print(f"Error parsing CV: {e}")
