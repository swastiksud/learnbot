-- LearnSphere mock data — loaded automatically by Postgres on first start

-- ── Schema ──────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS courses (
    course_id       TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    description     TEXT,
    duration_weeks  INT,
    difficulty      TEXT,
    instructor      TEXT,
    rating          NUMERIC(3,1),
    enrolled_count  INT,
    price_usd       NUMERIC(10,2),
    certificate     BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS course_prerequisites (
    course_id       TEXT REFERENCES courses(course_id),
    prerequisite_id TEXT REFERENCES courses(course_id),
    PRIMARY KEY (course_id, prerequisite_id)
);

CREATE TABLE IF NOT EXISTS course_modules (
    course_id       TEXT REFERENCES courses(course_id),
    module_number   INT,
    module_name     TEXT NOT NULL,
    PRIMARY KEY (course_id, module_number)
);

CREATE TABLE IF NOT EXISTS enrollments (
    student_id      TEXT,
    course_id       TEXT REFERENCES courses(course_id),
    active          BOOLEAN DEFAULT TRUE,
    completion_pct  NUMERIC(5,2) DEFAULT 0,
    certificate_date DATE,
    grade           TEXT,
    enrolled_date   DATE DEFAULT CURRENT_DATE,
    PRIMARY KEY (student_id, course_id)
);

CREATE TABLE IF NOT EXISTS faq_entries (
    faq_key         TEXT PRIMARY KEY,
    keywords        TEXT NOT NULL,
    answer          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS faq_related_articles (
    faq_key         TEXT REFERENCES faq_entries(faq_key),
    article_ref     TEXT,
    PRIMARY KEY (faq_key, article_ref)
);

CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id           TEXT PRIMARY KEY,
    student_id          TEXT NOT NULL,
    issue_description   TEXT,
    category            TEXT,
    priority            TEXT,
    status              TEXT DEFAULT 'OPEN',
    created_at          DATE DEFAULT CURRENT_DATE,
    estimated_resolution TEXT,
    summary             TEXT
);

-- ── Courses ──────────────────────────────────────────────────────────────────

INSERT INTO courses VALUES
  ('CS101', 'Introduction to Computer Science',
   'A foundational course covering core CS concepts: algorithms, data structures, and Python programming basics.',
   8, 'Beginner', 'Dr. Sarah Chen', 4.8, 15420, 49.99, TRUE),
  ('CS201', 'Data Structures and Algorithms',
   'In-depth exploration of fundamental data structures (trees, graphs, heaps) and algorithm design techniques with Big-O analysis.',
   10, 'Intermediate', 'Prof. James Okafor', 4.7, 9850, 69.99, TRUE),
  ('ML301', 'Machine Learning Fundamentals',
   'Practical introduction to supervised and unsupervised ML using scikit-learn and TensorFlow. Covers regression, classification, clustering, and neural nets.',
   12, 'Intermediate', 'Dr. Priya Sharma', 4.9, 22100, 89.99, TRUE),
  ('WD401', 'Full-Stack Web Development',
   'Build production-ready web applications with React, Node.js, PostgreSQL, and REST/GraphQL APIs. Includes CI/CD and cloud deployment.',
   14, 'Intermediate', 'Alex Rivera', 4.6, 18300, 99.99, TRUE),
  ('DS501', 'Data Science with Python',
   'From raw data to actionable insights: pandas, NumPy, Matplotlib, statistical analysis, and real-world data projects.',
   8, 'Beginner-Intermediate', 'Dr. Mia Tanaka', 4.7, 11600, 59.99, TRUE),
  ('AI601', 'Advanced AI and Deep Learning',
   'Cutting-edge deep learning with PyTorch: CNNs, Transformers, Generative Models, Reinforcement Learning, and LLM fine-tuning.',
   16, 'Advanced', 'Prof. Kwame Asante', 4.9, 7800, 129.99, TRUE)
ON CONFLICT DO NOTHING;

-- ── Prerequisites ─────────────────────────────────────────────────────────────

INSERT INTO course_prerequisites VALUES
  ('CS201', 'CS101'),
  ('ML301', 'CS101'),
  ('ML301', 'DS501'),
  ('WD401', 'CS101'),
  ('DS501', 'CS101'),
  ('AI601', 'ML301'),
  ('AI601', 'CS201')
ON CONFLICT DO NOTHING;

-- ── Modules ───────────────────────────────────────────────────────────────────

INSERT INTO course_modules VALUES
  ('CS101', 1, 'Module 1: Computing Fundamentals'),
  ('CS101', 2, 'Module 2: Python Basics & Environment Setup'),
  ('CS101', 3, 'Module 3: Control Flow and Functions'),
  ('CS101', 4, 'Module 4: Lists, Tuples, and Dictionaries'),
  ('CS101', 5, 'Module 5: Introduction to Algorithms'),
  ('CS101', 6, 'Module 6: File I/O and Exception Handling'),
  ('CS101', 7, 'Module 7: Object-Oriented Programming'),
  ('CS101', 8, 'Module 8: Capstone Project'),

  ('CS201', 1, 'Module 1: Complexity Analysis'),
  ('CS201', 2, 'Module 2: Arrays and Linked Lists'),
  ('CS201', 3, 'Module 3: Stacks, Queues, and Deques'),
  ('CS201', 4, 'Module 4: Trees and Binary Search Trees'),
  ('CS201', 5, 'Module 5: Heaps and Priority Queues'),
  ('CS201', 6, 'Module 6: Hash Tables'),
  ('CS201', 7, 'Module 7: Graphs and Traversals'),
  ('CS201', 8, 'Module 8: Dynamic Programming'),
  ('CS201', 9, 'Module 9: Sorting Algorithms'),
  ('CS201', 10, 'Module 10: Capstone Project'),

  ('ML301', 1, 'Module 1: What is Machine Learning?'),
  ('ML301', 2, 'Module 2: Data Preprocessing & Feature Engineering'),
  ('ML301', 3, 'Module 3: Linear and Logistic Regression'),
  ('ML301', 4, 'Module 4: Decision Trees and Random Forests'),
  ('ML301', 5, 'Module 5: Support Vector Machines'),
  ('ML301', 6, 'Module 6: Clustering (K-Means, DBSCAN)'),
  ('ML301', 7, 'Module 7: Neural Networks and Deep Learning Intro'),
  ('ML301', 8, 'Module 8: Model Evaluation and Hyperparameter Tuning'),
  ('ML301', 9, 'Module 9: Deploying ML Models'),
  ('ML301', 10, 'Module 10: Capstone: End-to-End ML Pipeline'),

  ('WD401', 1, 'Module 1: HTML5 & CSS3 Modern Layout'),
  ('WD401', 2, 'Module 2: JavaScript ES2022+'),
  ('WD401', 3, 'Module 3: React Fundamentals'),
  ('WD401', 4, 'Module 4: State Management with Redux Toolkit'),
  ('WD401', 5, 'Module 5: Node.js and Express'),
  ('WD401', 6, 'Module 6: PostgreSQL and ORMs'),
  ('WD401', 7, 'Module 7: REST API Design'),
  ('WD401', 8, 'Module 8: Authentication & Security'),
  ('WD401', 9, 'Module 9: Testing (Jest, Cypress)'),
  ('WD401', 10, 'Module 10: Docker & Cloud Deployment'),
  ('WD401', 11, 'Module 11: Capstone Project'),

  ('DS501', 1, 'Module 1: Python for Data Science'),
  ('DS501', 2, 'Module 2: NumPy and Array Operations'),
  ('DS501', 3, 'Module 3: pandas DataFrames'),
  ('DS501', 4, 'Module 4: Data Cleaning & Wrangling'),
  ('DS501', 5, 'Module 5: Exploratory Data Analysis'),
  ('DS501', 6, 'Module 6: Statistical Foundations'),
  ('DS501', 7, 'Module 7: Visualisation with Matplotlib & Seaborn'),
  ('DS501', 8, 'Module 8: Capstone: Real-World Dataset Analysis'),

  ('AI601', 1, 'Module 1: Deep Learning Review'),
  ('AI601', 2, 'Module 2: CNNs and Computer Vision'),
  ('AI601', 3, 'Module 3: RNNs and Sequence Models'),
  ('AI601', 4, 'Module 4: Transformer Architecture'),
  ('AI601', 5, 'Module 5: Large Language Models'),
  ('AI601', 6, 'Module 6: Generative Models (VAEs, GANs, Diffusion)'),
  ('AI601', 7, 'Module 7: Reinforcement Learning'),
  ('AI601', 8, 'Module 8: LLM Fine-tuning and Alignment'),
  ('AI601', 9, 'Module 9: Capstone: Research Project')
ON CONFLICT DO NOTHING;

-- ── Enrollments ───────────────────────────────────────────────────────────────

INSERT INTO enrollments VALUES
  ('STU001', 'CS101', TRUE, 100.0, '2025-03-15', 'A', '2025-01-10'),
  ('STU001', 'CS201', TRUE, 65.0,  NULL,          NULL, '2025-04-01'),
  ('STU002', 'ML301', TRUE, 30.0,  NULL,          NULL, '2025-05-20'),
  ('STU002', 'CS101', TRUE, 100.0, '2025-02-20', 'B+', '2024-11-01'),
  ('STU003', 'WD401', TRUE, 80.0,  NULL,          NULL, '2025-03-10'),
  ('STU003', 'CS101', TRUE, 100.0, '2024-12-01', 'A-', '2024-09-01')
ON CONFLICT DO NOTHING;

-- ── FAQ ───────────────────────────────────────────────────────────────────────

INSERT INTO faq_entries VALUES
  ('password_reset', 'password reset forgot login',
   'To reset your password: (1) Click ''Forgot Password'' on the login page. (2) Enter your registered email. (3) Check your inbox for a reset link (valid for 30 minutes). (4) Follow the link to set a new password. If you don''t receive the email, check spam or contact support@learnsphere.com.'),
  ('payment_methods', 'payment method pay credit card paypal billing',
   'LearnSphere accepts Visa, Mastercard, American Express, PayPal, and bank transfers (institutional plans only). All transactions use 256-bit SSL. For invoices or refunds, contact billing@learnsphere.com within 30 days.'),
  ('course_access', 'access course content not showing my courses purchase',
   'After purchase, refresh the page and check My Courses. Allow up to 15 minutes for enrollment to process. Make sure you''re logged into the account used for purchase. Your order confirmation email also contains a direct course link.'),
  ('certificate', 'certificate completion download achievement',
   'Certificates are generated within 24 hours of completing all modules and passing the final assessment (score ≥ 70 %). Download from Profile → Achievements → Certificates. Certificates are industry-recognised and include a verifiable credential ID.'),
  ('refund', 'refund money back cancel subscription',
   'LearnSphere offers a 30-day money-back guarantee on all individual course purchases. To request a refund, email billing@learnsphere.com with your order number. Refunds are processed within 5–7 business days.')
ON CONFLICT DO NOTHING;

INSERT INTO faq_related_articles VALUES
  ('password_reset',  'ACC-001: Account Security'),
  ('password_reset',  'ACC-002: Two-Factor Authentication'),
  ('payment_methods', 'BILL-001: Payment FAQ'),
  ('payment_methods', 'BILL-002: Refund Policy'),
  ('course_access',   'COURSE-001: Accessing Your Courses'),
  ('course_access',   'TECH-003: Browser Compatibility'),
  ('certificate',     'CERT-001: Certificate Verification'),
  ('certificate',     'CERT-002: LinkedIn Integration'),
  ('refund',          'BILL-002: Refund Policy'),
  ('refund',          'BILL-003: Subscription Cancellation')
ON CONFLICT DO NOTHING;
