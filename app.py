"""
🚀 UOLI Enhanced Chatbot Backend
Complete Flask application with advanced features:
- Natural Language Processing for UOLI queries
- Document upload with OCR processing
- Voice message handling
- PWA support
- Comprehensive error handling
- Context-aware conversations
"""

import os
import re
import json
import uuid
import io
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple
from functools import wraps
from werkzeug.utils import secure_filename
from werkzeug.exceptions import BadRequest

# Flask imports
from flask import (
    Flask, render_template, request, jsonify, session, send_from_directory,
    Response, stream_with_context
)
from flask_cors import CORS

# Third-party imports
import pytesseract
from PIL import Image
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO if os.getenv('FLASK_ENV') == 'production' else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'uoli-chatbot-enhanced-2025-xai-super-secret-key')
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', '10485760'))  # 10MB
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# CORS configuration
CORS(app, origins=[
    os.getenv('ALLOWED_ORIGINS', 'http://localhost:5000,http://127.0.0.1:5000')
], supports_credentials=True)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Tesseract configuration
pytesseract.pytesseract.tesseract_cmd = os.getenv(
    'TESSERACT_PATH', 
    '/usr/bin/tesseract' if os.name != 'nt' else r'C:\Program Files\Tesseract-OCR\tesseract.exe'
)

# =============================================================================
# ENHANCED UOLI KNOWLEDGE BASE
# =============================================================================

