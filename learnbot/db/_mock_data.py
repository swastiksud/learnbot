"""
In-memory fallback catalogue used when DATABASE_URL is not configured.
Mirrors the schema in infra/db/init.sql exactly so unit tests need no DB.
"""

from __future__ import annotations

from typing import Any

COURSE_CATALOG: dict[str, dict[str, Any]] = {
    "CS101": {
        "title": "Introduction to Computer Science",
        "description": (
            "A foundational course covering core CS concepts: algorithms, data "
            "structures, and Python programming basics."
        ),
        "prerequisites": [],
        "modules": [
            "Module 1: Computing Fundamentals",
            "Module 2: Python Basics & Environment Setup",
            "Module 3: Control Flow and Functions",
            "Module 4: Lists, Tuples, and Dictionaries",
            "Module 5: Introduction to Algorithms",
            "Module 6: File I/O and Exception Handling",
            "Module 7: Object-Oriented Programming",
            "Module 8: Capstone Project",
        ],
        "duration_weeks": 8,
        "difficulty": "Beginner",
        "instructor": "Dr. Sarah Chen",
        "rating": 4.8,
        "enrolled_count": 15420,
        "price_usd": 49.99,
        "certificate": True,
    },
    "CS201": {
        "title": "Data Structures and Algorithms",
        "description": (
            "In-depth exploration of fundamental data structures (trees, graphs, heaps) "
            "and algorithm design techniques with Big-O analysis."
        ),
        "prerequisites": ["CS101"],
        "modules": [
            "Module 1: Complexity Analysis",
            "Module 2: Arrays and Linked Lists",
            "Module 3: Stacks, Queues, and Deques",
            "Module 4: Trees and Binary Search Trees",
            "Module 5: Heaps and Priority Queues",
            "Module 6: Hash Tables",
            "Module 7: Graphs and Traversals",
            "Module 8: Dynamic Programming",
            "Module 9: Sorting Algorithms",
            "Module 10: Capstone Project",
        ],
        "duration_weeks": 10,
        "difficulty": "Intermediate",
        "instructor": "Prof. James Okafor",
        "rating": 4.7,
        "enrolled_count": 9850,
        "price_usd": 69.99,
        "certificate": True,
    },
    "ML301": {
        "title": "Machine Learning Fundamentals",
        "description": (
            "Practical introduction to supervised and unsupervised ML using scikit-learn "
            "and TensorFlow. Covers regression, classification, clustering, and neural nets."
        ),
        "prerequisites": ["CS101", "DS501"],
        "modules": [
            "Module 1: What is Machine Learning?",
            "Module 2: Data Preprocessing & Feature Engineering",
            "Module 3: Linear and Logistic Regression",
            "Module 4: Decision Trees and Random Forests",
            "Module 5: Support Vector Machines",
            "Module 6: Clustering (K-Means, DBSCAN)",
            "Module 7: Neural Networks and Deep Learning Intro",
            "Module 8: Model Evaluation and Hyperparameter Tuning",
            "Module 9: Deploying ML Models",
            "Module 10: Capstone: End-to-End ML Pipeline",
        ],
        "duration_weeks": 12,
        "difficulty": "Intermediate",
        "instructor": "Dr. Priya Sharma",
        "rating": 4.9,
        "enrolled_count": 22100,
        "price_usd": 89.99,
        "certificate": True,
    },
    "WD401": {
        "title": "Full-Stack Web Development",
        "description": (
            "Build production-ready web applications with React, Node.js, PostgreSQL, "
            "and REST/GraphQL APIs. Includes CI/CD and cloud deployment."
        ),
        "prerequisites": ["CS101"],
        "modules": [
            "Module 1: HTML5 & CSS3 Modern Layout",
            "Module 2: JavaScript ES2022+",
            "Module 3: React Fundamentals",
            "Module 4: State Management with Redux Toolkit",
            "Module 5: Node.js and Express",
            "Module 6: PostgreSQL and ORMs",
            "Module 7: REST API Design",
            "Module 8: Authentication & Security",
            "Module 9: Testing (Jest, Cypress)",
            "Module 10: Docker & Cloud Deployment",
            "Module 11: Capstone Project",
        ],
        "duration_weeks": 14,
        "difficulty": "Intermediate",
        "instructor": "Alex Rivera",
        "rating": 4.6,
        "enrolled_count": 18300,
        "price_usd": 99.99,
        "certificate": True,
    },
    "DS501": {
        "title": "Data Science with Python",
        "description": (
            "From raw data to actionable insights: pandas, NumPy, Matplotlib, "
            "statistical analysis, and real-world data projects."
        ),
        "prerequisites": ["CS101"],
        "modules": [
            "Module 1: Python for Data Science",
            "Module 2: NumPy and Array Operations",
            "Module 3: pandas DataFrames",
            "Module 4: Data Cleaning & Wrangling",
            "Module 5: Exploratory Data Analysis",
            "Module 6: Statistical Foundations",
            "Module 7: Visualisation with Matplotlib & Seaborn",
            "Module 8: Capstone: Real-World Dataset Analysis",
        ],
        "duration_weeks": 8,
        "difficulty": "Beginner-Intermediate",
        "instructor": "Dr. Mia Tanaka",
        "rating": 4.7,
        "enrolled_count": 11600,
        "price_usd": 59.99,
        "certificate": True,
    },
    "AI601": {
        "title": "Advanced AI and Deep Learning",
        "description": (
            "Cutting-edge deep learning with PyTorch: CNNs, Transformers, "
            "Generative Models, Reinforcement Learning, and LLM fine-tuning."
        ),
        "prerequisites": ["ML301", "CS201"],
        "modules": [
            "Module 1: Deep Learning Review",
            "Module 2: CNNs and Computer Vision",
            "Module 3: RNNs and Sequence Models",
            "Module 4: Transformer Architecture",
            "Module 5: Large Language Models",
            "Module 6: Generative Models (VAEs, GANs, Diffusion)",
            "Module 7: Reinforcement Learning",
            "Module 8: LLM Fine-tuning and Alignment",
            "Module 9: Capstone: Research Project",
        ],
        "duration_weeks": 16,
        "difficulty": "Advanced",
        "instructor": "Prof. Kwame Asante",
        "rating": 4.9,
        "enrolled_count": 7800,
        "price_usd": 129.99,
        "certificate": True,
    },
}

