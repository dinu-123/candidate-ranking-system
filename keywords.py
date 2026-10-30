import re
from datetime import date

TODAY = date.today()
CURRENT_YEAR = TODAY.year

                                                                                
JD_ASSESSMENT_KEYS = {
    "nlp", "natural language processing", "machine learning",
    "python", "deep learning", "information retrieval",
    "embeddings", "fine-tuning llms", "rag", "vector search",
}

                                                                               
AI_PROD_KEYWORDS = {
    "embedding", "embeddings", "retrieval", "ranking", "recommendation",
    "nlp", "llm", "fine-tun", "vector", "faiss", "pinecone", "qdrant",
    "rag", "transformer", "bert", "search", "inference", "production",
    "a/b", "evaluation", "rerank", "re-rank", "semantic", "index",
    "sentence-transformer", "cross-encoder",
}
AI_PROD_PATTERN = re.compile(
    "|".join(re.escape(kw) for kw in AI_PROD_KEYWORDS),
    re.IGNORECASE,
)
AI_KEYWORD_MAX_EXPECTED = 10                                                   

                                                                               
AI_PROGRESSION_KEYWORDS = {
    "machine learning", "deep learning", "nlp", "natural language",
    "neural", "transformer", "bert", "gpt", "llm", "embedding",
    "vector", "retrieval", "ranking", "recommendation",
    "ai engineer", "ml engineer", "data scientist",
    "applied scientist", "research engineer", "reinforcement",
}
AI_PROG_PATTERN = re.compile(
    "|".join(re.escape(kw) for kw in AI_PROGRESSION_KEYWORDS),
    re.IGNORECASE,
)

                                                                               
NLP_IR_KEYWORDS = {
    "nlp", "natural language", "retrieval", "ranking", "search",
    "information retrieval", "rag", "embedding", "semantic search",
    "re-rank", "rerank", "text classification", "ner",
    "question answering", "summarization", "translation",
}
NLP_IR_PATTERN = re.compile(
    "|".join(re.escape(kw) for kw in NLP_IR_KEYWORDS),
    re.IGNORECASE,
)

LATERAL_KEYWORDS = {
    "computer vision", "image classification", "object detection",
    "speech recognition", "asr", "robotics", "autonomous driving",
    "medical imaging",
}
LATERAL_PATTERN = re.compile(
    "|".join(re.escape(kw) for kw in LATERAL_KEYWORDS),
    re.IGNORECASE,
)

                                                                                
                                                                             
TITLE_RULES = [
    (
        {
            "ai engineer", "ml engineer", "machine learning engineer",
            "applied scientist", "research engineer", "nlp engineer",
            "search engineer", "relevance engineer", "applied ml",
            "applied ai", "deep learning engineer", "research scientist",
            "nlp scientist", "ranking engineer",
        },
        1.0,
    ),
    (
        {
            "data scientist", "data science",
            "principal data scientist", "lead data scientist",
        },
        0.85,
    ),
    (
                                                                                                   
        {
            "software engineer", "backend engineer", "data engineer",
            "platform engineer", "swe", "backend developer",
            "full stack", "fullstack", "infrastructure engineer",
        },
        0.65,
    ),
    (
        {
            "business analyst", "consultant", "solutions architect",
            "technical consultant", "product manager", "program manager",
        },
        0.35,
    ),
    (
        {
            "hr ", "human resource", "recruiter", "marketing",
            "accountant", "finance", "operations", "customer support",
            "customer success", "sales", "graphic designer",
            "civil engineer", "mechanical engineer", "content writer",
        },
        0.05,
    ),
]

                                                                               
IT_SERVICES_FIRMS = {
    "tcs", "tata consultancy", "infosys", "wipro", "accenture",
    "cognizant", "capgemini", "hcl", "tech mahindra",
    "mphasis", "hexaware", "ltimindtree", "lti mindtree",
    "persistent systems", "niit technologies",
}

                                                                               
COMPANY_FOUNDED = {
    "google": 1998, "microsoft": 1975, "apple": 1976, "amazon": 1994,
    "meta": 2004, "facebook": 2004, "netflix": 1997, "uber": 2009,
    "airbnb": 2008, "twitter": 2006, "x corp": 2006, "linkedin": 2003,
    "openai": 2015, "anthropic": 2021, "deepmind": 2010,
    "tcs": 1968, "infosys": 1981, "wipro": 1945, "accenture": 1989,
    "cognizant": 1994, "hcl": 1976, "tech mahindra": 1986,
    "flipkart": 2007, "paytm": 2010, "ola": 2010, "zomato": 2008,
    "swiggy": 2014, "meesho": 2015, "razorpay": 2014,
    "niramai": 2016, "krutrim": 2023, "sarvam": 2023,
    "nvidia": 1993, "amd": 1969, "intel": 1968, "ibm": 1911,
}

                                                                                
PREFERRED_CITIES = {
    "pune", "noida", "delhi", "ncr", "gurugram", "gurgaon",
    "hyderabad", "bangalore", "bengaluru", "mumbai",
    "new delhi", "delhi ncr",
}

                                                                               
JD_TEXT_CROSS_ENCODER = (
    "We are hiring a Senior AI Engineer for our founding team. "
    "Must have: production ML systems, NLP, retrieval/ranking/search, "
    "embeddings, LLMs, RAG, FAISS or similar vector databases, "
    "learning-to-rank, Python, PyTorch/TensorFlow, A/B evaluation. "
    "Role involves owning the intelligence layer end-to-end at an early-stage product company. "
    "Prefer candidates available within 30 days, located in "
    "Bangalore/Hyderabad/NCR/Pune/Mumbai. "
    "Avoid: IT services only backgrounds with no product experience, "
    "CV/speech/robotics primary focus, marketing/HR/operations roles."
)

                                                                               
JD_TEXT_EMBEDDING = (
    "Senior AI Engineer founding team embeddings retrieval ranking NLP FAISS "
    "sentence-transformers vector databases learning-to-rank NDCG production ML "
    "systems search relevance fine-tuning LLMs RAG information retrieval "
    "Python PyTorch transformer BERT inference deployment A/B evaluation. "
    "Not TCS Infosys Wipro Accenture only career. "
    "Not computer vision speech primary. Not marketing HR accounting."
)
