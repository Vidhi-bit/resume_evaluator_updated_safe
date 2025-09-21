import google.generativeai as genai
import os
import json


GOOGLE_API_KEY = "AIzaSyClL_fpor-Ej-llwtefW3RqyePL3IYJbp8"
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel("gemini-2.0-flash")
else:
    model = None

def ask_gemini(prompt):
    if not model:
        return "[Gemini not configured]"
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Gemini API error: {str(e)}"

def process_resume_evaluation(resume_text, job_description):
    try:

        prompt = f"""
        Evaluate the following resume for the given job description.

        Resume:
        {resume_text}

        Job Description:
        {job_description}

        Return the output in the following format:

        JSON:
        {{
          "skill_match_score": "float between 0 and 100",
          "matched_keywords": [list of skills found in resume],
          "missing_keywords": [list of skills not found in resume],
          "categories": {{
            "Communication Skills": "short comment",
            "Technical Fit": "short comment",
            "Soft Skills": "short comment",
            "Work Experience Relevance": "short comment"
          }}
        }}

        Then provide a short human-readable summary below the JSON:
        """


        response_text = ask_gemini(prompt)


        try:
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1
            json_data = response_text[json_start:json_end]
            evaluation_result = json.loads(json_data)

            summary = response_text[json_end:].strip()
            evaluation_result["evaluation_summary"] = summary


            skill_score = float(evaluation_result.get("skill_match_score", 0))
            if skill_score < 80:
                keyword = '+'.join(job_description.split()[:3])
                evaluation_result["improvement_resources"] = {
                    "certification_courses": [
                        {
                            "title": "Top Udemy Course",
                            "description": "Explore top-rated Udemy courses tailored for your job profile.",
                            "link": f"https://www.udemy.com/courses/search/?src=ukw&q={keyword}"
                        },
                        {
                            "title": "Coursera Search Results",
                            "description": "Search through Coursera's most relevant courses for your job skills.",
                            "link": f"https://www.coursera.org/search?query={keyword}"
                        }
                    ],
                    "youtube_link": f"https://www.youtube.com/results?search_query=how+to+improve+skills+for+{keyword}",
                    "resume_examples": [
                        "https://novoresume.com/resume-templates",
                        "https://enhancv.com/resume-examples/"
                    ]
                }

            return evaluation_result

        except json.JSONDecodeError:
            return {"error": "Gemini API returned invalid JSON. Response:\n" + response_text}

    except Exception as e:
        return {"error": f"Gemini API error: {str(e)}"}