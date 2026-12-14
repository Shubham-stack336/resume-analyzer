from __future__ import annotations

from typing import Dict, List

SKILLS_TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": ["python", "python3"],
        "JavaScript": ["javascript", "js", "ecmascript"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java"],
        "C++": ["c++", "cpp"],
        "C": ["c language", "c programming"],
        "C#": ["c#", "csharp"],
        "Go": ["golang", "go language"],
        "Rust": ["rust"],
        "SQL": ["sql", "t-sql", "pl/sql"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "Kotlin": ["kotlin"],
        "Swift": ["swift"],
        "R": ["r language", "r programming", "rstudio"],
        "Bash": ["bash", "shell scripting", "shell"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
    },
    "Frontend": {
        "React": ["react", "react.js", "reactjs"],
        "Next.js": ["next.js", "nextjs"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Angular": ["angular", "angularjs"],
        "Svelte": ["svelte", "sveltekit"],
        "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
        "Bootstrap": ["bootstrap"],
        "Redux": ["redux", "redux toolkit"],
        "Vite": ["vite"],
        "Webpack": ["webpack"],
        "Figma": ["figma"],
    },
    "Backend & APIs": {
        "FastAPI": ["fastapi"],
        "Django": ["django", "django rest framework", "drf"],
        "Flask": ["flask"],
        "Node.js": ["node.js", "nodejs", "node"],
        "Express.js": ["express", "express.js", "expressjs"],
        "Spring Boot": ["spring boot", "springboot", "spring"],
        "ASP.NET": ["asp.net", ".net", "dotnet"],
        "REST API": ["rest api", "restful", "rest apis", "restful apis"],
        "GraphQL": ["graphql"],
        "Microservices": ["microservices", "microservice"],
        "WebSockets": ["websocket", "websockets"],
        "gRPC": ["grpc"],
        "Celery": ["celery"],
        "Pydantic": ["pydantic"],
    },
    "AI, ML & Data Science": {
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning", "dl"],
        "NLP": ["nlp", "natural language processing"],
        "Computer Vision": ["computer vision", "cv"],
        "PyTorch": ["pytorch"],
        "TensorFlow": ["tensorflow"],
        "Keras": ["keras"],
        "Scikit-learn": ["scikit-learn", "sklearn"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "LangChain": ["langchain"],
        "LLM": ["llm", "llms", "large language model", "large language models"],
        "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
        "Hugging Face": ["hugging face", "huggingface", "transformers"],
        "OpenCV": ["opencv"],
        "Prompt Engineering": ["prompt engineering"],
        "Generative AI": ["generative ai", "genai", "gen ai"],
        "Feature Engineering": ["feature engineering"],
        "Data Science": ["data science"],
    },
    "Databases": {
        "PostgreSQL": ["postgresql", "postgres"],
        "MySQL": ["mysql"],
        "SQLite": ["sqlite"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "Elasticsearch": ["elasticsearch"],
        "DynamoDB": ["dynamodb"],
        "Firebase": ["firebase", "firestore"],
        "Supabase": ["supabase"],
        "FAISS": ["faiss"],
        "Pinecone": ["pinecone"],
        "ChromaDB": ["chromadb", "chroma"],
    },
    "DevOps & Cloud": {
        "Docker": ["docker", "dockerfile", "docker-compose"],
        "Kubernetes": ["kubernetes", "k8s"],
        "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda"],
        "Azure": ["azure", "microsoft azure"],
        "GCP": ["gcp", "google cloud", "google cloud platform"],
        "CI/CD": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
        "GitHub Actions": ["github actions"],
        "Jenkins": ["jenkins"],
        "Terraform": ["terraform"],
        "Linux": ["linux", "ubuntu"],
        "Nginx": ["nginx"],
        "Git": ["git"],
        "GitHub": ["github"],
    },
    "Data & Analytics": {
        "Power BI": ["power bi", "powerbi"],
        "Tableau": ["tableau"],
        "Excel": ["excel", "ms excel", "microsoft excel"],
        "Data Visualization": ["data visualization", "matplotlib", "seaborn", "plotly"],
        "ETL": ["etl", "data pipeline", "data pipelines"],
        "Apache Spark": ["spark", "apache spark", "pyspark"],
        "Airflow": ["airflow", "apache airflow"],
        "Statistics": ["statistics", "statistical analysis"],
        "A/B Testing": ["a/b testing", "ab testing"],
    },
    "Testing & Practices": {
        "Pytest": ["pytest"],
        "Unit Testing": ["unit testing", "unit tests", "jest", "mocha"],
        "Agile": ["agile", "scrum"],
        "System Design": ["system design", "distributed systems"],
        "OOP": ["oop", "object oriented programming", "object-oriented programming"],
        "DSA": ["dsa", "data structures", "algorithms"],
    },
    "Soft Skills": {
        "Leadership": ["leadership", "team lead", "led a team"],
        "Communication": ["communication", "stakeholder management"],
        "Problem Solving": ["problem solving", "problem-solving", "analytical thinking"],
        "Team Collaboration": ["collaboration", "teamwork", "cross-functional"],
        "Time Management": ["time management"],
        "Mentoring": ["mentoring", "mentorship"],
    },
}

ACTION_VERBS: List[str] = [
    "achieved", "architected", "automated", "built", "collaborated", "created",
    "decreased", "delivered", "deployed", "designed", "developed", "drove",
    "engineered", "enhanced", "established", "evaluated", "executed", "expanded",
    "improved", "implemented", "increased", "integrated", "launched", "led",
    "managed", "mentored", "migrated", "modeled", "optimized", "orchestrated",
    "pioneered", "produced", "reduced", "refactored", "researched", "resolved",
    "scaled", "spearheaded", "streamlined", "tested", "trained", "transformed",
]

ROLE_PROFILES: Dict[str, List[str]] = {
    "AI / ML Engineer": [
        "Python", "Machine Learning", "Deep Learning", "NLP", "PyTorch",
        "TensorFlow", "Scikit-learn", "Pandas", "NumPy", "LLM", "RAG",
        "LangChain", "Hugging Face", "Generative AI", "FastAPI",
    ],
    "Backend Python Developer": [
        "Python", "FastAPI", "Django", "Flask", "REST API", "PostgreSQL",
        "MySQL", "SQLite", "Redis", "Docker", "Pytest", "Git", "SQL",
    ],
    "Full Stack Developer": [
        "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Express.js",
        "Python", "FastAPI", "HTML", "CSS", "Tailwind CSS", "PostgreSQL",
        "MongoDB", "REST API", "Git", "Docker",
    ],
    "Frontend Developer": [
        "JavaScript", "TypeScript", "React", "Next.js", "Vue.js", "Angular",
        "HTML", "CSS", "Tailwind CSS", "Redux", "Vite", "Figma", "REST API",
    ],
    "Data Analyst / Data Scientist": [
        "Python", "SQL", "Pandas", "NumPy", "Machine Learning", "Power BI",
        "Tableau", "Excel", "Data Visualization", "Statistics", "ETL",
        "Scikit-learn", "A/B Testing",
    ],
    "DevOps / Cloud Engineer": [
        "Docker", "Kubernetes", "AWS", "Azure", "GCP", "CI/CD",
        "GitHub Actions", "Terraform", "Linux", "Nginx", "Python", "Bash", "Git",
    ],
}

SAMPLE_JOB_DESCRIPTIONS: List[Dict[str, str]] = [
    {
        "id": "ai-ml-engineer",
        "title": "AI / ML Engineer",
        "description": (
            "We are hiring an AI / ML Engineer to design, build, and deploy LLM-powered and machine learning applications. "
            "Required Skills: Strong proficiency in Python, Machine Learning, Deep Learning, NLP, PyTorch or TensorFlow, "
            "Scikit-learn, Pandas, and NumPy. Hands-on experience with LLM, RAG, LangChain, Hugging Face, and Prompt Engineering. "
            "Backend & Deployment: FastAPI, REST API, Docker, Vector DB / FAISS or Pinecone, PostgreSQL, and Git. "
            "Bonus: AWS or GCP deployment, CI/CD, and experience optimizing model latency and accuracy."
        ),
    },
    {
        "id": "full-stack-dev",
        "title": "Full Stack Developer (React + FastAPI/Node)",
        "description": (
            "Looking for a Full Stack Developer to build scalable web applications end-to-end. "
            "Frontend: JavaScript, TypeScript, React, Next.js, HTML, CSS, Tailwind CSS. "
            "Backend: Python (FastAPI or Django) or Node.js / Express.js, REST API, Authentication, Pydantic. "
            "Databases & DevOps: PostgreSQL, MongoDB, Redis, Docker, Git, GitHub Actions, Unit Testing, Agile collaboration."
        ),
    },
    {
        "id": "backend-python",
        "title": "Backend Python Engineer (FastAPI)",
        "description": (
            "Seeking a Backend Python Engineer to architect high-throughput APIs and data services. "
            "Must have: Python, FastAPI, Pydantic, SQL, PostgreSQL, Redis, REST API, Microservices, Pytest, and Docker. "
            "Experience with Celery, Linux, Nginx, AWS, and CI/CD pipelines is strongly preferred. "
            "Strong DSA, System Design, and problem solving skills required."
        ),
    },
    {
        "id": "data-analyst",
        "title": "Data Analyst",
        "description": (
            "We need a detail-oriented Data Analyst to transform raw business data into actionable insights. "
            "Requirements: SQL, Python, Pandas, NumPy, Excel, Power BI or Tableau, Data Visualization, Statistics, "
            "ETL pipelines, and A/B Testing. Strong communication and stakeholder management skills."
        ),
    },
]