UOLI_KB = {
    "university": {
        "name": "University of Loralai",
        "abbreviation": "UOLI",
        "established": "2012",
        "location": {
            "address": "University of Loralai, Quetta Road, Zerh Karez, Loralai, Balochistan",
            "coordinates": {"lat": 30.359, "lng": 68.596},
            "phone": "+92 (824) 410051",
            "email": "info@uoli.edu.pk",
            "website": "https://uoli.edu.pk"
        },
        "leadership": {
            "vice_chancellor": "Engr. Prof. Dr. Ehsanullah Kakar",
            "pro_vice_chancellor": "Prof. Dr. Adil Zaman Kasi",
            "dean": "Dr. Shahji Ahmed - Dean, Faculty of Basic, Social & Management Sciences"
        },
        "statistics": {
            "students": 1500,
            "faculty": 100,
            "graduation_rate": "95%",
            "programs": 18
        }
    },
    
    "admissions": {
        "fall_2025": {
            "status": "open",
            "deadline": "August 18, 2025",
            "application_fee": {
                "range": "Rs. 1500-3000",
                "details": {
                    "undergraduate": "Rs. 1500",
                    "graduate": "Rs. 2000",
                    "phd": "Rs. 3000"
                }
            },
            "contact": {
                "phone": "0335-0331671",
                "email": "admissions@uoli.edu.pk",
                "office_hours": "Mon-Fri: 8:30 AM - 4:30 PM"
            },
            "process": [
                {
                    "step": 1,
                    "title": "Download Form",
                    "description": "Get application form from www.uoli.edu.pk/admissions",
                    "required": True
                },
                {
                    "step": 2,
                    "title": "Pay Fee",
                    "description": "Deposit challan in any ABL branch (Rs. 1500-3000)",
                    "required": True
                },
                {
                    "step": 3,
                    "title": "Submit Documents",
                    "description": "Submit completed form with documents to Admissions Office",
                    "required": True
                },
                {
                    "step": 4,
                    "title": "Entry Test",
                    "description": "Appear for mandatory entry test (all programs)",
                    "required": True
                }
            ],
            "documents_required": [
                "Matric certificate & marks sheet",
                "Intermediate certificate & marks sheet",
                "CNIC/Birth certificate",
                "4 passport size photographs",
                "Domicile certificate",
                "Character certificate"
            ],
            "programs": [
                {
                    "code": "DPT",
                    "name": "Doctor of Physical Therapy",
                    "duration": "5 years",
                    "fee": "Rs. 3000",
                    "eligibility": "FSc Pre-Medical (50%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "LLB",
                    "name": "Bachelor of Laws",
                    "duration": "5 years",
                    "fee": "Rs. 2000",
                    "eligibility": "Intermediate (45%)",
                    "test": "HEC LAT + University Test"
                },
                {
                    "code": "BSCS",
                    "name": "BS Computer Science",
                    "duration": "4 years",
                    "fee": "Rs. 1500",
                    "eligibility": "Intermediate Pre-Engineering/ICS (50%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BSAI",
                    "name": "BS Artificial Intelligence",
                    "duration": "4 years",
                    "fee": "Rs. 1500",
                    "eligibility": "Intermediate Pre-Engineering/ICS (50%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BBA",
                    "name": "BS Business Administration",
                    "duration": "4 years",
                    "fee": "Rs. 1500",
                    "eligibility": "Intermediate (45%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BAGR",
                    "name": "BS Agriculture",
                    "duration": "4 years",
                    "fee": "Rs. 1500",
                    "eligibility": "Intermediate Pre-Agriculture (50%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BENG",
                    "name": "BS English",
                    "duration": "4 years",
                    "fee": "Rs. 1500",
                    "eligibility": "Intermediate (45%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BAHS",
                    "name": "BS Allied Health Sciences",
                    "duration": "4 years",
                    "fee": "Rs. 2500",
                    "eligibility": "FSc Pre-Medical (50%)",
                    "test": "University Entry Test"
                },
                {
                    "code": "BED",
                    "name": "B.Ed (1.5/2.5 Years)",
                    "duration": "1.5-2.5 years",
                    "fee": "Rs. 1500",
                    "eligibility": "BA/BSc (45%)",
                    "test": "No test required"
                },
                {
                    "code": "MSM",
                    "name": "MS Management Sciences",
                    "duration": "2 years",
                    "fee": "Rs. 2000",
                    "eligibility": "16 years education (50%)",
                    "test": "GAT-General (50%)"
                },
                {
                    "code": "MSE",
                    "name": "MS Education",
                    "duration": "2 years",
                    "fee": "Rs. 2000",
                    "eligibility": "16 years education (50%)",
                    "test": "GAT-General (50%)"
                },
                {
                    "code": "PHDE",
                    "name": "PhD Education",
                    "duration": "3-5 years",
                    "fee": "Rs. 3000",
                    "eligibility": "MS/M.Phil (60%)",
                    "test": "GAT-Subject (60%)"
                }
            ]
        }
    },
    
    "programs": {
        "undergraduate": [
            {
                "code": "BSCS",
                "name": "BS Computer Science",
                "duration": "4 years",
                "credits": 130,
                "semesters": 8,
                "eligibility": "Intermediate Pre-Engineering/ICS (50%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Software Developer", "Data Scientist", "AI Engineer", "Cybersecurity"],
                "description": "Comprehensive program covering programming, algorithms, databases, AI, and software engineering"
            },
            {
                "code": "BSAI",
                "name": "BS Artificial Intelligence",
                "duration": "4 years",
                "credits": 130,
                "semesters": 8,
                "eligibility": "Intermediate Pre-Engineering/ICS (50%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["AI Engineer", "Machine Learning", "Data Analyst", "Robotics"],
                "description": "Cutting-edge program focusing on machine learning, neural networks, and intelligent systems"
            },
            {
                "code": "BBA",
                "name": "BS Business Administration",
                "duration": "4 years",
                "credits": 120,
                "semesters": 8,
                "eligibility": "Intermediate (45%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Manager", "Entrepreneur", "Financial Analyst", "Marketing"],
                "description": "Comprehensive business education covering management, finance, marketing, and entrepreneurship"
            },
            {
                "code": "BAGR",
                "name": "BS Agriculture",
                "duration": "4 years",
                "credits": 135,
                "semesters": 8,
                "eligibility": "Intermediate Pre-Agriculture (50%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Agronomist", "Agribusiness", "Research", "Extension Services"],
                "description": "Modern agriculture program with focus on sustainable farming and agribusiness"
            },
            {
                "code": "BENG",
                "name": "BS English",
                "duration": "4 years",
                "credits": 120,
                "semesters": 8,
                "eligibility": "Intermediate (45%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Teaching", "Journalism", "Content Writing", "Translation"],
                "description": "Comprehensive English literature and linguistics program with communication skills"
            },
            {
                "code": "BAHS",
                "name": "BS Allied Health Sciences",
                "duration": "4 years",
                "credits": 140,
                "semesters": 8,
                "eligibility": "FSc Pre-Medical (50%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Medical Lab", "Radiology", "Physiotherapy", "Healthcare"],
                "description": "Paramedical sciences program preparing for healthcare support roles"
            },
            {
                "code": "LLB5",
                "name": "LLB (5-Year)",
                "duration": "5 years",
                "credits": 160,
                "semesters": 10,
                "eligibility": "Intermediate (45%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Advocate", "Judge", "Corporate Law", "Legal Advisor"],
                "description": "Comprehensive legal education meeting HEC and Bar Council requirements"
            },
            {
                "code": "DPT5",
                "name": "DPT (Doctor of Physical Therapy)",
                "duration": "5 years",
                "credits": 170,
                "semesters": 10,
                "eligibility": "FSc Pre-Medical (50%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["Physiotherapist", "Rehabilitation", "Sports Medicine", "Healthcare"],
                "description": "Professional degree program for physical therapy practice"
            },
            {
                "code": "BED",
                "name": "B.Ed (1.5/2.5 Years)",
                "duration": "1.5-2.5 years",
                "credits": 60,
                "semesters": 3,
                "eligibility": "BA/BSc (45%)",
                "fee_per_semester": "Rs. 8,500",
                "career_paths": ["School Teacher", "Education Officer", "Trainer", "Academic"],
                "description": "Professional teaching qualification for school education"
            }
        ],
        "graduate": [
            {
                "code": "MSM",
                "name": "MS Management Sciences",
                "duration": "2 years",
                "credits": 30,
                "eligibility": "16 years Business education (50%)",
                "fee_per_semester": "Rs. 27,500",
                "test": "GAT-General (50%)",
                "thesis": True,
                "career_paths": ["Manager", "Consultant", "Academic", "Research"]
            },
            {
                "code": "MSE",
                "name": "MS Education",
                "duration": "2 years",
                "credits": 30,
                "eligibility": "16 years Education (50%)",
                "fee_per_semester": "Rs. 27,500",
                "test": "GAT-General (50%)",
                "thesis": True,
                "career_paths": ["University Teacher", "Educational Admin", "Research", "Policy"]
            },
            {
                "code": "MPHILM",
                "name": "M.Phil Management Sciences",
                "duration": "2 years",
                "credits": 30,
                "eligibility": "MS Management (60%)",
                "fee_per_semester": "Rs. 27,500",
                "test": "GAT-Subject (50%)",
                "thesis": True,
                "career_paths": ["Academic Research", "Consultancy", "PhD Preparation"]
            },
            {
                "code": "MPHILE",
                "name": "M.Phil Education",
                "duration": "2 years",
                "credits": 30,
                "eligibility": "MS Education (60%)",
                "fee_per_semester": "Rs. 27,500",
                "test": "GAT-Subject (50%)",
                "thesis": True,
                "career_paths": ["Educational Research", "Academic", "Policy Making"]
            },
            {
                "code": "PHDE",
                "name": "PhD Education",
                "duration": "3-5 years",
                "credits": "18 coursework + thesis",
                "eligibility": "M.Phil Education (60%)",
                "fee_per_semester": "Rs. 27,500",
                "test": "GAT-Subject (60%)",
                "thesis": True,
                "publications": "2 HEC recognized",
                "career_paths": ["Professor", "Research Director", "Policy Advisor"]
            }
        ]
    },
    
    "academic_rules": {
        "attendance": {
            "minimum_required": "75%",
            "consequences": {
                "below_75": "Must repeat course when next offered",
                "two_weeks_absent": "Name struck off university rolls",
                "readmission": {
                    "within_3_days": "Rs. 500 fee",
                    "within_6_days": "Rs. 1,000 fee",
                    "maximum_attempts": 3
                }
            },
            "special_cases": [
                "Medical certificates accepted",
                "University representation allowed",
                "Departmental committee review"
            ]
        },
        "probation": {
            "triggers": {
                "first": "CGPA 1.0-2.0",
                "second": "CGPA <2.0 after first probation",
                "final": "Last chance to reach CGPA 2.0"
            },
            "consequences": {
                "below_1_0": "Immediate dismissal",
                "after_final_probation": "Program termination"
            },
            "recovery_options": [
                "Course repetition (max 6 courses)",
                "Summer semester enrollment",
                "Academic advising services",
                "Peer tutoring programs"
            ]
        },
        "grading": {
            "scale": {
                "A": {"range": "90-100", "points": 4.0, "description": "Outstanding"},
                "A-": {"range": "85-89", "points": 3.7, "description": "Excellent"},
                "B+": {"range": "80-84", "points": 3.3, "description": "Very Good"},
                "B": {"range": "75-79", "points": 3.0, "description": "Good"},
                "B-": {"range": "70-74", "points": 2.7, "description": "Above Average"},
                "C+": {"range": "65-69", "points": 2.3, "description": "Average"},
                "C": {"range": "60-64", "points": 2.0, "description": "Pass"},
                "D": {"range": "50-59", "points": 1.0, "description": "Marginal Pass"},
                "F": {"range": "Below 50", "points": 0.0, "description": "Fail"}
            },
            "gpa_calculation": "Weighted average of grade points",
            "cgpa_requirement": "Minimum 2.0 for graduation",
            "grade_improvement": "Repeat up to 6 courses with D grades"
        },
        "examinations": {
            "semester_structure": {
                "total_weeks": 18,
                "teaching_weeks": 16,
                "exam_weeks": 2
            },
            "assessment": {
                "midterm": "25% weightage (8th week)",
                "final_exam": "50% weightage (end of semester)",
                "sessional": "25% (assignments, quizzes, presentations)"
            },
            "special_exams": [
                "Medical grounds",
                "Family emergency",
                "One chance per program"
            ]
        },
        "course_load": {
            "regular_semester": "15-18 credit hours",
            "maximum_allowed": "21 credit hours (Dean approval)",
            "credit_definition": "1 credit = 1 hour lecture/week for 16 weeks"
        },
        "semester_freeze": {
            "maximum_allowed": 2,
            "first_semester": "Not allowed",
            "approval_process": "VC approval through Dean",
            "resume_policy": "No additional admission fee"
        }
    },
    
    "fees": {
        "structure": {
            "undergraduate": {
                "admission_fee": "Rs. 11,300 (1st semester)",
                "tuition_per_semester": "Rs. 8,500",
                "lab_fee": "Rs. 1,000 (science programs)",
                "library_fee": "Rs. 500",
                "sports_fee": "Rs. 300"
            },
            "graduate": {
                "admission_fee": "Rs. 37,000 (1st semester)",
                "tuition_per_semester": "Rs. 27,500",
                "thesis_fee": "Rs. 15,000",
                "library_fee": "Rs. 1,000",
                "research_fee": "Rs. 5,000"
            },
            "phd": {
                "admission_fee": "Rs. 40,000",
                "tuition_per_semester": "Rs. 30,000",
                "thesis_defense": "Rs. 20,000",
                "publication_fee": "Rs. 10,000"
            }
        },
        "payment": {
            "method": "Allied Bank Limited (ABL) challan",
            "generate_url": "https://uoli.edu.pk/challan-form",
            "due_date": "10th of each month",
            "late_fee": "Rs. 500 per week"
        },
        "financial_aid": {
            "merit_scholarships": {
                "criteria": "Top 10% CGPA",
                "amount": "50% tuition waiver",
                "eligibility": "Maintain CGPA 3.5+"
            },
            "need_based": {
                "criteria": "Family income < Rs. 30,000/month",
                "amount": "Full tuition + books",
                "application_deadline": "July 31 annually"
            },
            "sibling_discount": {
                "criteria": "Multiple siblings enrolled",
                "discount": "25% for 2nd sibling, 50% for 3rd+",
                "applies_to": "Tuition fee only"
            },
            "contact": "0335-0331671 | financialaid@uoli.edu.pk"
        },
        "refund_policy": {
            "within_15_days": "Full refund (minus Rs. 1,000 processing)",
            "after_15_days": "50% refund",
            "after_semester_start": "No refund",
            "security_deposit": "Fully refundable after clearance"
        }
    },
    
    "events": {
        "recent": [
            {
                "id": "cm-visit-2025",
                "title": "Chief Minister Balochistan Sarfraz Bugti Visits UOLI",
                "date": "2025-09-15",
                "time": "11:00 AM",
                "location": "Main Auditorium",
                "description": "The Chief Minister visited campus to discuss development projects and infrastructure improvements",
                "type": "official_visit",
                "attendance": 250,
                "images": ["/static/images/events/cm-visit-2025.jpg"]
            },
            {
                "id": "governor-meeting",
                "title": "Meeting with Honourable Governor on Eid-ul-Azha",
                "date": "2025-06-20",
                "time": "2:00 PM",
                "location": "VC Office",
                "description": "Special meeting with Governor Balochistan to discuss university matters and community outreach",
                "type": "official_meeting",
                "attendance": 50,
                "images": ["/static/images/events/governor-meeting.jpg"]
            },
            {
                "id": "education-workshop",
                "title": "District Education Stakeholder's Advocacy Workshop",
                "date": "2025-08-10",
                "time": "9:00 AM - 4:00 PM",
                "location": "Conference Hall",
                "description": "Workshop on 'Inclusive, equitable, quality education for children in crisis'",
                "type": "workshop",
                "attendance": 120,
                "images": ["/static/images/events/education-workshop.jpg"]
            },
            {
                "id": "digibizz-batch6",
                "title": "DIGIBIZZ Batch 6 Admissions Open",
                "date": "2025-08-01",
                "time": "Ongoing",
                "location": "Online + Campus",
                "description": "Digital Business incubation program - Batch 6 registration and undertaking",
                "type": "admissions",
                "attendance": "Open",
                "images": ["/static/images/events/digibizz.jpg"]
            },
            {
                "id": "cadet-college",
                "title": "Cadet College Kohlu - Answer Keys Release",
                "date": "2025-07-25",
                "time": "All Day",
                "location": "Online",
                "description": "Answer keys released for administrative and lecturer positions",
                "type": "announcement",
                "attendance": "N/A",
                "images": ["/static/images/events/cadet-college.jpg"]
            }
        ],
        "upcoming": [
            {
                "id": "fall-admissions-2025",
                "title": "Fall 2025 Admissions Open",
                "date": "2025-06-01 to 2025-08-18",
                "time": "Ongoing",
                "location": "Admissions Office",
                "description": "Applications open for all undergraduate, graduate, and PhD programs",
                "type": "admissions",
                "attendance": "Open to all",
                "registration": "https://uoli.edu.pk/admissions"
            },
            {
                "id": "academic-calendar-2025",
                "title": "Academic Calendar 2025-26 Release",
                "date": "2025-09-25",
                "time": "10:00 AM",
                "location": "Online Portal",
                "description": "Official release of new academic year schedule and important dates",
                "type": "announcement",
                "attendance": "All students/faculty",
                "registration": "portal.uoli.edu.pk"
            },
            {
                "id": "convocation-2025",
                "title": "Annual Convocation Ceremony",
                "date": "2025-10-15",
                "time": "3:00 PM",
                "location": "Main Auditorium",
                "description": "Annual convocation for graduating students with guest speaker",
                "type": "ceremony",
                "attendance": 500,
                "registration": "Required for graduates"
            },
            {
                "id": "faculty-development",
                "title": "Faculty Development Workshop",
                "date": "2025-09-20 to 2025-09-22",
                "time": "9:00 AM - 5:00 PM",
                "location": "Training Center",
                "description": "Workshop on modern teaching methodologies and research skills",
                "type": "training",
                "attendance": 75,
                "registration": "Deadline: September 10"
            }
        ]
    },
    
    "contacts": {
        "main_office": {
            "phone": "+92 (824) 410051",
            "fax": "+92 (824) 410782",
            "email": "info@uoli.edu.pk",
            "address": "University of Loralai, Quetta Road, Zerh Karez, Loralai, Balochistan",
            "hours": "Mon-Fri: 8:00 AM - 4:00 PM",
            "emergency": "+92 300 1234567"
        },
        "admissions": {
            "phone": "0335-0331671",
            "email": "admissions@uoli.edu.pk",
            "hours": "Mon-Sat: 8:30 AM - 4:30 PM",
            "location": "Admissions Office, Admin Block"
        },
        "academic_departments": {
            "computer_science": {
                "head": "Dr. [Name]",
                "phone": "+92 300 1234568",
                "email": "cs@uoli.edu.pk",
                "location": "Block A, 2nd Floor"
            },
            "business": {
                "head": "Prof. [Name]",
                "phone": "+92 300 1234569",
                "email": "business@uoli.edu.pk",
                "location": "Block B, 1st Floor"
            },
            "education": {
                "head": "Dr. [Name]",
                "phone": "+92 300 1234570",
                "email": "education@uoli.edu.pk",
                "location": "Block C, Ground Floor"
            }
        },
        "student_services": {
            "registrar": {
                "phone": "+92 (824) 410051",
                "email": "registrar@uoli.edu.pk",
                "services": ["Transcript", "Degree verification", "Course registration"]
            },
            "library": {
                "phone": "+92 (824) 410052",
                "email": "library@uoli.edu.pk",
                "hours": "8:00 AM - 8:00 PM",
                "services": ["Book borrowing", "Digital resources", "Research support"]
            },
            "hostel": {
                "phone": "+92 300 1234571",
                "email": "hostel@uoli.edu.pk",
                "capacity": "500 students",
                "facilities": ["AC rooms", "Mess", "Laundry", "WiFi"]
            }
        }
    },
    
    "facilities": {
        "library": {
            "name": "Haji Ghulam Rasool Library",
            "collection": "25,000+ books, 5,000+ journals",
            "digital": "JSTOR, HEC Digital Library access",
            "hours": "8:00 AM - 8:00 PM",
            "seating": "300 seats",
            "computer_lab": "50 computers with internet"
        },
        "labs": {
            "computer_lab_1": {
                "capacity": 40,
                "equipment": "40 PCs, 2 servers, projectors",
                "software": "Latest Windows, Linux, development tools"
            },
            "computer_lab_2": {
                "capacity": 30,
                "equipment": "30 laptops, networking equipment",
                "purpose": "AI/ML and research"
            },
            "science_labs": {
                "biology": "Microscopes, specimens, basic equipment",
                "physics": "Basic physics apparatus",
                "chemistry": "Chemical storage, basic lab equipment"
            }
        },
        "sports": {
            "facilities": ["Cricket ground", "Football field", "Indoor games hall"],
            "activities": ["Annual sports week", "Inter-departmental tournaments"],
            "coaching": "Professional coaches available"
        },
        "hostels": {
            "boys_hostel": {
                "capacity": 300,
                "rooms": "Triple sharing, AC available",
                "mess": "Three meals daily",
                "fee": "Rs. 15,000 per semester"
            },
            "girls_hostel": {
                "capacity": 200,
                "rooms": "Double/triple sharing, AC available",
                "mess": "Three meals daily",
                "fee": "Rs. 15,000 per semester"
            }
        },
        "transport": {
            "buses": 8,
            "routes": ["Loralai city", "Surrounding areas", "Quetta"],
            "schedule": "7:30 AM pickup, 5:00 PM drop",
            "fee": "Rs. 2,000 per semester"
        }
    },
    
    "scholarships": {
        "merit_based": [
            {
                "name": "HEC Need Based Scholarship",
                "criteria": "Family income < Rs. 30,000/month",
                "coverage": "Full tuition + books",
                "eligibility": "All programs",
                "deadline": "July 31 annually"
            },
            {
                "name": "UOLI Merit Scholarship",
                "criteria": "Top 10% CGPA (3.5+)",
                "coverage": "50% tuition waiver",
                "eligibility": "Continuing students",
                "renewal": "Maintain 3.5 CGPA"
            },
            {
                "name": "Provincial Talent Scholarship",
                "criteria": "Top provincial board position",
                "coverage": "Full tuition for 4 years",
                "eligibility": "Fresh admissions",
                "deadline": "Admission time"
            }
        ],
        "need_based": [
            {
                "name": "Financial Assistance Program",
                "criteria": "Documented financial need",
                "coverage": "Up to 100% tuition",
                "eligibility": "All enrolled students",
                "application": "Financial aid office"
            },
            {
                "name": "Sibling Discount",
                "criteria": "Multiple siblings enrolled",
                "coverage": "25% for 2nd, 50% for 3rd+",
                "eligibility": "All programs",
                "automatic": True
            }
        ]
    }
}

