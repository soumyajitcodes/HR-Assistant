from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import logging
from llm_service import LLMService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="HR Optimization API",
    description="LLM-powered HR process optimization for resume screening and job description generation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LLM service
try:
    llm_service = LLMService()
    logger.info("LLM service initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize LLM service: {e}")
    llm_service = None


# Pydantic models
class ResumeEvaluationRequest(BaseModel):
    resume_text: str
    job_title: str
    company_name: str
    required_skills: List[str]
    experience_level: str
    education_requirements: str


class ResumeEvaluationResponse(BaseModel):
    technical_skills_match: int
    experience_relevance: int
    education_fit: int
    overall_score: int
    key_strengths: List[str]
    areas_of_concern: List[str]
    recommendation: str
    reasoning: str


class JobDescriptionRequest(BaseModel):
    job_title: str
    company_name: str
    industry: str
    company_size: str
    culture_description: str
    location: str
    department: str
    level: str
    key_responsibilities: List[str]
    required_skills: List[str]
    preferred_experience: str


class PromptBasedJobDescriptionRequest(BaseModel):
    custom_prompt: str
    job_title: str
    company_name: str
    additional_context: Optional[str] = ""


class PromptBasedResumeEvaluationRequest(BaseModel):
    custom_prompt: str
    resume_text: str
    job_title: str
    company_name: str
    additional_context: Optional[str] = ""


class JobDescriptionResponse(BaseModel):
    job_summary: str
    key_responsibilities: List[str]
    required_qualifications: List[str]
    preferred_qualifications: List[str]
    company_benefits: List[str]
    application_instructions: str


# Mock LLM responses for demonstration
def mock_resume_evaluation(request: ResumeEvaluationRequest) -> ResumeEvaluationResponse:
    """Mock LLM response for resume evaluation"""
    # In production, this would call an actual LLM API
    import random

    # Simulate LLM evaluation
    technical_score = random.randint(6, 10)
    experience_score = random.randint(5, 10)
    education_score = random.randint(7, 10)
    overall_score = (technical_score + experience_score + education_score) // 3

    strengths = [
        f"Strong {request.required_skills[0] if request.required_skills else 'technical'} skills",
        "Relevant industry experience",
        "Good educational background"
    ]

    concerns = [
        "Limited experience in some areas",
        "May need additional training"
    ] if overall_score < 8 else []

    recommendation = "RECOMMEND" if overall_score >= 8 else "REVIEW" if overall_score >= 6 else "REJECT"

    reasoning = f"Overall score of {overall_score}/10 based on technical skills ({technical_score}/10), experience ({experience_score}/10), and education ({education_score}/10)."
    reasoning += " [MOCK DATA - LLM service unavailable]"

    return ResumeEvaluationResponse(
        technical_skills_match=technical_score,
        experience_relevance=experience_score,
        education_fit=education_score,
        overall_score=overall_score,
        key_strengths=strengths,
        areas_of_concern=concerns,
        recommendation=recommendation,
        reasoning=reasoning
    )


def mock_job_description_generation(request: JobDescriptionRequest) -> JobDescriptionResponse:
    """Mock LLM response for job description generation"""
    # In production, this would call an actual LLM API

    job_summary = f"We are seeking a {request.level} {request.job_title} to join our {request.department} team at {request.company_name}. This role will be responsible for driving key initiatives and contributing to our company's success in the {request.industry} industry."

    responsibilities = [
        f"Lead {request.key_responsibilities[0] if request.key_responsibilities else 'key projects'} initiatives",
        "Collaborate with cross-functional teams",
        "Develop and implement strategic solutions",
        "Mentor junior team members",
        "Ensure high-quality deliverables"
    ]

    required_qualifications = [
        f"Bachelor's degree in relevant field",
        f"Minimum {request.level.lower()} level experience",
        f"Proficiency in {', '.join(request.required_skills[:3])}",
        "Strong communication skills",
        "Problem-solving abilities"
    ]

    preferred_qualifications = [
        "Advanced degree preferred",
        "Industry-specific certifications",
        "Leadership experience"
    ]

    company_benefits = [
        "Competitive salary and benefits",
        "Professional development opportunities",
        "Flexible work arrangements",
        "Health and wellness programs"
    ]

    application_instructions = f"Please submit your resume and cover letter through our careers portal. Include specific examples of your experience with {', '.join(request.required_skills[:2])}."

    # Add mock data marker
    job_summary += " [MOCK DATA - LLM service unavailable]"

    return JobDescriptionResponse(
        job_summary=job_summary,
        key_responsibilities=responsibilities,
        required_qualifications=required_qualifications,
        preferred_qualifications=preferred_qualifications,
        company_benefits=company_benefits,
        application_instructions=application_instructions
    )