ENROLLMENT_DB: dict[tuple[str, str], dict] = {
    ("STU001", "CS101"): {
        "active": True,
        "completion_pct": 100.0,
        "certificate_date": "2025-03-15",
        "grade": "A",
        "enrolled_date": "2025-01-10",
    },
    ("STU001", "CS201"): {
        "active": True,
        "completion_pct": 65.0,
        "certificate_date": None,
        "grade": None,
        "enrolled_date": "2025-04-01",
    },
    ("STU002", "ML301"): {
        "active": True,
        "completion_pct": 30.0,
        "certificate_date": None,
        "grade": None,
        "enrolled_date": "2025-05-20",
    },
    ("STU002", "CS101"): {
        "active": True,
        "completion_pct": 100.0,
        "certificate_date": "2025-02-20",
        "grade": "B+",
        "enrolled_date": "2024-11-01",
    },
    ("STU003", "WD401"): {
        "active": True,
        "completion_pct": 80.0,
        "certificate_date": None,
        "grade": None,
        "enrolled_date": "2025-03-10",
    },
    ("STU003", "CS101"): {
        "active": True,
        "completion_pct": 100.0,
        "certificate_date": "2024-12-01",
        "grade": "A-",
        "enrolled_date": "2024-09-01",
    },
}

FAQ_DB: dict[str, dict] = {
    "password_reset": {
        "keywords": "password reset forgot login",
        "answer": (
            "To reset your password: (1) Click 'Forgot Password' on the login page. "
            "(2) Enter your registered email. (3) Check your inbox for a reset link "
            "(valid for 30 minutes). (4) Follow the link to set a new password. "
            "If you don't receive the email, check spam or contact support@learnsphere.com."
        ),
        "related_articles": ["ACC-001: Account Security", "ACC-002: Two-Factor Authentication"],
    },
    "payment_methods": {
        "keywords": "payment method pay credit card paypal billing",
        "answer": (
            "LearnSphere accepts Visa, Mastercard, American Express, PayPal, and bank "
            "transfers (institutional plans only). All transactions use 256-bit SSL. "
            "For invoices or refunds, contact billing@learnsphere.com within 30 days."
        ),
        "related_articles": ["BILL-001: Payment FAQ", "BILL-002: Refund Policy"],
    },
    "course_access": {
        "keywords": "access course content not showing my courses purchase",
        "answer": (
            "After purchase, refresh the page and check My Courses. Allow up to 15 minutes "
            "for enrollment to process. Make sure you're logged into the account used for "
            "purchase. Your order confirmation email also contains a direct course link."
        ),
        "related_articles": ["COURSE-001: Accessing Your Courses", "TECH-003: Browser Compatibility"],
    },
    "certificate": {
        "keywords": "certificate completion download achievement",
        "answer": (
            "Certificates are generated within 24 hours of completing all modules and "
            "passing the final assessment (score ≥ 70 %). Download from Profile → "
            "Achievements → Certificates. Certificates are industry-recognised and "
            "include a verifiable credential ID."
        ),
        "related_articles": ["CERT-001: Certificate Verification", "CERT-002: LinkedIn Integration"],
    },
    "refund": {
        "keywords": "refund money back cancel subscription",
        "answer": (
            "LearnSphere offers a 30-day money-back guarantee on all individual course "
            "purchases. To request a refund, email billing@learnsphere.com with your "
            "order number. Refunds are processed within 5-7 business days."
        ),
        "related_articles": ["BILL-002: Refund Policy", "BILL-003: Subscription Cancellation"],
    },
}