# =============================================================================
# UTILITY DECORATORS
# =============================================================================

def rate_limit(max_requests: int = 10, window: int = 60) -> callable:
    """Rate limiting decorator"""
    def decorator(f: callable) -> callable:
        def wrapper(*args, **kwargs):
            client_ip = request.remote_addr
            now = datetime.now()
            window_start = now - timedelta(seconds=window)
            
            # Simple in-memory rate limiting (use Redis for production)
            if 'rate_limits' not in session:
                session['rate_limits'] = {}
            
            rate_limits = session['rate_limits']
            client_requests = rate_limits.get(client_ip, [])
            
            # Filter requests in window
            recent_requests = [req for req in client_requests if req > window_start]
            
            if len(recent_requests) >= max_requests:
                return jsonify({
                    "success": False,
                    "error": "Rate limit exceeded",
                    "retry_after": window - int((now - window_start).total_seconds())
                }), 429
            
            # Add current request
            recent_requests.append(now)
            rate_limits[client_ip] = recent_requests
            
            session.modified = True
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

def require_auth(f: callable) -> callable:
    """Simple authentication decorator"""
    def wrapper(*args, **kwargs):
        # In production, validate JWT token
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"error": "Authentication required"}), 401
        
        token = auth_header.split(' ')[1]
        # Validate token (implement proper JWT validation)
        if token != os.getenv('API_TOKEN', 'test-token'):
            return jsonify({"error": "Invalid token"}), 403
        
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# =============================================================================
# ENHANCED CHATBOT ENGINE
# =============================================================================