def mock_prompt_based_resume_evaluation(request: PromptBasedResumeEvaluationRequest) -> ResumeEvaluationResponse:
    """Mock LLM response for prompt-based resume evaluation"""
    # In production, this would call an actual LLM API
    import random

    # Simulate LLM evaluation with custom prompt consideration
    technical_score = random.randint(6, 10)
    experience_score = random.randint(5, 10)
    education_score = random.randint(7, 10)
    overall_score = (technical_score + experience_score + education_score) // 3

    # Generate strengths based on custom prompt
    custom_prompt_lower = request.custom_prompt.lower()
    strengths = []

    if any(word in custom_prompt_lower for word in ['leadership', 'lead', 'manage']):
        strengths.append("Strong leadership potential demonstrated")
    if any(word in custom_prompt_lower for word in ['technical', 'skill', 'programming']):
        strengths.append("Solid technical foundation")
    if any(word in custom_prompt_lower for word in ['growth', 'learning', 'adapt']):
        strengths.append("Evidence of continuous learning")
    if any(word in custom_prompt_lower for word in ['culture', 'team', 'collaboration']):
        strengths.append("Good cultural fit indicators")
    if any(word in custom_prompt_lower for word in ['problem', 'solve', 'challenge']):
        strengths.append("Problem-solving abilities shown")

    # Add default strengths if none were added
    if not strengths:
        strengths = [
            f"Strong {request.job_title.lower()} background",
            "Relevant experience in the field",
            "Good educational foundation"
        ]

    concerns = [
        "Limited information in some areas",
        "May need additional context for full evaluation"
    ] if overall_score < 8 else []

    recommendation = "RECOMMEND" if overall_score >= 8 else "REVIEW" if overall_score >= 6 else "REJECT"

    # Generate reasoning that mentions the custom prompt
    reasoning = f"Evaluation based on custom criteria: '{request.custom_prompt[:100]}...'. Overall score of {overall_score}/10 based on technical skills ({technical_score}/10), experience ({experience_score}/10), and education ({education_score}/10)."

    # Add a note that this is mock data
    reasoning += " [MOCK DATA - LLM service unavailable]"

    return ResumeEvaluationResponse(
        technical_skills_match=technical_score,
        experience_relevance=experience_score,
        education_fit=education_score,
        overall_score=overall_score,
        key_strengths=strengths,
        areas_of_concern=concerns,
        recommendation=recommendation,
        reasoning=reasoning
    )


