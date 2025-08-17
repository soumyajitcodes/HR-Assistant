import json
import logging
import re
from typing import List, Dict, Any

import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        genai.configure(api_key="")
        self.model = genai.GenerativeModel("gemini-2.5-pro")

    def evaluate_resume(self, resume_text: str, job_title: str, company_name: str,
                        required_skills: List[str], experience_level: str,
                        education_requirements: str) -> Dict[str, Any]:
        """
        Evaluate a resume using LLM for job fit assessment

        Args:
            resume_text: The resume content
            job_title: Target job title
            company_name: Company name
            required_skills: List of required skills
            experience_level: Required experience level
            education_requirements: Education requirements

        Returns:
            Dictionary containing evaluation results
        """
        try:
            prompt = self.create_resume_evaluation_prompt(
                resume_text, job_title, company_name, required_skills,
                experience_level, education_requirements
            )

            # response = self.client.chat.completions.create(
            response = self.model.generate_content(
                [
                    {
                        "parts": [
                            "You are an expert HR professional and recruiter. Evaluate resumes objectively and provide detailed feedback."],
                        "role": "model"
                    },
                    {
                        "parts": [prompt],
                        "role": "user"
                    }
                ]
            )

            # Parse the response and extract structured data
            evaluation_text = response.text
            return self.parse_resume_evaluation_response(evaluation_text)

        except Exception as e:
            logger.error(f"Error in resume evaluation: {e}")
            raise Exception(f"LLM evaluation failed: {str(e)}")

    def create_resume_evaluation_prompt(self, resume_text: str, job_title: str,
                                        company_name: str, required_skills: List[str],
                                        experience_level: str, education_requirements: str) -> str:
        """Create the prompt for resume evaluation"""
        return f"""
    Please evaluate this resume for the position of {job_title} at {company_name}.

    RESUME TEXT:
    {resume_text}

    JOB REQUIREMENTS:
    - Required Skills: {', '.join(required_skills)}
    - Experience Level: {experience_level}
    - Education: {education_requirements}

    Please provide a comprehensive evaluation in the following JSON format:
    {{
        "technical_skills_match": <score 1-10>,
        "experience_relevance": <score 1-10>,
        "education_fit": <score 1-10>,
        "overall_score": <average score 1-10 as an integer, no decimals>,
        "key_strengths": ["strength1", "strength2", "strength3"],
        "areas_of_concern": ["concern1", "concern2"],
        "recommendation": "RECOMMEND/REVIEW/REJECT",
        "reasoning": "Detailed explanation of the evaluation"
    }}

    Focus on:
    1. Technical skills alignment with requirements
    2. Relevant experience and achievements
    3. Educational background fit
    4. Overall candidate suitability
    5. Specific strengths and areas for improvement
    """

    def parse_resume_evaluation_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the LLM response for resume evaluation"""
        try:

            # Find JSON pattern in the response
            json_match = re.search(r'\{.*\\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed = json.loads(json_str)

                # Validate required fields
                required_fields = [
                    'technical_skills_match', 'experience_relevance', 'education_fit',
                    'overall_score', 'key_strengths', 'areas_of_concern',
                    'recommendation', 'reasoning'
                ]

                for field in required_fields:
                    if field not in parsed:
                        raise ValueError(f"Missing required field: {field}")

                    numeric_fields = [
                        'technical_skills_match',
                        'experience_relevance',
                        'education_fit',
                        'overall_score'
                    ]
                    for f in numeric_fields:
                        if f in parsed and isinstance(parsed[f], float):
                            parsed[f] = round(parsed[f])

                return parsed
            else:
                # Fallback parsing if JSON extraction fails
                return self.fallback_resume_parsing(response_text)

        except Exception as e:
            logger.warning(f"Failed to parse JSON response: {e}")
            return self.fallback_resume_parsing(response_text)

    def fallback_resume_parsing(self, response_text: str) -> Dict[str, Any]:
        """Fallback parsing for resume evaluation when JSON parsing fails"""
        # Extract scores using regex patterns

        # Default values
        result = {
            "technical_skills_match": 7,
            "experience_relevance": 7,
            "education_fit": 7,
            "overall_score": 7,
            "key_strengths": ["Good technical background", "Relevant experience"],
            "areas_of_concern": ["Limited information provided"],
            "recommendation": "REVIEW",
            "reasoning": "Evaluation based on available information. Manual review recommended."
        }

        # Try to extract scores
        score_pattern = r'(\d+)/10'
        scores = re.findall(score_pattern, response_text)
        if len(scores) >= 3:
            try:
                result["technical_skills_match"] = min(10, max(1, int(scores[0])))
                result["experience_relevance"] = min(10, max(1, int(scores[1])))
                result["education_fit"] = min(10, max(1, int(scores[2])))
                result["overall_score"] = (result["technical_skills_match"] +
                                           result["experience_relevance"] +
                                           result["education_fit"]) // 3
            except:
                pass

        return result

    def evaluate_resume_from_prompt(self, custom_prompt: str, resume_text: str,
                                    job_title: str, company_name: str,
                                    additional_context: str = "") -> Dict[str, Any]:
        """
        Evaluate a resume based on a custom prompt

        Args:
            custom_prompt: Custom prompt for resume evaluation
            resume_text: The resume content
            job_title: Target job title
            company_name: Company name
            additional_context: Additional context or evaluation criteria

        Returns:
            Dictionary containing evaluation results
        """
        try:
            prompt = self.create_custom_resume_evaluation_prompt(
                custom_prompt, resume_text, job_title, company_name, additional_context
            )

            response = self.model.generate_content(
                [
                    {
                        "role": "model",
                        "parts": "You are an expert HR professional and recruiter. Evaluate resumes based on custom criteria and provide detailed feedback."
                    },
                    {
                        "role": "user",
                        "parts": prompt
                    }
                ]
            )

            # Parse the response and extract structured data
            evaluation_text = response.text
            return self.parse_resume_evaluation_response(evaluation_text)

        except Exception as e:
            logger.error(f"Error in custom prompt resume evaluation: {e}")
            raise Exception(f"LLM evaluation failed: {str(e)}")

    def create_custom_resume_evaluation_prompt(self, custom_prompt: str, resume_text: str,
                                               job_title: str, company_name: str,
                                               additional_context: str) -> str:
        """Create a custom prompt for resume evaluation"""
        context_part = f"\nADDITIONAL EVALUATION CRITERIA:\n{additional_context}" if additional_context.strip() else ""

        return f"""
    {custom_prompt}

    RESUME TEXT:
    {resume_text}

    JOB DETAILS:
    - Title: {job_title}
    - Company: {company_name}{context_part}

    Please provide a comprehensive evaluation in the following JSON format:
    {{
        "technical_skills_match": <score 1-10>,
        "experience_relevance": <score 1-10>,
        "education_fit": <score 1-10>,
        "overall_score": <average score 1-10>,
        "key_strengths": ["strength1", "strength2", "strength3"],
        "areas_of_concern": ["concern1", "concern2"],
        "recommendation": "RECOMMEND/REVIEW/REJECT",
        "reasoning": "Detailed explanation of the evaluation",
        "custom_evaluation": "Evaluation based on custom criteria"
    }}

    Focus on:
    1. The specific criteria mentioned in the custom prompt
    2. Technical skills alignment with requirements
    3. Relevant experience and achievements
    4. Educational background fit
    5. Overall candidate suitability based on custom criteria
    6. Specific strengths and areas for improvement
    """

    def generate_job_description(self, job_title: str, company_name: str, industry: str,
                                 company_size: str, culture_description: str, location: str,
                                 department: str, level: str, key_responsibilities: List[str],
                                 required_skills: List[str], preferred_experience: str) -> Dict[str, Any]:
        """
        Generate a job description using LLM

        Args:
            job_title: Job title
            company_name: Company name
            industry: Industry
            company_size: Company size
            culture_description: Company culture
            location: Job location
            department: Department
            level: Job level
            key_responsibilities: Key responsibilities
            required_skills: Required skills
            preferred_experience: Preferred experience

        Returns:
            Dictionary containing generated job description
        """
        try:
            prompt = self.create_job_description_prompt(
                job_title, company_name, industry, company_size, culture_description,
                location, department, level, key_responsibilities, required_skills, preferred_experience
            )

            response = self.model.generate_content(
                [
                    {
                        "role": "model",
                        "parts": "You are an expert HR professional. Generate compelling and professional job descriptions."
                    },
                    {
                        "role": "user",
                        "parts": prompt
                    }
                ],

            )

            # Parse the response and extract structured data
            description_text = response.text
            return self.parse_job_description_response(description_text)

        except Exception as e:
            logger.error(f"Error in job description generation: {e}")
            raise Exception(f"LLM generation failed: {str(e)}")

    def create_job_description_prompt(self, job_title: str, company_name: str, industry: str,
                                      company_size: str, culture_description: str, location: str,
                                      department: str, level: str, key_responsibilities: List[str],
                                      required_skills: List[str], preferred_experience: str) -> str:
        """Create the prompt for job description generation"""
        return f"""
            Please generate a professional job description for the following position:

            JOB DETAILS:
            - Title: {job_title}
            - Company: {company_name}
            - Industry: {industry}
            - Company Size: {company_size}
            - Culture: {culture_description}
            - Location: {location}
            - Department: {department}
            - Level: {level}
            - Key Responsibilities: {', '.join(key_responsibilities)}
            - Required Skills: {', '.join(required_skills)}
            - Preferred Experience: {preferred_experience}
        
            Please provide the job description in the following JSON format:
            {{
                "job_summary": "Compelling job summary paragraph",
                "key_responsibilities": ["responsibility1", "responsibility2", "responsibility3", "responsibility4", "responsibility5"],
                "required_qualifications": ["qualification1", "qualification2", "qualification3", "qualification4", "qualification5"],
                "preferred_qualifications": ["preferred1", "preferred2", "preferred3"],
                "company_benefits": ["benefit1", "benefit2", "benefit3", "benefit4"],
                "application_instructions": "Clear instructions for candidates"
            }}
        
            Make the description:
            1. Engaging and professional
            2. Specific to the role and company
            3. Inclusive and welcoming
            4. Clear about expectations and requirements
            """

    def parse_job_description_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the LLM response for job description generation"""
        try:
            # Find JSON pattern in the response
            json_match = re.search(r'\{.*\\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed = json.loads(json_str)

                # Validate required fields
                required_fields = [
                    'job_summary', 'key_responsibilities', 'required_qualifications',
                    'preferred_qualifications', 'company_benefits', 'application_instructions'
                ]

                for field in required_fields:
                    if field not in parsed:
                        raise ValueError(f"Missing required field: {field}")

                return parsed
            else:
                # Fallback parsing if JSON extraction fails
                return self.fallback_job_description_parsing(response_text)

        except Exception as e:
            logger.warning(f"Failed to parse JSON response: {e}")
            return self.fallback_job_description_parsing(response_text)

    def fallback_job_description_parsing(self, response_text: str) -> Dict[str, Any]:
        """Fallback parsing for job description when JSON parsing fails"""
        # Default fallback response
        return {
            "job_summary": "We are seeking a qualified candidate for this position.",
            "key_responsibilities": [
                "Perform assigned duties",
                "Collaborate with team members",
                "Meet project objectives"
            ],
            "required_qualifications": [
                "Relevant experience",
                "Required skills",
                "Educational background"
            ],
            "preferred_qualifications": [
                "Additional certifications",
                "Industry experience"
            ],
            "company_benefits": [
                "Competitive salary",
                "Professional development",
                "Health benefits"
            ],
            "application_instructions": "Please submit your resume and cover letter."
        }

    def generate_job_description_from_prompt(self, custom_prompt: str, job_title: str,
                                             company_name: str, additional_context: str = "") -> Dict[str, Any]:
        """
        Generate a job description based on a custom prompt

        Args:
            custom_prompt: Custom prompt for job description generation
            job_title: Job title
            company_name: Company name
            additional_context: Additional context or requirements

        Returns:
            Dictionary containing generated job description
        """
        try:
            prompt = self.create_custom_job_description_prompt(
                custom_prompt, job_title, company_name, additional_context
            )

            response = self.model.generate_content(
                [
                    {
                        "role": "model",
                        "parts": "You are an expert HR professional. Generate compelling and professional job descriptions based on custom prompts."
                    },
                    {
                        "role": "user",
                        "parts": prompt
                    }
                ]
            )

            # Parse the response and extract structured data
            description_text = response.text
            return self.parse_job_description_response(description_text)

        except Exception as e:
            logger.error(f"Error in custom prompt job description generation: {e}")
            raise Exception(f"LLM generation failed: {str(e)}")

    def create_custom_job_description_prompt(self, custom_prompt: str, job_title: str,
                                             company_name: str, additional_context: str) -> str:
        """Create a custom prompt for job description generation"""
        context_part = f"\nADDITIONAL CONTEXT:\n{additional_context}" if additional_context.strip() else ""

        return f"""
    {custom_prompt}

    JOB DETAILS:
    - Title: {job_title}
    - Company: {company_name}{context_part}

    Please provide the job description in the following JSON format:
    {{
        "job_summary": "Compelling job summary paragraph",
        "key_responsibilities": ["responsibility1", "responsibility2", "responsibility3", "responsibility4", "responsibility5"],
        "required_qualifications": ["qualification1", "qualification2", "qualification3", "qualification4", "qualification5"],
        "preferred_qualifications": ["preferred1", "preferred2", "preferred3"],
        "company_benefits": ["benefit1", "benefit2", "benefit3", "benefit4"],
        "application_instructions": "Clear instructions for candidates"
    }}

    Make the description:
    1. Engaging and professional
    2. Specific to the role and company
    3. Inclusive and welcoming
    4. Clear about expectations and requirements
    5. Follow the custom prompt requirements closely
    """