class EnhancedUOLIBot:
    """Advanced conversational AI for UOLI with context awareness"""
    
    def __init__(self):
        self.context_store = {}
        self.conversation_memory = {}
        self.user_preferences = {}
        self.intent_patterns = self._load_intent_patterns()
        self.entity_extractors = self._load_entity_extractors()
        logger.info("Enhanced UOLI Bot initialized")
    
    def _load_intent_patterns(self) -> Dict[str, List[str]]:
        """Load comprehensive intent recognition patterns"""
        return {
            # High priority intents
            "admission_inquiry": [
                r'admi(s{1,2}ion|ssions?)',
                r'appl(y|ication|ications?)',
                r'enroll?(ment)?',
                r'regis(ter|tration)',
                r'form',
                r'dead(line|line)',
                r'start date',
                r'when to apply',
                r'how to apply',
                r'require(ment|ments)',
                r'eligibility',
                r'fall 2025',
                r'spring 2026',
                r'lat test',
                r'entry (test|exam)'
            ],
            
            # Program-related intents
            "program_information": [
                r'program(s)?',
                r'course(s)?',
                r'degree(s)?',
                r'major(s)?',
                r'speciali(z|s)ation',
                r'bs ?cs?', r'computer science',
                r'bs ?ai', r'artificial intelligence',
                r'bs ?ba', r'business',
                r'bs ?agr', r'agricultur(e|al)',
                r'bs ?eng', r'english',
                r'llb', r'law',
                r'dpt', r'physical therap(y|ies?)',
                r'b\.?ed', r'education'
            ],
            
            # Fee and financial intents
            "financial_information": [
                r'fee(s)?',
                r'cost(s)?',
                r'tuition',
                r'payment(s)?',
                r'challan',
                r'financial (aid|assistance|support)',
                r'scholar(ship|ships)',
                r'funding',
                r'budget'
            ],
            
            # Academic rules and policies
            "academic_policy": [
                r'rule(s)?',
                r'polic(ies|y)',
                r'regulation(s)?',
                r'guideline(s)?',
                r'procedure(s)?',
                r'attendance',
                r'probation',
                r'grading',
                r'exam(s)?',
                r'test(s)?',
                r'cgpa', r'gpa',
                r'syllabus',
                r'curriculum',
                r'credit hour(s)?'
            ],
            
            # Events and announcements
            "event_inquiry": [
                r'event(s)?',
                r'news?',
                r'update(s)?',
                r'workshop(s)?',
                r'seminar(s)?',
                r'conference(s)?',
                r'meeting(s)?',
                r'convocation',
                r'ceremony',
                r'lecture(s)?',
                r'(recent|latest|past|upcoming|future|next)'
            ],
            
            # Contact and directory
            "contact_information": [
                r'contact(s)?',
                r'phone',
                r'email',
                r'address',
                r'location',
                r'office(s)?',
                r'department(s)?',
                r'faculty',
                r'staff',
                r'(vc|vice chancellor|pro vc|dean|registrar)'
            ],
            
            # Greeting and social
            "greeting": [
                r'hello', r'hi', r'hey', r'good (morning|afternoon|evening)',
                r'assalam[ -]?o[ -]?alaikum', r'wa[ -]?alaikum',
                r'how are you', r'nice to meet you'
            ],
            
            # Help and capabilities
            "help_request": [
                r'help', r'assist', r'support', r'guide(d?)',
                r'what can you do', r'capabilities', r'features',
                r'how (do|does) (it|this) work'
            ],
            
            # Navigation and exploration
            "navigation": [
                r'menu', r'options', r'categories', r'topics',
                r'back', r'previous', r'next', r'main',
                r'search', r'find', r'look up'
            ]
        }
    
    def _load_entity_extractors(self) -> Dict[str, callable]:
        """Load entity extraction functions"""
        return {
            'program_code': self._extract_program_code,
            'semester': self._extract_semester,
            'fee_type': self._extract_fee_type,
            'rule_category': self._extract_rule_category,
            'contact_type': self._extract_contact_type,
            'date': self._extract_date,
            'amount': self._extract_amount
        }
    
    # =============================================================================
    # CORE PROCESSING METHODS
    # =============================================================================
    
    def process_query(self, query: str, user_id: Optional[str] = None, 
                     session_data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Main query processing pipeline with full context awareness
        
        Args:
            query: User input text
            user_id: Unique user identifier
            session_data: Current session context
            
        Returns:
            Complete response with metadata and accessibility info
        """
        if not user_id:
            user_id = str(uuid.uuid4())
        
        # Normalize and validate input
        query = query.strip()
        if not query or len(query) > 1000:
            return self._create_error_response("Invalid query length")
        
        # Initialize session context
        context = self._get_or_create_context(user_id)
        self._update_activity_timestamp(user_id)
        
        # Add to conversation memory
        self._add_to_memory(user_id, "user", query)
        
        try:
            # Multi-stage processing
            intent_result = self._recognize_intent(query, context)
            entity_result = self._extract_entities(query, intent_result.intent, context)
            confidence = self._calculate_confidence(intent_result, entity_result)
            
            # Generate contextual response
            response_data = self._generate_response(
                intent=intent_result.intent,
                entities=entity_result.entities,
                context=context,
                confidence=confidence,
                user_id=user_id
            )
            
            # Post-process and validate
            response_data = self._post_process_response(response_data, context)
            
            # Update context and memory
            self._update_context(user_id, intent_result.intent, entity_result.entities, response_data)
            self._add_to_memory(user_id, "assistant", response_data["response"])
            
            return {
                "success": True,
                "data": response_data,
                "metadata": {
                    "user_id": user_id,
                    "intent": intent_result.intent,
                    "confidence": confidence,
                    "entities_found": len(entity_result.entities),
                    "context_size": len(context),
                    "session_length": self._get_session_length(user_id),
                    "processing_time": response_data.get("processing_time", 0)
                }
            }
            
        except Exception as e:
            logger.error(f"Query processing error for {user_id}: {str(e)}")
            return self._create_error_response(f"Processing error: {str(e)}", user_id)
    
    # =============================================================================
    # INTENT RECOGNITION ENGINE
    # =============================================================================
    
    def _recognize_intent(self, query: str, context: Dict) -> Tuple[str, float]:
        """Advanced intent recognition with context weighting"""
        query_lower = query.lower()
        context_intent = context.get('last_intent', '')
        recent_topics = context.get('recent_topics', [])
        
        # Calculate scores for all intents
        intent_scores = {}
        
        for intent_name, patterns in self.intent_patterns.items():
            score = 0.0
            
            # Pattern matching score
            for pattern in patterns:
                matches = len(re.findall(pattern, query_lower, re.IGNORECASE))
                if matches > 0:
                    score += matches * 2.0  # Base pattern score
            
            # Context relevance boost
            if intent_name == context_intent:
                score += 3.0  # Strong context match
            elif intent_name in recent_topics:
                score += 1.5  # Recent topic boost
            
            # Query length and complexity bonus
            word_count = len(query_lower.split())
            if word_count > 5:
                score += 0.5  # Complex query bonus
            elif word_count < 3:
                score -= 0.5  # Simple query penalty
            
            # Keyword density
            intent_keywords = len([p for p in patterns if re.search(p, query_lower)])
            if intent_keywords > 1:
                score += 1.0  # Multiple keyword match
            
            intent_scores[intent_name] = score
        
        # Handle no clear intent
        if all(score < 1.0 for score in intent_scores.values()):
            # Fallback to context or general
            if context_intent and intent_scores.get(context_intent, 0) > 0:
                best_intent = context_intent
                confidence = intent_scores[context_intent] * 0.8
            else:
                best_intent = "general_inquiry"
                confidence = 0.6
        else:
            # Get highest scoring intent
            best_intent = max(intent_scores, key=intent_scores.get)
            confidence = min(intent_scores[best_intent] * 15, 95)  # Convert to percentage
        
        # Minimum confidence threshold
        if confidence < 40:
            confidence = 40
            best_intent = "general_inquiry"
        
        logger.debug(f"Intent recognized: '{best_intent}' (confidence: {confidence:.1f}%)")
        return best_intent, confidence
    
    # =============================================================================
    # ENTITY EXTRACTION ENGINE
    # =============================================================================
    
    def _extract_entities(self, query: str, intent: str, context: Dict) -> Dict[str, Any]:
        """Comprehensive entity extraction based on intent"""
        entities = {}
        query_lower = query.lower()
        
        # Intent-specific extraction
        extractors = {
            'admission_inquiry': [
                self._extract_semester,
                self._extract_program_code,
                self._extract_fee_type,
                self._extract_test_type
            ],
            'program_information': [
                self._extract_program_code,
                self._extract_program_level,
                self._extract_duration
            ],
            'financial_information': [
                self._extract_fee_type,
                self._extract_program_level,
                self._extract_amount
            ],
            'academic_policy': [
                self._extract_rule_category,
                self._extract_grade,
                self._extract_semester
            ],
            'event_inquiry': [
                self._extract_date_range,
                self._extract_event_type
            ],
            'contact_information': [
                self._extract_contact_type,
                self._extract_person_name,
                self._extract_department
            ]
        }
        
        # Run appropriate extractors
        extractor_list = extractors.get(intent, [self._extract_generic_entities])
        for extractor in extractor_list:
            extractor_result = extractor(query, context)
            entities.update(extractor_result)
        
        # Post-process entities
        entities = self._clean_entities(entities)
        
        logger.debug(f"Extracted entities for '{intent}': {entities}")
        return {"entities": entities, "extraction_confidence": self._calculate_extraction_confidence(entities)}
    
    def _extract_program_code(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract program codes from query"""
        program_mapping = {
            # Undergraduate
            r'bs ?cs?': 'BSCS',
            r'computer ?science': 'BSCS',
            r'cs': 'BSCS',
            r'bs ?ai': 'BSAI',
            r'artificial ?intelligence': 'BSAI',
            r'ai': 'BSAI',
            r'bs ?ba': 'BBA',
            r'business': 'BBA',
            r'management': 'BBA',
            r'bs ?agr': 'BAGR',
            r'agricultur(e|al)': 'BAGR',
            r'bs ?eng': 'BENG',
            r'english': 'BENG',
            r'llb': 'LLB5',
            r'law': 'LLB5',
            r'dpt': 'DPT5',
            r'physical ?therap(y|ies?)': 'DPT5',
            r'b\.?ed': 'BED',
            r'education': 'BED',
            r'teacher ?training': 'BED',
            
            # Graduate
            r'ms ?management': 'MSM',
            r'ms ?m': 'MSM',
            r'management ?science': 'MSM',
            r'ms ?education': 'MSE',
            r'ms ?e': 'MSE',
            r'm\.?phil ?management': 'MPHILM',
            r'm\.?phil ?education': 'MPHILE',
            r'phd ?education': 'PHDE',
            r'ph\.?d': 'PHDE'
        }
        
        query_lower = query.lower()
        for pattern, code in program_mapping.items():
            if re.search(pattern, query_lower):
                return {"program_code": code, "confidence": 0.9}
        
        # Context-based extraction
        if 'last_program' in context:
            return {"program_code": context['last_program'], "confidence": 0.7}
        
        return {"program_code": None, "confidence": 0.0}
    
    def _extract_semester(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract semester information"""
        semester_patterns = {
            r'fall ?2025': 'FALL_2025',
            r'spring ?2026': 'SPRING_2026',
            r'fall': 'FALL_2025',
            r'spring': 'SPRING_2026',
            r'current': 'CURRENT',
            r'next': 'NEXT'
        }
        
        query_lower = query.lower()
        for pattern, semester in semester_patterns.items():
            if re.search(pattern, query_lower):
                return {"semester": semester, "confidence": 0.95}
        
        # Default to current admissions cycle
        return {"semester": 'FALL_2025', "confidence": 0.6}
    
    def _extract_fee_type(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract fee type information"""
        fee_patterns = {
            r'admi(s{1,2}ion|ssions?) ?fee': 'admission_fee',
            r'tuition': 'tuition_fee',
            r'regular': 'regular_fee',
            r'scholar(ship|ships)': 'scholarship',
            r'financial ?aid': 'financial_aid',
            r'hostel': 'hostel_fee',
            r'transport': 'transport_fee'
        }
        
        query_lower = query.lower()
        for pattern, fee_type in fee_patterns.items():
            if re.search(pattern, query_lower):
                return {"fee_type": fee_type, "confidence": 0.9}
        
        return {"fee_type": 'general', "confidence": 0.5}
    
    def _extract_rule_category(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract academic rule category"""
        rule_patterns = {
            r'attendance?': 'attendance',
            r'probation': 'probation',
            r'grade(s?)': 'grading',
            r'exam(s?)': 'examinations',
            r'test(s?)': 'examinations',
            r'cgpa|gpa': 'grading',
            r'syllabus': 'curriculum',
            r'credit': 'course_load',
            r'semester': 'semester_policy'
        }
        
        query_lower = query.lower()
        for pattern, category in rule_patterns.items():
            if re.search(pattern, query_lower):
                return {"rule_category": category, "confidence": 0.9}
        
        return {"rule_category": 'general', "confidence": 0.5}
    
    def _extract_contact_type(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract contact type"""
        contact_patterns = {
            r'admi(s{1,2}ion|ssions?)': 'admissions',
            r'registrar': 'registrar',
            r'library': 'library',
            r'hostel': 'hostel',
            r'vc|vice ?chancellor': 'vice_chancellor',
            r'pro ?vc': 'pro_vice_chancellor',
            r'dean': 'dean',
            r'computer ?science': 'computer_science',
            r'business': 'business',
            r'education': 'education'
        }
        
        query_lower = query.lower()
        for pattern, contact_type in contact_patterns.items():
            if re.search(pattern, query_lower):
                return {"contact_type": contact_type, "confidence": 0.9}
        
        return {"contact_type": 'general', "confidence": 0.5}
    
    def _extract_date(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract date information"""
        # Simple date patterns - expand with dateparser for production
        date_patterns = [
            r'\b(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})\b',  # DD/MM/YYYY
            r'\b(\d{4})[-/](\d{1,2})[-/](\d{1,2})\b',  # YYYY/MM/DD
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}(?:,\s+\d{4})?\b',
            r'\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\.?\s+\d{4}?\b'
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            if matches:
                return {"dates": matches[:3], "confidence": 0.8}
        
        return {"dates": [], "confidence": 0.0}
    
    def _extract_amount(self, query: str, context: Dict) -> Dict[str, str]:
        """Extract monetary amounts"""
        amount_pattern = r'rs?\.? ?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        matches = re.findall(amount_pattern, query, re.IGNORECASE)
        
        if matches:
            return {"amounts": [match[0].replace(',', '') for match in matches], "confidence": 0.85}
        
        return {"amounts": [], "confidence": 0.0}
    
    def _extract_generic_entities(self, query: str, context: Dict) -> Dict[str, str]:
        """Generic entity extraction for unknown intents"""
        return {
            "query_length": len(query),
            "word_count": len(query.split()),
            "has_question": query.endswith('?'),
            "confidence": 0.3
        }
    
    def _clean_entities(self, entities: Dict) -> Dict:
        """Clean and normalize extracted entities"""
        cleaned = {}
        
        for key, value in entities.items():
            if value is None or value == [] or (isinstance(value, str) and not value.strip()):
                continue
            
            if isinstance(value, list) and len(value) == 0:
                continue
            
            # Normalize keys
            clean_key = key.replace('_', '').lower()
            
            # Type-specific cleaning
            if isinstance(value, str):
                cleaned[clean_key] = value.strip()
            elif isinstance(value, list):
                cleaned[clean_key] = [v.strip() if isinstance(v, str) else v for v in value]
            else:
                cleaned[clean_key] = value
        
        return cleaned
    
    # =============================================================================
    # RESPONSE GENERATION ENGINE
    # =============================================================================
    
    def _generate_response(self, intent: str, entities: Dict, context: Dict, 
                          confidence: float, user_id: str) -> Dict[str, Any]:
        """Generate rich, context-aware response"""
        start_time = datetime.now()
        
        response_generators = {
            'admission_inquiry': self._generate_admission_response,
            'program_information': self._generate_program_response,
            'financial_information': self._generate_fee_response,
            'academic_policy': self._generate_policy_response,
            'event_inquiry': self._generate_event_response,
            'contact_information': self._generate_contact_response,
            'greeting': self._generate_greeting_response,
            'help_request': self._generate_help_response,
            'navigation': self._generate_navigation_response
        }
        
        generator = response_generators.get(intent, self._generate_general_response)
        raw_response = generator(entities, context, confidence)
        
        # Enhance with accessibility features
        enhanced_response = self._enhance_accessibility(raw_response, intent, confidence)
        
        # Add processing metadata
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            "response": enhanced_response,
            "intent": intent,
            "entities": entities,
            "confidence": confidence,
            "context_summary": self._summarize_context(context),
            "suggested_actions": self._generate_suggested_actions(intent, entities),
            "processing_time": processing_time
        }
    
    def _generate_admission_response(self, entities: Dict, context: Dict, 
                                   confidence: float) -> str:
        """Generate comprehensive admission response"""
        semester = entities.get('semester', 'FALL_2025')
        program_code = entities.get('program_code')
        fee_type = entities.get('fee_type', 'general')
        
        # Base response structure
        response_parts = []
        
        # Header with key information
        deadline = UOLI_KB['admissions']['fall_2025']['deadline']
        contact_phone = UOLI_KB['admissions']['fall_2025']['contact']['phone']
        
        header = f"""
<div role="alertdialog" aria-labelledby="admission-header" aria-describedby="admission-details">
    <header id="admission-header">
        <h2>🎓 Fall 2025 Admissions - University of Loralai</h2>
        <div class="admission-status">
            <span class="status-badge open" aria-label="Admissions status">📢 OPEN NOW</span>
            <span class="deadline" aria-label="Application deadline">{deadline}</span>
        </div>
    </header>
"""
        
        response_parts.append(header)
        
        # Quick stats
        stats_section = f"""
    <section class="admission-stats" aria-labelledby="stats-heading">
        <h3 id="stats-heading">Key Information</h3>
        <div class="stats-grid">
            <div class="stat-item" aria-label="Application fee range">
                <span class="stat-label">💰 Application Fee</span>
                <span class="stat-value">Rs. 1,500 - 3,000</span>
            </div>
            <div class="stat-item" aria-label="Contact number">
                <span class="stat-label">📞 Contact</span>
                <span class="stat-value">{contact_phone}</span>
            </div>
            <div class="stat-item" aria-label="Required test">
                <span class="stat-label">📝 Entry Test</span>
                <span class="stat-value">Mandatory for all programs</span>
            </div>
        </div>
    </section>
"""
        
        response_parts.append(stats_section)
        
        # Program-specific information if requested
        if program_code:
            program_info = self._get_program_info(program_code)
            if program_info:
                program_section = f"""
    <section class="program-highlight" aria-labelledby="program-{program_code}-info">
        <h3 id="program-{program_code}-info">🎯 {program_info['name']}</h3>
        <div class="program-card">
            <div class="program-details">
                <span class="detail-item" aria-label="Program duration">
                    <strong>Duration:</strong> {program_info['duration']}
                </span>
                <span class="detail-item" aria-label="Eligibility criteria">
                    <strong>Eligibility:</strong> {program_info['eligibility']}
                </span>
                <span class="detail-item" aria-label="Application fee">
                    <strong>Fee:</strong> {program_info['fee']}
                </span>
            </div>
            <div class="program-action">
                <button class="action-btn primary" onclick="getProgramDetails('{program_code}')" 
                        aria-label="Get detailed information about {program_info['name']}">
                    📋 Get Details
                </button>
            </div>
        </div>
    </section>
"""
                response_parts.append(program_section)
        
        # Application process steps
        steps_section = """
    <section class="application-process" aria-labelledby="process-heading">
        <h3 id="process-heading">📋 Application Process</h3>
        <ol class="step-list" aria-label="Step-by-step application process">
"""
        
        for step in UOLI_KB['admissions']['fall_2025']['process']:
            step_html = f"""
            <li class="step-item" id="step-{step['step']}" aria-label="Step {step['step']}: {step['title']}">
                <div class="step-number">{step['step']}</div>
                <div class="step-content">
                    <strong>{step['title']}</strong>
                    <p>{step['description']}</p>
                    {f'<span class="step-required" aria-label="Required">Required</span>' if step.get('required', False) else ''}
                </div>
            </li>
"""
            steps_section += step_html
        
        steps_section += """
        </ol>
    </section>
"""
        response_parts.append(steps_section)
        
        # Quick actions
        actions_section = f"""
    <section class="quick-actions-section" aria-labelledby="actions-heading">
        <h3 id="actions-heading">⚡ Quick Actions</h3>
        <div class="action-buttons" role="group" aria-label="Admission quick actions">
            <button class="action-btn primary" onclick="downloadApplicationForm()" 
                    aria-label="Download application form">
                📥 Download Form
            </button>
            <button class="action-btn secondary" onclick="callAdmissionsOffice()" 
                    aria-label="Contact admissions office">
                📞 Call Admissions ({contact_phone})
            </button>
            <button class="action-btn" onclick="checkEligibility()" 
                    aria-label="Check program eligibility">
                🎯 Check Eligibility
            </button>
        </div>
    </section>
"""
        
        response_parts.append(actions_section)
        
        # Footer with additional info
        footer = f"""
    <footer class="admission-footer" role="contentinfo">
        <div class="footer-info">
            <p aria-label="Important note"><strong>⚠️ Important:</strong> 
            LLB requires HEC LAT, MS/MPhil requires GAT (50% minimum)</p>
            <p aria-label="Next steps">After submission, track your application status at 
            <a href="https://uoli.edu.pk/admissions" target="_blank" rel="noopener">admissions portal</a></p>
        </div>
        <div class="footer-actions">
            <button class="action-btn small secondary" onclick="askSpecificQuestion()" 
                    aria-label="Ask specific admission question">
                ❓ Ask Specific Question
            </button>
        </div>
    </footer>
</div>

<script>
function downloadApplicationForm() {{
    window.open('https://uoli.edu.pk/admissions', '_blank');
    gtag?.('event', 'download_form_click', {{'event_category': 'admissions'}});
}}

function callAdmissionsOffice() {{
    window.location.href = 'tel:{contact_phone}';
}}

function checkEligibility() {{
    window.chatbot?.sendQuickMessage('check my eligibility for BSCS');
}}

function getProgramDetails(code) {{
    window.chatbot?.sendQuickMessage(`tell me about {code.toLowerCase()}`);
}}

function askSpecificQuestion() {{
    window.chatbot?.sendQuickMessage('I have a specific question about admissions');
}}
</script>
"""
        
        response_parts.append(footer)
        
        return ''.join(response_parts)
    
    def _generate_program_response(self, entities: Dict, context: Dict, 
                                  confidence: float) -> str:
        """Generate detailed program information response"""
        program_code = entities.get('program_code')
        program_level = entities.get('program_level', 'undergraduate')
        
        if not program_code:
            # General programs overview
            return self._generate_programs_overview(context)
        
        # Get program details
        program_info = self._get_program_info(program_code)
        if not program_info:
            return self._generate_program_not_found(program_code)
        
        # Generate detailed response
        response_parts = []
        
        # Program header
        header = f"""
<div role="article" aria-labelledby="program-{program_code}-header">
    <header id="program-{program_code}-header">
        <h2>{program_info['name']}</h2>
        <div class="program-meta">
            <span class="meta-item duration" aria-label="Program duration">
                📅 {program_info['duration']} ({program_info.get('semesters', 8)} semesters)
            </span>
            <span class="meta-item credits" aria-label="Credit hours">
                📚 {program_info.get('credits', 'N/A')} credits
            </span>
            <span class="meta-item level" aria-label="Program level">
                {'🎓 Undergraduate' if program_level == 'undergraduate' else '📈 Graduate'}
            </span>
        </div>
    </header>
"""
        response_parts.append(header)
        
        # Program overview
        overview = f"""
    <section class="program-overview" aria-labelledby="overview-{program_code}">
        <h3 id="overview-{program_code}">📖 Program Overview</h3>
        <p>{program_info.get('description', 'Comprehensive program meeting HEC standards with experienced faculty and modern facilities.')}</p>
        <div class="program-highlights">
            <div class="highlight-item" aria-label="HEC approved">
                <i class="fas fa-check-circle" aria-hidden="true"></i>
                <span>HEC Approved Curriculum</span>
            </div>
            <div class="highlight-item" aria-label="Experienced faculty">
                <i class="fas fa-graduation-cap" aria-hidden="true"></i>
                <span>Experienced Faculty</span>
            </div>
            <div class="highlight-item" aria-label="Modern facilities">
                <i class="fas fa-building" aria-hidden="true"></i>
                <span>Modern Facilities</span>
            </div>
        </div>
    </section>
"""
        response_parts.append(overview)
        
        # Admission requirements
        eligibility = program_info.get('eligibility', 'Intermediate with minimum 50% marks')
        admission_fee = program_info.get('fee_per_semester', 'Rs. 8,500')
        
        admission_section = f"""
    <section class="admission-requirements" aria-labelledby="admission-{program_code}">
        <h3 id="admission-{program_code}">🎯 Admission Requirements</h3>
        <div class="requirements-grid">
            <div class="requirement-item" aria-label="Academic eligibility">
                <span class="requirement-label">📚 Academic:</span>
                <span class="requirement-value">{eligibility}</span>
            </div>
            <div class="requirement-item" aria-label="Application fee">
                <span class="requirement-label">💰 Fee:</span>
                <span class="requirement-value">{admission_fee}/semester</span>
            </div>
            <div class="requirement-item" aria-label="Entry test">
                <span class="requirement-label">📝 Test:</span>
                <span class="requirement-value">{program_info.get('test', 'University Entry Test')}</span>
            </div>
            <div class="requirement-item" aria-label="Deadline">
                <span class="requirement-label">📅 Deadline:</span>
                <span class="requirement-value">August 18, 2025</span>
            </div>
        </div>
    </section>
"""
        response_parts.append(admission_section)
        
        # Curriculum highlights
        curriculum = self._get_curriculum_highlights(program_code)
        curriculum_section = f"""
    <section class="curriculum-highlights" aria-labelledby="curriculum-{program_code}">
        <h3 id="curriculum-{program_code}">📚 Curriculum Highlights</h3>
        <div class="curriculum-grid">
"""
        
        for i, course in enumerate(curriculum[:6], 1):
            curriculum_section += f"""
            <div class="course-item" aria-label="Course {i}: {course['title']}">
                <span class="course-number">{i}.</span>
                <div class="course-details">
                    <strong>{course['title']}</strong>
                    <span class="course-credits">{course['credits']} credits</span>
                </div>
            </div>
"""
        
        curriculum_section += f"""
            {f'<button class="view-full-btn" onclick="viewFullCurriculum(\'{program_code}\')" aria-label="View complete {program_info["name"]} curriculum">View Full Curriculum ({len(curriculum)} courses)</button>' if len(curriculum) > 6 else ''}
        </div>
    </section>
"""
        response_parts.append(curriculum_section)
        
        # Career opportunities
        careers = program_info.get('career_paths', [])
        careers_section = f"""
    <section class="career-opportunities" aria-labelledby="careers-{program_code}">
        <h3 id="careers-{program_code}">💼 Career Opportunities</h3>
        <div class="career-list">
"""
        
        for career in careers[:4]:
            careers_section += f"""
            <div class="career-item" aria-label="Career option: {career}">
                <i class="fas fa-briefcase" aria-hidden="true"></i>
                <span>{career}</span>
            </div>
"""
        
        careers_section += f"""
        </div>
        {f'<button class="more-careers-btn" onclick="viewAllCareers(\'{program_code}\')" aria-label="View all {len(careers)} career options">+{len(careers) - 4} more careers</button>' if len(careers) > 4 else ''}
    </section>
"""
        response_parts.append(careers_section)
        
        # Quick actions
        actions = f"""
    <section class="program-actions" aria-labelledby="actions-{program_code}">
        <h3 id="actions-{program_code}">🚀 Quick Actions</h3>
        <div class="action-grid">
            <button class="action-btn primary" onclick="applyForProgram('{program_code}')" 
                    aria-label="Apply for {program_info['name']}">
                🎯 Apply Now
            </button>
            <button class="action-btn secondary" onclick="downloadSyllabus('{program_code}')" 
                    aria-label="Download {program_info['name']} syllabus">
                📥 Download Syllabus
            </button>
            <button class="action-btn" onclick="scheduleCounseling('{program_code}')" 
                    aria-label="Schedule counseling for {program_info['name']}">
                💬 Schedule Counseling
            </button>
            <button class="action-btn small" onclick="comparePrograms('{program_code}')" 
                    aria-label="Compare {program_info['name']} with other programs">
                ⚖️ Compare Programs
            </button>
        </div>
    </section>
"""
        response_parts.append(actions)
        
        # Footer with additional resources
        footer = f"""
    <footer class="program-footer">
        <div class="resource-links">
            <a href="https://uoli.edu.pk/{program_code.lower()}" target="_blank" 
               aria-label="Official {program_info['name']} page">
                🌐 Official Program Page
            </a>
            <a href="mailto:{self._get_department_email(program_code)}" 
               aria-label="Contact {program_info['name']} department">
                📧 Department Contact
            </a>
        </div>
        <div class="feedback">
            <button class="feedback-btn" onclick="provideFeedback('{program_code}')" 
                    aria-label="Provide feedback about program information">
                💡 Was this helpful?
            </button>
        </div>
    </footer>
</div>

<script>
function applyForProgram(code) {{
    window.open('https://uoli.edu.pk/admissions#{{code.toLowerCase()}}', '_blank');
}}

function downloadSyllabus(code) {{
    window.chatbot?.sendQuickMessage(`send me the syllabus for {{code.toLowerCase()}}`);
}}

function scheduleCounseling(code) {{
    window.chatbot?.sendQuickMessage(`I want to schedule counseling for {{code.toLowerCase()}}`);
}}

function comparePrograms(code) {{
    window.chatbot?.sendQuickMessage(`compare {{code.toLowerCase()}} with other programs`);
}}

function viewFullCurriculum(code) {{
    window.chatbot?.sendQuickMessage(`show me the complete curriculum for {{code.toLowerCase()}}`);
}}

function viewAllCareers(code) {{
    window.chatbot?.sendQuickMessage(`what are all career options for {{code.toLowerCase()}}`);
}}

function provideFeedback(code) {{
    window.chatbot?.sendQuickMessage(`the {{code.toLowerCase()}} information was helpful`);
}}
</script>
"""
        
        response_parts.append(footer)
        
        return ''.join(response_parts)
    
    def _generate_programs_overview(self, context: Dict) -> str:
        """Generate general programs overview"""
        undergraduate_count = len(UOLI_KB['programs']['undergraduate'])
        graduate_count = len(UOLI_KB['programs']['graduate'])
        
        response = f"""
<div role="navigation" aria-label="Academic programs overview">
    <header>
        <h2>📚 Academic Programs at University of Loralai</h2>
        <p aria-label="Program statistics">
            <strong>{undergraduate_count + graduate_count} total programs</strong> 
            across various disciplines
        </p>
    </header>
    
    <section class="program-categories">
        <div class="category-section" aria-labelledby="undergraduate-section">
            <h3 id="undergraduate-section">🎓 Undergraduate Programs</h3>
            <p aria-label="Undergraduate programs summary">
                {undergraduate_count} programs • 4-5 years duration • HEC approved
            </p>
            <div class="program-preview-grid">
"""
        
        # Show top 4 undergraduate programs
        for program in UOLI_KB['programs']['undergraduate'][:4]:
            response += f"""
                <button class="program-preview" onclick="selectProgram('{program['code']}')" 
                        aria-label="View {program['name']} details">
                    <div class="preview-icon">
                        <i class="fas fa-graduation-cap" aria-hidden="true"></i>
                    </div>
                    <h4>{program['name']}</h4>
                    <span class="preview-meta">{program['duration']} • {program.get('credits', 'N/A')} credits</span>
                </button>
"""
        
        response += f"""
            </div>
            <button class="view-all-btn" onclick="viewAllUndergraduate()" 
                    aria-label="View all {undergraduate_count} undergraduate programs">
                View All Programs ({undergraduate_count})
            </button>
        </div>
        
        <div class="category-section" aria-labelledby="graduate-section">
            <h3 id="graduate-section">📈 Graduate Programs</h3>
            <p aria-label="Graduate programs summary">
                {graduate_count} programs • Research focused • Thesis required
            </p>
            <div class="program-preview-grid">
"""
        
        # Show top 3 graduate programs
        for program in UOLI_KB['programs']['graduate'][:3]:
            response += f"""
                <button class="program-preview" onclick="selectProgram('{program['code']}')" 
                        aria-label="View {program['name']} details">
                    <div class="preview-icon">
                        <i class="fas fa-mortar-board" aria-hidden="true"></i>
                    </div>
                    <h4>{program['name']}</h4>
                    <span class="preview-meta">{program['duration']} • {program.get('credits', 'N/A')} credits</span>
                </button>
"""
        
        response += f"""
            </div>
            <button class="view-all-btn" onclick="viewAllGraduate()" 
                    aria-label="View all {graduate_count} graduate programs">
                View All Programs ({graduate_count})
            </button>
        </div>
    </section>
    
    <section class="program-features" aria-labelledby="features-heading">
        <h3 id="features-heading">✨ Why Choose UOLI Programs?</h3>
        <div class="features-grid">
            <div class="feature-item" aria-label="HEC recognition">
                <i class="fas fa-certificate" aria-hidden="true"></i>
                <span>HEC Recognized Degrees</span>
            </div>
            <div class="feature-item" aria-label="Experienced faculty">
                <i class="fas fa-chalkboard-teacher" aria-hidden="true"></i>
                <span>100+ Experienced Faculty</span>
            </div>
            <div class="feature-item" aria-label="Modern facilities">
                <i class="fas fa-building" aria-hidden="true"></i>
                <span>Modern Campus Facilities</span>
            </div>
            <div class="feature-item" aria-label="Industry connections">
                <i class="fas fa-handshake" aria-hidden="true"></i>
                <span>Industry Connections</span>
            </div>
            <div class="feature-item" aria-label="95% graduation">
                <i class="fas fa-chart-line" aria-hidden="true"></i>
                <span>95% Graduation Rate</span>
            </div>
            <div class="feature-item" aria-label="Financial aid">
                <i class="fas fa-university" aria-hidden="true"></i>
                <span>Financial Aid Available</span>
            </div>
        </div>
    </section>
    
    <div class="program-actions" role="group" aria-label="Program selection actions">
        <button class="action-btn primary" onclick="startAdmissionProcess()" 
                aria-label="Start admission process">
            🎯 Start Admission Process
        </button>
        <button class="action-btn secondary" onclick="requestCounseling()" 
                aria-label="Request academic counseling">
            💬 Request Counseling
        </button>
        <button class="action-btn" onclick="viewFeeStructure()" 
                aria-label="View complete fee structure">
            💰 View Fee Structure
        </button>
    </div>
</div>

<script>
function selectProgram(code) {{
    window.chatbot?.sendQuickMessage(`tell me about {{code.toLowerCase()}} program`);
}}

function viewAllUndergraduate() {{
    window.chatbot?.sendQuickMessage('list all undergraduate programs with details');
}}

function viewAllGraduate() {{
    window.chatbot?.sendQuickMessage('list all graduate programs with details');
}}

function startAdmissionProcess() {{
    window.chatbot?.sendQuickMessage('guide me through the admission process');
}}

function requestCounseling() {{
    window.chatbot?.sendQuickMessage('I need academic counseling for program selection');
}}

function viewFeeStructure() {{
    window.chatbot?.sendQuickMessage('show me the complete fee structure for all programs');
}}
</script>
"""
        
        return response
    
    def _get_program_info(self, code: str) -> Optional[Dict]:
        """Get detailed program information by code"""
        # Search in undergraduate programs
        for program in UOLI_KB['programs']['undergraduate']:
            if program['code'].upper() == code.upper():
                return program
        
        # Search in graduate programs
        for program in UOLI_KB['programs']['graduate']:
            if program['code'].upper() == code.upper():
                return program
        
        return None
    
    def _get_curriculum_highlights(self, program_code: str) -> List[Dict]:
        """Get curriculum highlights for a program"""
        # This is a simplified version - in production, load from database
        curriculum_samples = {
            'BSCS': [
                {'title': 'Programming Fundamentals', 'credits': 3},
                {'title': 'Data Structures & Algorithms', 'credits': 3},
                {'title': 'Database Systems', 'credits': 3},
                {'title': 'Software Engineering', 'credits': 3},
                {'title': 'Artificial Intelligence', 'credits': 3},
                {'title': 'Web Development', 'credits': 3}
            ],
            'BSAI': [
                {'title': 'Machine Learning', 'credits': 3},
                {'title': 'Neural Networks', 'credits': 3},
                {'title': 'Computer Vision', 'credits': 3},
                {'title': 'Natural Language Processing', 'credits': 3},
                {'title': 'Deep Learning', 'credits': 3},
                {'title': 'AI Ethics', 'credits': 3}
            ],
            'BBA': [
                {'title': 'Financial Accounting', 'credits': 3},
                {'title': 'Marketing Management', 'credits': 3},
                {'title': 'Human Resource Management', 'credits': 3},
                {'title': 'Business Statistics', 'credits': 3},
                {'title': 'Organizational Behavior', 'credits': 3},
                {'title': 'Strategic Management', 'credits': 3}
            ]
        }
        
        return curriculum_samples.get(program_code.upper(), [
            {'title': 'Core Course 1', 'credits': 3},
            {'title': 'Core Course 2', 'credits': 3},
            {'title': 'Core Course 3', 'credits': 3},
            {'title': 'Core Course 4', 'credits': 3},
            {'title': 'Core Course 5', 'credits': 3},
            {'title': 'Core Course 6', 'credits': 3}])