@app.get("/")
async def root():
    return {"message": "HR Optimization API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "HR Optimization API"}


@app.post("/evaluate-resume", response_model=ResumeEvaluationResponse)
async def evaluate_resume(request: ResumeEvaluationRequest):
    """Evaluate a resume for a specific job position"""
    try:
        # Validate input
        if not request.resume_text.strip():
            raise HTTPException(status_code=400, detail="Resume text cannot be empty")

        if not request.job_title.strip():
            raise HTTPException(status_code=400, detail="Job title cannot be empty")

        # Check if LLM service is available
        if llm_service is None:
            raise HTTPException(status_code=503,
                                detail="LLM service is not available. Please check your API configuration.")

        # Call real LLM service
        try:
            evaluation_data = llm_service.evaluate_resume(
                resume_text=request.resume_text,
                job_title=request.job_title,
                company_name=request.company_name,
                required_skills=request.required_skills,
                experience_level=request.experience_level,
                education_requirements=request.education_requirements
            )

            # Convert to response model
            evaluation = ResumeEvaluationResponse(
                technical_skills_match=evaluation_data["technical_skills_match"],
                experience_relevance=evaluation_data["experience_relevance"],
                education_fit=evaluation_data["education_fit"],
                overall_score=evaluation_data["overall_score"],
                key_strengths=evaluation_data["key_strengths"],
                areas_of_concern=evaluation_data["areas_of_concern"],
                recommendation=evaluation_data["recommendation"],
                reasoning=evaluation_data["reasoning"]
            )

            logger.info(f"Resume evaluation completed successfully for {request.job_title}")
            return evaluation

        except Exception as llm_error:
            logger.error(f"LLM evaluation failed: {llm_error}")
            # Fallback to mock evaluation if LLM fails
            logger.info("Falling back to mock evaluation")
            evaluation = mock_resume_evaluation(request)
            return evaluation

    except Exception as e:
        logger.error(f"Error in resume evaluation endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error evaluating resume: {str(e)}")


@app.post("/generate-job-description", response_model=JobDescriptionResponse)
async def generate_job_description(request: JobDescriptionRequest):
    """Generate a job description based on requirements"""
    try:
        # Validate input
        if not request.job_title.strip():
            raise HTTPException(status_code=400, detail="Job title cannot be empty")

        if not request.company_name.strip():
            raise HTTPException(status_code=400, detail="Company name cannot be empty")

        # Check if LLM service is available
        if llm_service is None:
            raise HTTPException(status_code=503,
                                detail="LLM service is not available. Please check your API configuration.")

        # Call real LLM service
        try:
            description_data = llm_service.generate_job_description(
                job_title=request.job_title,
                company_name=request.company_name,
                industry=request.industry,
                company_size=request.company_size,
                culture_description=request.culture_description,
                location=request.location,
                department=request.department,
                level=request.level,
                key_responsibilities=request.key_responsibilities,
                required_skills=request.required_skills,
                preferred_experience=request.preferred_experience
            )

            # Convert to response model
            job_description = JobDescriptionResponse(
                job_summary=description_data["job_summary"],
                key_responsibilities=description_data["key_responsibilities"],
                required_qualifications=description_data["required_qualifications"],
                preferred_qualifications=description_data["preferred_qualifications"],
                company_benefits=description_data["company_benefits"],
                application_instructions=description_data["application_instructions"]
            )

            logger.info(f"Job description generated successfully for {request.job_title}")
            return job_description

        except Exception as llm_error:
            logger.error(f"LLM generation failed: {llm_error}")
            # Fallback to mock generation if LLM fails
            logger.info("Falling back to mock generation")
            job_description = mock_job_description_generation(request)
            return job_description

    except Exception as e:
        logger.error(f"Error in job description generation endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating job description: {str(e)}")


@app.post("/generate-job-description-from-prompt", response_model=JobDescriptionResponse)
async def generate_job_description_from_prompt(request: PromptBasedJobDescriptionRequest):
    """Generate a job description based on a custom prompt"""
    try:
        # Validate input
        if not request.custom_prompt.strip():
            raise HTTPException(status_code=400, detail="Custom prompt cannot be empty")

        if not request.job_title.strip():
            raise HTTPException(status_code=400, detail="Job title cannot be empty")

        if not request.company_name.strip():
            raise HTTPException(status_code=400, detail="Company name cannot be empty")

        # Check if LLM service is available
        if llm_service is None:
            raise HTTPException(status_code=503,
                                detail="LLM service is not available. Please check your API configuration.")

        # Call real LLM service
        try:
            description_data = llm_service.generate_job_description_from_prompt(
                custom_prompt=request.custom_prompt,
                job_title=request.job_title,
                company_name=request.company_name,
                additional_context=request.additional_context
            )

            # Convert to response model
            job_description = JobDescriptionResponse(
                job_summary=description_data["job_summary"],
                key_responsibilities=description_data["key_responsibilities"],
                required_qualifications=description_data["required_qualifications"],
                preferred_qualifications=description_data["preferred_qualifications"],
                company_benefits=description_data["company_benefits"],
                application_instructions=description_data["application_instructions"]
            )

            logger.info(f"Custom prompt job description generated successfully for {request.job_title}")
            return job_description

        except Exception as llm_error:
            logger.error(f"LLM generation failed: {llm_error}")
            # For custom prompts, we can't fall back to mock data easily
            raise HTTPException(status_code=500, detail=f"LLM generation failed: {str(llm_error)}")

    except Exception as e:
        logger.error(f"Error in custom prompt job description generation endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating job description: {str(e)}")


@app.post("/evaluate-resume-from-prompt", response_model=ResumeEvaluationResponse)
async def evaluate_resume_from_prompt(request: PromptBasedResumeEvaluationRequest):
    """Evaluate a resume based on a custom prompt"""
    try:
        # Validate input
        if not request.custom_prompt.strip():
            raise HTTPException(status_code=400, detail="Custom prompt cannot be empty")

        if not request.resume_text.strip():
            raise HTTPException(status_code=400, detail="Resume text cannot be empty")

        if not request.job_title.strip():
            raise HTTPException(status_code=400, detail="Job title cannot be empty")

        if not request.company_name.strip():
            raise HTTPException(status_code=400, detail="Company name cannot be empty")

        # Check if LLM service is available
        if llm_service is None:
            raise HTTPException(status_code=503,
                                detail="LLM service is not available. Please check your API configuration.")

        # Call real LLM service
        try:
            evaluation_data = llm_service.evaluate_resume_from_prompt(
                custom_prompt=request.custom_prompt,
                resume_text=request.resume_text,
                job_title=request.job_title,
                company_name=request.company_name,
                additional_context=request.additional_context
            )

            # Convert to response model
            evaluation = ResumeEvaluationResponse(
                technical_skills_match=evaluation_data["technical_skills_match"],
                experience_relevance=evaluation_data["experience_relevance"],
                education_fit=evaluation_data["education_fit"],
                overall_score=evaluation_data["overall_score"],
                key_strengths=evaluation_data["key_strengths"],
                areas_of_concern=evaluation_data["areas_of_concern"],
                recommendation=evaluation_data["recommendation"],
                reasoning=evaluation_data["reasoning"]
            )

            logger.info(f"Custom prompt resume evaluation completed successfully for {request.job_title}")
            return evaluation

        except Exception as llm_error:
            logger.error(f"LLM evaluation failed: {llm_error}")
            # Fallback to mock evaluation if LLM fails
            logger.warning("LLM evaluation failed, falling back to mock data for custom prompt resume evaluation")
            evaluation = mock_prompt_based_resume_evaluation(request)
            return evaluation

    except Exception as e:
        logger.error(f"Error in custom prompt resume evaluation endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error evaluating resume: {str(e)}")


@app.get("/api-info")
async def api_info():
    """Get API information and available endpoints"""
    return {
        "title": "HR Optimization API",
        "version": "1.0.0",
        "endpoints": {
            "evaluate-resume": "POST /evaluate-resume - Evaluate resume for job fit",
            "evaluate-resume-from-prompt": "POST /evaluate-resume-from-prompt - Evaluate resume using custom prompt",
            "generate-job-description": "POST /generate-job-description - Generate job description",
            "generate-job-description-from-prompt": "POST /generate-job-description-from-prompt - Generate job description from custom prompt",
            "health": "GET /health - Health check endpoint",
            "llm-status": "GET /llm-status - Check LLM service status"
        },
        "description": "LLM-powered HR process optimization for resume screening and job description generation"
    }


@app.get("/llm-status")
async def llm_status():
    """Check the status of the LLM service"""
    if llm_service is None:
        return {
            "status": "unavailable",
            "message": "LLM service is not initialized. Check your API configuration.",
            "llm_model": None,
            "api_key_configured": False
        }

    return {
        "status": "available",
        "message": "LLM service is running",
        "llm_model": llm_service.model,
        "api_key_configured": bool(llm_service.api_key)
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
