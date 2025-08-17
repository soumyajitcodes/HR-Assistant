from typing import List

import requests
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="HR Optimization Tool",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-card {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .warning-card {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
    }
    .danger-card {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)


def check_api_health():
    """Check if the backend API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def evaluate_resume(resume_text: str, job_title: str, company_name: str,
                    required_skills: List[str], experience_level: str, education_requirements: str):
    """Send resume evaluation request to backend"""
    try:
        payload = {
            "resume_text": resume_text,
            "job_title": job_title,
            "company_name": company_name,
            "required_skills": required_skills,
            "experience_level": experience_level,
            "education_requirements": education_requirements
        }

        response = requests.post(f"{API_BASE_URL}/evaluate-resume", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error evaluating resume: {str(e)}")
        return None


def generate_job_description(job_title: str, company_name: str, industry: str, company_size: str,
                             culture_description: str, location: str, department: str, level: str,
                             key_responsibilities: List[str], required_skills: List[str], preferred_experience: str):
    """Send job description generation request to backend"""
    try:
        payload = {
            "job_title": job_title,
            "company_name": company_name,
            "industry": industry,
            "company_size": company_size,
            "culture_description": culture_description,
            "location": location,
            "department": department,
            "level": level,
            "key_responsibilities": key_responsibilities,
            "required_skills": required_skills,
            "preferred_experience": preferred_experience
        }

        response = requests.post(f"{API_BASE_URL}/generate-job-description", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error generating job description: {str(e)}")
        return None


def generate_job_description_from_prompt(custom_prompt: str, job_title: str, company_name: str,
                                         additional_context: str = ""):
    """Send custom prompt job description generation request to backend"""
    try:
        payload = {
            "custom_prompt": custom_prompt,
            "job_title": job_title,
            "company_name": company_name,
            "additional_context": additional_context
        }

        response = requests.post(f"{API_BASE_URL}/generate-job-description-from-prompt", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error generating job description from prompt: {str(e)}")
        return None


def evaluate_resume_from_prompt(custom_prompt: str, resume_text: str, job_title: str, company_name: str,
                                additional_context: str = ""):
    """Send custom prompt resume evaluation request to backend"""
    try:
        payload = {
            "custom_prompt": custom_prompt,
            "resume_text": resume_text,
            "job_title": job_title,
            "company_name": company_name,
            "additional_context": additional_context
        }

        response = requests.post(f"{API_BASE_URL}/evaluate-resume-from-prompt", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Error evaluating resume from prompt: {str(e)}")
        return None


def main():
    # Header
    st.markdown('<h1 class="main-header">🏢 HR Optimization Tool</h1>', unsafe_allow_html=True)
    st.markdown("LLM-powered HR process optimization for resume screening and job description generation")

    # Check API health
    if not check_api_health():
        st.error("⚠️ Backend API is not running. Please start the FastAPI backend first.")
        st.info("To start the backend, run: `cd backend && python main.py`")
        return

    st.success("✅ Backend API is running successfully!")

    # Create tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["📋 Resume Screening", "🎯 Custom Resume Evaluation", "📝 Job Description Generator", "🎯 Custom Prompt Generator",
         "ℹ️ API Info"])

    # Tab 1: Resume Screening
    with tab1:
        st.header("Resume Evaluation")
        st.markdown("Evaluate candidate resumes against job requirements using AI-powered analysis.")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Job Requirements")
            job_title = st.text_input("Job Title", placeholder="e.g., Senior Software Engineer")
            company_name = st.text_input("Company Name", placeholder="e.g., TechCorp")
            experience_level = st.selectbox("Experience Level", ["Junior", "Mid-level", "Senior", "Executive"])
            education_requirements = st.text_input("Education Requirements",
                                                   placeholder="e.g., Bachelor's degree in Computer Science")

            st.subheader("Required Skills")
            skills_input = st.text_area("Skills (one per line)", placeholder="Python\nReact\nAWS\nSQL")
            required_skills = [skill.strip() for skill in skills_input.split('\n') if
                               skill.strip()] if skills_input else []

            if required_skills:
                st.write("**Skills to evaluate:**")
                for skill in required_skills:
                    st.write(f"• {skill}")

        with col2:
            st.subheader("Candidate Resume")
            resume_text = st.text_area("Paste resume text here", height=400,
                                       placeholder="Paste the candidate's resume text here...")

            if st.button("🚀 Evaluate Resume", type="primary", use_container_width=True):
                if not resume_text.strip():
                    st.error("Please paste resume text to evaluate.")
                elif not job_title.strip():
                    st.error("Please enter a job title.")
                elif not company_name.strip():
                    st.error("Please enter a company name.")
                else:
                    with st.spinner("Evaluating resume..."):
                        result = evaluate_resume(resume_text, job_title, company_name,
                                                 required_skills, experience_level, education_requirements)

                        if result:
                            # Check if this is a mock response by looking for the mock data marker
                            is_mock_response = "[MOCK DATA - LLM service unavailable]" in result.get('reasoning', '')

                            if is_mock_response:
                                st.warning("⚠️ LLM evaluation failed, showing mock data for demonstration purposes.")
                                st.info(
                                    "This is simulated data. Please check your LLM configuration if you want real AI-powered evaluation.")

                            st.success("Resume evaluation completed!")

                            # Display results
                            col1, col2, col3, col4 = st.columns(4)

                            with col1:
                                st.metric("Technical Skills", f"{result['technical_skills_match']}/10")

                            with col2:
                                st.metric("Experience", f"{result['experience_relevance']}/10")

                            with col3:
                                st.metric("Education", f"{result['education_fit']}/10")

                            with col4:
                                st.metric("Overall Score", f"{result['overall_score']}/10")

                            # Recommendation
                            if result['recommendation'] == "RECOMMEND":
                                st.markdown('<div class="metric-card success-card">', unsafe_allow_html=True)
                                st.success(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)
                            elif result['recommendation'] == "REVIEW":
                                st.markdown('<div class="metric-card warning-card">', unsafe_allow_html=True)
                                st.warning(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)
                            else:
                                st.markdown('<div class="metric-card danger-card">', unsafe_allow_html=True)
                                st.error(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)

                            # Detailed analysis
                            st.subheader("Detailed Analysis")

                            col1, col2 = st.columns(2)

                            with col1:
                                st.write("**Key Strengths:**")
                                for strength in result['key_strengths']:
                                    st.write(f"✅ {strength}")

                            with col2:
                                st.write("**Areas of Concern:**")
                                if result['areas_of_concern']:
                                    for concern in result['areas_of_concern']:
                                        st.write(f"⚠️ {concern}")
                                else:
                                    st.write("✅ No major concerns identified")

                            st.write("**Reasoning:**")
                            st.info(result['reasoning'])

    # Tab 2: Custom Resume Evaluation
    with tab2:
        st.header("Custom Prompt Resume Evaluation")
        st.markdown("Evaluate candidate resumes using your own custom prompts and evaluation criteria.")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Custom Evaluation Prompt")
            st.info(
                "💡 **Tip:** Write a detailed prompt describing how you want the resume to be evaluated. Be specific about criteria, focus areas, and evaluation style.")

            custom_prompt = st.text_area(
                "Your Custom Evaluation Prompt",
                height=200,
                placeholder="Example: Evaluate this resume focusing on leadership potential, problem-solving abilities, and cultural fit. Pay special attention to how the candidate handles challenges and demonstrates growth. Consider soft skills as important as technical skills.",
                help="Describe exactly how you want the resume to be evaluated",
                key="resume_eval_prompt"
            )

            st.subheader("Basic Information")
            job_title = st.text_input("Job Title", key="resume_eval_job_title",
                                      placeholder="e.g., Senior Software Engineer")
            company_name = st.text_input("Company Name", key="resume_eval_company_name", placeholder="e.g., TechCorp")

            st.subheader("Additional Evaluation Criteria (Optional)")
            additional_context = st.text_area(
                "Additional Context or Evaluation Criteria",
                key="resume_eval_context",
                height=100,
                placeholder="e.g., We value innovation, teamwork, and continuous learning. Remote work experience is a plus. Look for evidence of mentoring others."
            )

        with col2:
            st.subheader("Candidate Resume")
            resume_text = st.text_area("Paste resume text here", height=400,
                                       placeholder="Paste the candidate's resume text here...",
                                       key="resume_eval_resume")

            if st.button("🚀 Evaluate with Custom Prompt", type="primary", use_container_width=True,
                         key="evaluate_custom_resume"):
                if not custom_prompt.strip():
                    st.error("Please enter a custom evaluation prompt.")
                elif not resume_text.strip():
                    st.error("Please paste resume text to evaluate.")
                elif not job_title.strip():
                    st.error("Please enter a job title.")
                elif not company_name.strip():
                    st.error("Please enter a company name.")
                else:
                    with st.spinner("Evaluating resume with custom prompt..."):
                        result = evaluate_resume_from_prompt(custom_prompt, resume_text, job_title, company_name,
                                                             additional_context)

                        if result:
                            # Check if this is a mock response by looking for the mock data marker
                            is_mock_response = "[MOCK DATA - LLM service unavailable]" in result.get('reasoning', '')

                            if is_mock_response:
                                st.warning("⚠️ LLM evaluation failed, showing mock data for demonstration purposes.")
                                st.info(
                                    "This is simulated data. Please check your LLM configuration if you want real AI-powered evaluation.")

                            st.success("Custom prompt resume evaluation completed!")

                            # Display results
                            col1, col2, col3, col4 = st.columns(4)

                            with col1:
                                st.metric("Technical Skills", f"{result['technical_skills_match']}/10")

                            with col2:
                                st.metric("Experience", f"{result['experience_relevance']}/10")

                            with col3:
                                st.metric("Education", f"{result['education_fit']}/10")

                            with col4:
                                st.metric("Overall Score", f"{result['overall_score']}/10")

                            # Recommendation
                            if result['recommendation'] == "RECOMMEND":
                                st.markdown('<div class="metric-card success-card">', unsafe_allow_html=True)
                                st.success(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)
                            elif result['recommendation'] == "REVIEW":
                                st.markdown('<div class="metric-card warning-card">', unsafe_allow_html=True)
                                st.warning(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)
                            else:
                                st.markdown('<div class="metric-card danger-card">', unsafe_allow_html=True)
                                st.error(f"**Recommendation: {result['recommendation']}**")
                                st.markdown('</div>', unsafe_allow_html=True)

                            # Detailed analysis
                            st.subheader("Detailed Analysis")

                            col1, col2 = st.columns(2)

                            with col1:
                                st.write("**Key Strengths:**")
                                for strength in result['key_strengths']:
                                    st.write(f"✅ {strength}")

                            with col2:
                                st.write("**Areas of Concern:**")
                                if result['areas_of_concern']:
                                    for concern in result['areas_of_concern']:
                                        st.write(f"⚠️ {concern}")
                                else:
                                    st.write("✅ No major concerns identified")

                            st.write("**Reasoning:**")
                            st.info(result['reasoning'])

                            # Custom evaluation field if available
                            if 'custom_evaluation' in result:
                                st.write("**Custom Evaluation:**")
                                st.info(result['custom_evaluation'])

        # Add prompt examples and tips
        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Evaluation Prompt Examples")
            st.markdown("""
            **🎯 Leadership Focus:**
            "Evaluate this resume focusing on leadership potential, team management experience, and strategic thinking abilities."

            **🔧 Technical Depth:**
            "Assess technical skills depth, project complexity, and innovation in problem-solving approaches."

            **🌱 Growth Mindset:**
            "Look for evidence of continuous learning, skill development, and adaptability to new technologies."

            **🤝 Cultural Fit:**
            "Evaluate how well the candidate's values and work style align with our collaborative, fast-paced culture."

            **📊 Results-Oriented:**
            "Focus on quantifiable achievements, impact on business outcomes, and measurable results."
            """)

        with col2:
            st.subheader("Tips for Better Evaluation Prompts")
            st.markdown("""
            • **Be specific** about what you want to evaluate
            • **Mention focus areas** (technical vs. soft skills)
            • **Include company values** and culture
            • **Specify evaluation criteria** (leadership, innovation, etc.)
            • **Add any special requirements** or unique aspects
            • **Consider the role level** and expectations
            """)

    # Tab 3: Job Description Generator
    with tab3:
        st.header("Job Description Generator")
        st.markdown("Generate professional job descriptions using AI-powered content creation.")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Company Information")
            job_title = st.text_input("Job Title", key="jd_job_title", placeholder="e.g., Marketing Manager")
            company_name = st.text_input("Company Name", key="jd_company_name", placeholder="e.g., GrowthStart")
            industry = st.text_input("Industry", key="jd_industry", placeholder="e.g., Financial Technology")
            company_size = st.selectbox("Company Size",
                                        ["Startup (1-50)", "Small (51-200)", "Medium (201-1000)", "Large (1000+)"],
                                        key="jd_company_size")
            culture_description = st.text_area("Company Culture", key="jd_culture",
                                               placeholder="e.g., Fast-paced, innovative, collaborative")
            location = st.text_input("Location", key="jd_location", placeholder="e.g., San Francisco, CA")

            st.subheader("Role Details")
            department = st.text_input("Department", key="jd_department", placeholder="e.g., Marketing")
            level = st.selectbox("Level", ["Junior", "Mid-level", "Senior", "Executive"], key="jd_level")

            st.subheader("Key Responsibilities")
            responsibilities_input = st.text_area("Responsibilities (one per line)", key="jd_responsibilities",
                                                  placeholder="Lead digital marketing campaigns\nManage social media presence\nAnalyze marketing metrics")
            key_responsibilities = [resp.strip() for resp in responsibilities_input.split('\n') if
                                    resp.strip()] if responsibilities_input else []

            st.subheader("Required Skills")
            skills_input = st.text_area("Skills (one per line)", key="jd_skills",
                                        placeholder="Digital marketing\nSocial media management\nData analysis")
            required_skills = [skill.strip() for skill in skills_input.split('\n') if
                               skill.strip()] if skills_input else []

            preferred_experience = st.text_input("Preferred Experience", key="jd_experience",
                                                 placeholder="e.g., 3-5 years in digital marketing")

        with col2:
            st.subheader("Generated Job Description")

            if st.button("🚀 Generate Job Description", type="primary", use_container_width=True, key="generate_jd"):
                if not job_title.strip():
                    st.error("Please enter a job title.")
                elif not company_name.strip():
                    st.error("Please enter a company name.")
                else:
                    with st.spinner("Generating job description..."):
                        result = generate_job_description(job_title, company_name, industry, company_size,
                                                          culture_description, location, department, level,
                                                          key_responsibilities, required_skills, preferred_experience)

                        if result:
                            # Check if this is a mock response by looking for the mock data marker
                            is_mock_response = "[MOCK DATA - LLM service unavailable]" in result.get('job_summary', '')

                            if is_mock_response:
                                st.warning("⚠️ LLM generation failed, showing mock data for demonstration purposes.")
                                st.info(
                                    "This is simulated data. Please check your LLM configuration if you want real AI-powered generation.")

                            st.success("Job description generated successfully!")

                            # Display generated content
                            st.subheader("Job Summary")
                            st.write(result['job_summary'])

                            col1, col2 = st.columns(2)

                            with col1:
                                st.subheader("Key Responsibilities")
                                for i, responsibility in enumerate(result['key_responsibilities'], 1):
                                    st.write(f"{i}. {responsibility}")

                                st.subheader("Required Qualifications")
                                for i, qualification in enumerate(result['required_qualifications'], 1):
                                    st.write(f"{i}. {qualification}")

                            with col2:
                                st.subheader("Preferred Qualifications")
                                for i, qualification in enumerate(result['preferred_qualifications'], 1):
                                    st.write(f"{i}. {qualification}")

                                st.subheader("Company Benefits")
                                for i, benefit in enumerate(result['company_benefits'], 1):
                                    st.write(f"{i}. {benefit}")

                            st.subheader("Application Instructions")
                            st.info(result['application_instructions'])

                            # Download option
                            jd_text = f"""
{result['job_summary']}

Key Responsibilities:
{chr(10).join([f"• {resp}" for resp in result['key_responsibilities']])}

Required Qualifications:
{chr(10).join([f"• {qual}" for qual in result['required_qualifications']])}

Preferred Qualifications:
{chr(10).join([f"• {qual}" for qual in result['preferred_qualifications']])}

Company Benefits:
{chr(10).join([f"• {benefit}" for benefit in result['company_benefits']])}

Application Instructions:
{result['application_instructions']}
"""

                            st.download_button(
                                label="📥 Download Job Description",
                                data=jd_text,
                                file_name=f"{job_title.replace(' ', '_')}_Job_Description.txt",
                                mime="text/plain"
                            )

    # Tab 4: Custom Prompt Generator
    with tab4:
        st.header("Custom Prompt Job Description Generator")
        st.markdown("Generate job descriptions using your own custom prompts and requirements.")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Custom Prompt")
            st.info(
                "💡 **Tip:** Write a detailed prompt describing the type of job description you want. Be specific about tone, style, focus areas, and any special requirements.")

            custom_prompt = st.text_area(
                "Your Custom Prompt",
                height=200,
                placeholder="Example: Create a job description for a remote-first company that emphasizes work-life balance, diversity, and innovation. Focus on soft skills and cultural fit rather than just technical requirements. Make it sound exciting and inclusive.",
                help="Describe exactly how you want the job description to be written"
            )

            st.subheader("Basic Information")
            job_title = st.text_input("Job Title", key="cp_job_title", placeholder="e.g., Senior Data Scientist")
            company_name = st.text_input("Company Name", key="cp_company_name", placeholder="e.g., DataCorp")

            st.subheader("Additional Context (Optional)")
            additional_context = st.text_area(
                "Additional Context or Requirements",
                key="cp_context",
                height=100,
                placeholder="e.g., This is a startup environment, we need someone who can wear multiple hats, remote work is preferred, equity compensation available"
            )

            if st.button("🚀 Generate from Custom Prompt", type="primary", use_container_width=True, key="generate_cp"):
                if not custom_prompt.strip():
                    st.error("Please enter a custom prompt.")
                elif not job_title.strip():
                    st.error("Please enter a job title.")
                elif not company_name.strip():
                    st.error("Please enter a company name.")
                else:
                    with st.spinner("Generating job description from custom prompt..."):
                        result = generate_job_description_from_prompt(custom_prompt, job_title, company_name,
                                                                      additional_context)

                        if result:
                            # Check if this is a mock response by looking for the mock data marker
                            is_mock_response = "[MOCK DATA - LLM service unavailable]" in result.get('job_summary', '')

                            if is_mock_response:
                                st.warning("⚠️ LLM generation failed, showing mock data for demonstration purposes.")
                                st.info(
                                    "This is simulated data. Please check your LLM configuration if you want real AI-powered generation.")

                            st.success("Job description generated successfully from custom prompt!")

                            # Display generated content
                            st.subheader("Job Summary")
                            st.write(result['job_summary'])

                            col1, col2 = st.columns(2)

                            with col1:
                                st.subheader("Key Responsibilities")
                                for i, responsibility in enumerate(result['key_responsibilities'], 1):
                                    st.write(f"• {responsibility}")

                                st.subheader("Required Qualifications")
                                for i, qualification in enumerate(result['required_qualifications'], 1):
                                    st.write(f"• {qualification}")

                            with col2:
                                st.subheader("Preferred Qualifications")
                                for i, qualification in enumerate(result['preferred_qualifications'], 1):
                                    st.write(f"• {qualification}")

                                st.subheader("Company Benefits")
                                for i, benefit in enumerate(result['company_benefits'], 1):
                                    st.write(f"• {benefit}")

                            st.subheader("Application Instructions")
                            st.info(result['application_instructions'])

                            # Download option
                            jd_text = f"""
Custom Prompt Generated Job Description

Prompt: {custom_prompt}

Job Summary:
{result['job_summary']}

Key Responsibilities:
{chr(10).join([f"• {resp}" for resp in result['key_responsibilities']])}

Required Qualifications:
{chr(10).join([f"• {qual}" for qual in result['required_qualifications']])}

Preferred Qualifications:
{chr(10).join([f"• {qual}" for qual in result['preferred_qualifications']])}

Company Benefits:
{chr(10).join([f"• {benefit}" for benefit in result['company_benefits']])}

Application Instructions:
{result['application_instructions']}
"""

                            st.download_button(
                                label="📥 Download Custom Prompt Job Description",
                                data=jd_text,
                                file_name=f"{job_title.replace(' ', '_')}_Custom_Prompt_JD.txt",
                                mime="text/plain"
                            )

        with col2:
            st.subheader("Prompt Examples")
            st.markdown("""
            **🎯 Creative & Engaging:**
            "Write a job description that sounds exciting and innovative. Use modern language, emphasize growth opportunities, and make the company sound like an amazing place to work."

            **🏢 Corporate & Professional:**
            "Create a formal, professional job description suitable for a large corporation. Use traditional business language and emphasize stability and career progression."

            **🚀 Startup & Dynamic:**
            "Generate a job description for a fast-paced startup environment. Emphasize flexibility, rapid growth, and the opportunity to make a big impact."

            **🌍 Remote & Inclusive:**
            "Write an inclusive job description for a remote-first company. Emphasize work-life balance, diversity, and global collaboration opportunities."

            **🎨 Creative Industry:**
            "Create a job description for a creative role in the entertainment industry. Make it sound fun, artistic, and inspiring while maintaining professionalism."
            """)

            st.subheader("Tips for Better Prompts")
            st.markdown("""
            • **Be specific** about the tone and style you want
            • **Mention focus areas** (technical skills vs. soft skills)
            • **Include company culture** details
            • **Specify target audience** (recent graduates, experienced professionals, etc.)
            • **Add any special requirements** or unique aspects of the role
            """)

    # Tab 5: API Info
    with tab5:
        st.header("API Information")
        st.markdown("Information about the backend API endpoints and usage.")

        try:
            response = requests.get(f"{API_BASE_URL}/api-info")
            if response.status_code == 200:
                api_info = response.json()

                st.subheader(api_info['title'])
                st.write(f"**Version:** {api_info['version']}")
                st.write(f"**Description:** {api_info['description']}")

                st.subheader("Available Endpoints")
                for endpoint, description in api_info['endpoints'].items():
                    st.write(f"**{endpoint}:** {description}")

                st.subheader("API Base URL")
                st.code(API_BASE_URL)

                st.subheader("Test API Health")
                if st.button("🔍 Check API Health"):
                    health_response = requests.get(f"{API_BASE_URL}/health")
                    if health_response.status_code == 200:
                        st.success("✅ API is healthy!")
                        st.json(health_response.json())
                    else:
                        st.error("❌ API health check failed")

            else:
                st.error("Failed to retrieve API information")

        except Exception as e:
            st.error(f"Error connecting to API: {str(e)}")


if __name__ == "__main__":
    main()
