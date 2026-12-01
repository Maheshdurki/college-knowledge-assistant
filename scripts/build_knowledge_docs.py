"""
Build comprehensive ESUT knowledge base PDFs with exact official website data.
Includes full faculty rosters (CSE, IT, Mining, EEE, ECE), Library statistics,
2026 General Holidays Circular, and 2026-2027 Academic Almanac.
Run: python scripts/build_knowledge_docs.py
"""
import argparse
import os
import sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import mm

ROOT = Path(__file__).parent.parent

_parser = argparse.ArgumentParser(add_help=False)
_parser.add_argument("--force", action="store_true", help="Overwrite existing PDF files.")
_args, _ = _parser.parse_known_args()
FORCE_OVERWRITE = _args.force


def make_pdf(rel_path: str, title: str, sections: list):
    out = ROOT / rel_path
    if out.exists() and not FORCE_OVERWRITE:
        print(f"  - Preserved existing PDF (pass --force to overwrite): {rel_path}")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(out), pagesize=A4,
                            rightMargin=18*mm, leftMargin=18*mm,
                            topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=15, spaceAfter=8)
    h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12, spaceAfter=6, textColor=(0.05, 0.3, 0.6))
    body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, spaceAfter=5, leading=15)
    story = [Paragraph(title, h1), Spacer(1, 6)]
    for heading, paras in sections:
        story.append(Paragraph(heading, h2))
        for p in paras:
            story.append(Paragraph(str(p), body))
        story.append(Spacer(1, 6))
    doc.build(story)
    print(f"  ✓ {rel_path}")

# ═══════════════════════════════════════════════════════════════════
# 1. GENERAL / ABOUT / VISION / MISSION / CONTACT
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/general/ESUT_About_University.pdf",
"Dr. Manmohan Singh Earth Sciences University (ESUT) – Complete University Guide", [
("About the University", [
    "Dr. Manmohan Singh Earth Sciences University of Telangana (ESUT / Dr. MSESUT) is a state university established by the Government of Telangana, located at M.E. Complex, Bhadradri Kothagudem, Telangana, India – 507118 / 507101.",
    "Originally established as University College of Engineering (UCE), Kakatiya University, Kothagudem, it was renamed and upgraded to an independent state university – Dr. Manmohan Singh Earth Sciences University – through a Telangana Government Order (G.O.) and State Gazette Notification.",
    "The university is approved by AICTE New Delhi with Permanent Institution ID: 1-494515831. Official Website: https://dresut.vercel.app/ and https://kakatiya.ac.in/",
]),
("Official Contact Information", [
    "Address: M.E. Complex, Bhadradri Kothagudem, Telangana, India – 507118.",
    "Registrar / Office Phone: +91 8500378530",
    "General Contact Phone: +91 8500378531",
    "Official Email: registrardrmsesut@gmail.com",
    "Training & Placement Cell Email: tpoucekgm@gmail.com",
    "Training & Placement Officer Mobile: +91 9493005765",
]),
("Vision of the Institute", [
    "The Vision of the Institute is to generate and propagate knowledge through a pleasant blending of Engineering and Technology.",
    "To serve the society by developing a modern technology in students' finely tuned intellectual, cultural, ethical and humane sensitivities, encouraging a scientific temper and promoting professional and technological expertise.",
]),
("Mission of the Institute", [
    "• To achieve quality in Teaching and Research.",
    "• To generate, propagate and preserve knowledge.",
    "• To enable empowerment through knowledge and information.",
    "• Advancement of knowledge in Engineering and Technology.",
    "• Promote learning in free thinking and innovative environment.",
    "• Cultivate skills, attitudes to promote knowledge creation.",
]),
("University Administration", [
    "Chancellor: Constitutional / Honoris Causa Head of the University.",
    "Vice Chancellor: Chief academic and executive leader.",
    "Registrar: Head of university administration. Contact: +91 8500378530, registrardrmsesut@gmail.com.",
    "Principal: Dr. T. Jaganmohan Raju – Principal & Head of Department.",
    "Dean (Academics): Dr. M. Sadanandam – Professor, Department of Computer Science & Engineering.",
    "Head of Department (HoD) CSE: Dr. K. Kishore Kumar – Associate Professor & HoD, Computer Science & Engineering.",
    "Head of Department (HoD) Mining: Dr. T. Jaganmohan Raju – Associate Professor & HoD, Mining Engineering.",
    "Head of Department (HoD) EEE: Dr. T. Jaganmohan Raju (Principal & HoD) / Dr. V. Ramu (I/c HoD), Electrical & Electronics Engineering.",
    "Training & Placement Officer (TPO): Dr. V. Ramu – Officer Incharge, Training & Placement.",
    "Controller of Examinations: Oversees all exams, evaluations, notifications, and results.",
    "Joint Director, Boys Hostels: Sri G. Gopi Krishna – Mobile: 9290799451.",
    "Joint Director, Girls Hostels: Smt. K. Sravanthi – Mobile: 9393988497.",
    "Incharge – Library: Dr. E. Hari Krishna – Email: hari_etta@kakatiya.ac.in.",
]),
("Courses and Academic Programs", [
    "B.Tech (4-Year / 8-Semester Undergraduate Programs): Computer Science Engineering (CSE), Mining Engineering, Electronics & Communication Engineering (ECE), Electrical & Electronics Engineering (EEE), Information Technology (IT).",
    "B.Sc (3-Year Programs): Environmental Science, Geology.",
    "M.Sc (2-Year Postgraduate Programs): Environmental Science, Geology.",
    "H&S: Department of Humanities and Sciences supporting foundation engineering courses.",
]),
("College Fee Structure (Regular & Self-Finance)", [
    "Regular Candidates College / Tuition Fee: Free (No college tuition fee for regular students).",
    "Self-Finance Students (With Scholarship): Rs. 30,000 per year.",
    "Self-Finance Students (Without Scholarship): Rs. 70,000 per year.",
    "Annual Maintenance Fee (for ALL Regular and Self-Finance candidates): Rs. 2,400 per year.",
    "Semester Examination Fee: Rs. 1,200 per semester.",
    "Online Fee Payment: Paid through SBI E-Collect portal (corpID: 909751).",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 2. PLACEMENTS & RECRUITMENT STATISTICS (OFFICIAL DATA)
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/placements/ESUT_Placements.pdf",
"ESUT Training & Placement Cell – Placements, Packages & Recruiters", [
("Training & Placement Cell Overview", [
    "The Training & Placement Cell of ESUT provides all possible assistance to its top-ranked students and meets the recruitment needs of national and multinational organisations.",
    "Head of Cell: Dr. V. Ramu – Professor designated as Officer Incharge, Training & Placement.",
    "Assisted by Student Placement Coordinators and qualified faculty.",
    "Location: Located at the Academic & Planning Department in the University's Administrative building.",
    "Contact TPO: Dr. V. Ramu, Mobile: +91 9493005765, Email: tpoucekgm@gmail.com.",
]),
("Key Placement Highlights & Success Rate", [
    "Over 90% of the students secure job offers before they complete their academics.",
    "Students are exposed to the actual work environment of various core and IT industries through industrial visits and internships.",
    "The Cell maintains an extensive library of resource books for self-improvement and job search.",
    "Computerization of all placement activities is fully in progress.",
    "Highest Salary Package: 15.95 LPA offered by VEDANTA to Mining Engineering students.",
]),
("Recruiting Companies & Salary Packages", [
    "1. VEDANTA – Package: 15.95 LPA (Mining Engineering, Highest Package on Campus).",
    "2. Renew Power Pvt Ltd – Package: 5.75 LPA (Electrical & Electronics Engineering - EEE).",
    "3. The Ramco Cements Limited – Package: 5.00 LPA (Mining Engineering).",
    "4. Sigma Advanced Systems Pvt Ltd – Package: 3.50 LPA (ECE and CSE Departments).",
    "5. QSpiders / JSpiders (Yantra Software Solutions Pvt Ltd) – Package: 3.50 LPA (CSE, IT, ECE, EEE Departments).",
    "6. TCS (Tata Consultancy Services) – Package: 3.36 LPA (Computer Science Engineering - CSE).",
]),
("Official Student Placement Records – VEDANTA (15.95 LPA)", [
    "Academic Year 2023-24 (15.95 LPA - Mining Engineering):",
    "• A Vana Krishna (Mining) – 15.95 LPA – VEDANTA",
    "• B Sai (Mining) – 15.95 LPA – VEDANTA",
    "• B Suresh (Mining) – 15.95 LPA – VEDANTA",
    "• P Hemanth Kumar (Mining) – 15.95 LPA – VEDANTA",
    "• J Sandhya Rani (Mining) – 15.95 LPA – VEDANTA",
    "• K Sravya (Mining) – 15.95 LPA – VEDANTA",
    "Academic Year 2022-23 (15.95 LPA - Mining Engineering):",
    "• Mohammad Taj (Mining) – 15.95 LPA – VEDANTA",
    "• Madasu Siddhartha Rao (Mining) – 15.95 LPA – VEDANTA",
    "• Mugithe Sandeep (Mining) – 15.95 LPA – VEDANTA",
    "• Gunda Sriram (Mining) – 15.95 LPA – VEDANTA",
    "• Gajjala Keerthi (Mining) – 15.95 LPA – VEDANTA",
    "• P. Akhileshwar Reddy (Mining) – 15.95 LPA – VEDANTA",
    "• Muthyam Rakesh (Mining) – 15.95 LPA – VEDANTA",
    "• Bandaru Devendar (Mining) – 15.95 LPA – VEDANTA",
    "• Bellamkonda Nageshwari (Mining) – 15.95 LPA – VEDANTA",
    "• Ellutam Thirupathi (Mining) – 15.95 LPA – VEDANTA",
    "• Saiteja Thabeti (Mining) – 15.95 LPA – VEDANTA",
    "• Challa Gayathri (Mining) – 15.95 LPA – VEDANTA",
    "• Ijjagani Satya Manideep (Mining) – 15.95 LPA – VEDANTA",
    "• Kota Nikitha Devi (Mining) – 15.95 LPA – VEDANTA",
]),
("Official Student Placement Records – Renew Power (5.75 LPA - EEE)", [
    "Renew Power Pvt Ltd recruited 11 EEE students at 5.75 LPA:",
    "• Anaparthi Jayanthi (EEE) – 5.75 LPA – Renew Power",
    "• Shyamakuri Madhu (EEE) – 5.75 LPA – Renew Power",
    "• Ankilla Ranjith (EEE) – 5.75 LPA – Renew Power",
    "• Shaik Waseem Akram (EEE) – 5.75 LPA – Renew Power",
    "• Vikas Ankam (EEE) – 5.75 LPA – Renew Power",
    "• Sunkapaka Sai Sathwik (EEE) – 5.75 LPA – Renew Power",
    "• Vadla Mallikarjun (EEE) – 5.75 LPA – Renew Power",
    "• Morla Anusha (EEE) – 5.75 LPA – Renew Power",
    "• Jatipiti Saipriya (EEE) – 5.75 LPA – Renew Power",
    "• Pasupuleti Satya Dheeraj (EEE) – 5.75 LPA – Renew Power",
    "• Gugulothu Kalyani (EEE) – 5.75 LPA – Renew Power",
]),
("Official Student Placement Records – QSpiders, Ramco Cements, TCS & Sigma", [
    "QSpiders / JSpiders (Yantra Software Solutions Pvt Ltd – 3.50 LPA):",
    "• Mahesh Kasani (ECE) – 3.50 LPA – QSpiders",
    "• Batthula Sai Kumar (ECE) – 3.50 LPA – QSpiders",
    "• Mallikarjun Vadla (EEE) – 3.50 LPA – QSpiders",
    "• Akanksha Gurram (EEE) – 3.50 LPA – QSpiders",
    "• Shynika Gaddam (IT) – 3.50 LPA – QSpiders",
    "• Nimmala Ashritha (IT) – 3.50 LPA – QSpiders",
    "• B. Benny Joseph (CSE) – 3.50 LPA – QSpiders",
    "• Charan Yadav Sripath (EEE) – 3.50 LPA – QSpiders",
    "• Vamshi (ECE) – 3.50 LPA – QSpiders",
    "• Bairaboina Bhargav (IT) – 3.50 LPA – QSpiders",
    "The Ramco Cements Limited (5.00 LPA - Mining): Gorremuchu Guruswami, Tharun Gangadari, Govindu Kranthi Kumar.",
    "TCS (3.36 LPA - CSE): G Srilekha.",
    "Sigma Advanced Systems Pvt Ltd (3.50 LPA): Nakka Vishal Goud (ECE), Mucharla Babu (ECE), Annamaina Vamshi (ECE), Akshitha Gundarapu (CSE), B. Pavan (ECE), Elitam Lokashwar (ECE).",
]),
("Industrial Visits by Department", [
    "Industrial visits are an integral part of the engineering curriculum at ESUT.",
    "Mining Engineering: Field visits to opencast and underground coal mines in the Singareni Collieries / Kothagudem coal belt, geological survey stations, and mineral processing sites.",
    "Computer Science & IT: Industrial tours to software technology parks, cloud data centers, and IT hubs.",
    "EEE & ECE: Visits to electrical substations, solar plants (Renew Power), thermal power generation stations, and electronics manufacturing facilities.",
    "Environmental Science & Geology: Field excursions to mining geological formations, forest ecology reserves, and environmental pollution testing laboratories.",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 3. HOSTELS, FACILITIES, LIBRARY & MEDICAL (OFFICIAL DATA)
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/facilities/ESUT_Facilities_Sports_Hostels.pdf",
"ESUT Campus Facilities – Hostels, Sports, Library & Medical Care", [
("Hostel Capacity & Residence Details", [
    "Total number of boys and girls residing in the university hostels: 637 students.",
    "Number of boys residing in Boys Hostel: 406 students.",
    "Boys Hostel Joint Director: Sri G. Gopi Krishna – Mobile No: 9290799451.",
    "Girls Hostel Joint Director: Smt. K. Sravanthi – Mobile No: 9393988497.",
    "Hostel Infrastructure: 01 Dining Hall, 01 TV Hall, 01 Kitchen per hostel complex.",
]),
("Hostel Facilities Provided", [
    "• Water Coolers installed across hostel floors for chilled drinking water.",
    "• Campus Dispensary providing medical attention and first-aid for students.",
    "• Reading Room stocked with Magazines, Newspapers, and Books on Personality Development.",
    "• Indoor Sports facilities: Chess, Table Tennis, and Caroms.",
    "• TV Room for recreation and student entertainment.",
]),
("Hostel Fee Structure", [
    "Caution Deposit (Refundable): Rs. 15,000.00 (paid during first-year admission).",
    "Hostel Admission Form Charges: Rs. 100.00.",
    "Maintenance & Accommodation Fee: Rs. 4,000.00 per year.",
    "Online payment is done through SBI E-Collect portal (corpID: 909751).",
]),
("Central Library Incharge & Book Statistics", [
    "• Incharge – Library: Dr. E. Hari Krishna – Email: hari_etta@kakatiya.ac.in.",
    "• Total Book Titles: 1,256 titles in Central Library.",
    "• Total Book Volumes: 22,000 volumes in Central Library.",
    "• Total International Journals: 10 international journals in Central Library.",
    "• Total National Journals: 20 national journals in Central Library.",
    "• Total Magazines: 09 magazines in Central Library.",
    "• S.C. & S.T. Students Book Bank: 4,500 dedicated books for SC/ST students in Central Library.",
]),
("Sports and Games Facilities", [
    "Indoor Sports: Well-maintained facilities for Chess, Table Tennis, and Carrom in both hostel and campus student activity centers.",
    "Outdoor Sports Ground: Large university ground available for Cricket, Football, Volleyball, and Track & Field Athletics.",
    "Annual Sports Day: Organized every academic year with inter-department and inter-branch tournaments.",
]),
("Portals & Administration Online Services", [
    "CMS (Campus Management / Examination Portal): Accessible at http://103.238.240.2/ecap/default.aspx for exam forms, results, and hall tickets.",
    "SBI E-Collect: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=909751 for tuition fees, exam fees, and hostel dues.",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 4. FACULTY DIRECTORY (OFFICIAL ROSTERS ACROSS ALL 5 DEPARTMENTS)
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/faculty/ESUT_Faculty_Directory.pdf",
"ESUT Faculty Directory – All Academic Departments", [
("Computer Science & Engineering (CSE) Faculty", [
    "• Head of Department (HoD) CSE: Dr. K. Kishore Kumar – Associate Professor & Head of the Department (HoD), Department of Computer Science & Engineering (CSE).",
    "• Dr. M. Sadanandam – Dean & Professor, Department of Computer Science & Engineering (CSE, Serves as Academic Dean of ESUT).",
    "• Dr. K. Padmaja – Assistant Professor, Department of Computer Science & Engineering (CSE, Ph.D).",
    "• Dr. T. Archana – Assistant Professor, Department of Computer Science & Engineering (CSE, Ph.D).",
    "• Smt. K. Sravanthi – Assistant Professor, Department of Computer Science & Engineering (CSE) & Joint Director, Girls Hostel (Mobile: 9393988497).",
    "• Smt. T. Lavanya – Assistant Professor (Contract), Department of Computer Science & Engineering (CSE).",
    "• Sri K. Aravind – Assistant Professor (Contract), Department of Computer Science & Engineering (CSE).",
    "CSE Faculty strength: 05 Regular Faculty (03 with Ph.D degrees, 02 Associate Professors, 03 Assistant Professors), 02 Academic Consultants, plus part-time and guest faculty.",
]),
("Information Technology (IT) Faculty Members", [
    "• Dr. T. Archana – Assistant Professor, Department of Information Technology (IT).",
    "• Smt. K. Sravanthi – Assistant Professor, Department of Information Technology (IT).",
    "• Smt. T. Lavanya – Assistant Professor (Contract), Department of Information Technology (IT).",
    "• Sri K. Aravind – Assistant Professor (Contract), Department of Information Technology (IT).",
]),
("Mining Engineering Faculty Members", [
    "• Dr. T. Jaganmohan Raju – Head of Department (HoD) & Associate Professor, Department of Mining Engineering.",
    "• Sri Ch. Ravi Kiran – Assistant Professor (Contract), Department of Mining Engineering.",
    "• Sri D. Kotaiah – Assistant Professor (Part-Time / PT), Department of Mining Engineering.",
]),
("Electrical & Electronics Engineering (EEE) Faculty Members", [
    "• Dr. T. Jaganmohan Raju – Principal, HoD & Associate Professor, Department of Electrical & Electronics Engineering (EEE).",
    "• Dr. K. Cheena – Assistant Professor, Department of Electrical & Electronics Engineering (EEE).",
    "• Dr. V. Ramu – I/c HoD & Assistant Professor, Department of EEE (Officer Incharge, Training & Placement Cell, Mobile: +91 9493005765, Email: tpoucekgm@gmail.com).",
    "• Smt. K. Sumalatha – Assistant Professor, Department of Electrical & Electronics Engineering (EEE, On Deputation to KUCE&T).",
    "• Sri K. Srinivas – Assistant Professor (Contract), Department of Electrical & Electronics Engineering (EEE).",
]),
("Electronics & Communication Engineering (ECE) Faculty Members", [
    "• Dr. B. Srikanth – Assistant Professor, Department of Electronics & Communication Engineering (ECE).",
    "• Dr. K. Punnam Chandar – Assistant Professor, Department of Electronics & Communication Engineering (ECE).",
    "• Dr. E. Hari Krishna – Assistant Professor, Department of Electronics & Communication Engineering (ECE, also Incharge – Library, Email: hari_etta@kakatiya.ac.in).",
    "• Smt. R. Anasuya – Assistant Professor (Contract), Department of Electronics & Communication Engineering (ECE).",
]),
("Key Administrative & Hostel Officers", [
    "• Principal: Dr. T. Jaganmohan Raju – Principal of ESUT.",
    "• Academic Dean: Dr. M. Sadanandam (Professor, Department of CSE).",
    "• Training & Placement Officer: Dr. V. Ramu (Mobile: +91 9493005765, Email: tpoucekgm@gmail.com).",
    "• Central Library Incharge: Dr. E. Hari Krishna (Email: hari_etta@kakatiya.ac.in).",
    "• Joint Director, Boys Hostels: Sri G. Gopi Krishna (Mobile: 9290799451).",
    "• Joint Director, Girls Hostels: Smt. K. Sravanthi (Mobile: 9393988497).",
    "• Registrar Office: Phone: +91 8500378530 / +91 8500378531, Email: registrardrmsesut@gmail.com.",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 5. SYLLABUS & CURRICULUM – CSE, ECE, EEE & FIRST YEAR
# ═══════════════════════════════════════════════════════════════════

# A. First Year (Common to All Branches) & Academic Regulations
make_pdf("data/syllabus/ESUT_First_Year_and_Regulations.pdf",
"ESUT B.Tech First Year Scheme & Academic Regulations", [
("B.Tech First Year (Common to All Branches) – 12 Subjects", [
    "First year is an annual scheme of 144 days of instruction comprising 12 courses (7 Theory + 1 Drawing + 4 Laboratories) totaling 1450 marks:",
    "1. HS 101 Communicative English (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "2. HS 102 Mathematics - I (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "3. HS 103 Applied Physics (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "4. HS 104 Engg. Chemistry (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "5. CE 105 Engg. Mechanics (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "6. CS 106 Programming Concepts & Information Technology (Theory: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "7. CE 107 Environmental Studies (Theory: 50 Univ Exam, 50 Internal/Field, Total: 100)",
    "8. ME 108 Engineering Graphics (Drawing: 100 Univ Exam, 50 Sessionals, Total: 150)",
    "9. ME 109 Workshop Practice-I (Practical: 50 Univ Exam, 25 Sessionals, Total: 75)",
    "10. HS 110 Applied Physics Laboratory (Practical: 50 Univ Exam, 25 Sessionals, Total: 75)",
    "11. HS 111 Engg. Chemistry Laboratory (Practical: 50 Univ Exam, 25 Sessionals, Total: 75)",
    "12. CS 112 Computer Programming Laboratory (Practical: 50 Univ Exam, 25 Sessionals, Total: 75)",
    "Total Marks in First Year: 1450 marks.",
]),
("Academic Regulations & Passing Rules", [
    "Minimum Attendance: Candidate must put in a minimum attendance of 60 percent in each course of instruction. Shortage below 60% cannot be condoned on any ground whatsoever. Students with less than 60% are detained.",
    "Minimum Pass Marks: A candidate is deemed to have passed a course if securing at least 35% in the University Examination and 35% in sessionals and University examination combined.",
    "Conditions for Promotion to 3rd Year (Semester 5): Candidate should not have more than four (4) backlog courses of 1st year.",
    "Conditions for Promotion to 4th Year (Semester 7): Candidate should not have more than four (4) backlog courses of 1st year and 2nd year taken together.",
    "Environmental Studies: Marks not counted for backlog limit, but passing is mandatory for degree award.",
    "Award of Division: 50% of 1st and 2nd year aggregate + 100% of 3rd and 4th year aggregate.",
    "Classification: 70% or more with single attempt: First Class with Distinction; 60% or more: First Class; 40% to 59%: Second Class. Maximum allowable period to complete B.Tech: 8 consecutive academic years.",
]),
])

# B. CSE Curriculum (Semesters 3 to 8)
make_pdf("data/syllabus/ESUT_CSE_Curriculum.pdf",
"ESUT Computer Science & Engineering (CSE) Curriculum – Semesters 3 to 8", [
("CSE II Year I Semester (Semester 3) – 8 Subjects Total", [
    "In CSE Semester 3 (II Year I Semester), there are 8 subjects in total (5 Theory + 3 Labs, Total 975 Marks):",
    "1. MH211 Mathematics-II (Theory, 100 Ext + 50 Int = 150 Marks)",
    "2. MH212 Discrete Mathematics (Theory, 100 Ext + 50 Int = 150 Marks)",
    "3. EE213 Basic Electrical Engineering (Theory, 100 Ext + 50 Int = 150 Marks)",
    "4. CS214 Object Oriented Programming Concepts (Theory, 100 Ext + 50 Int = 150 Marks)",
    "5. CS216 Data Processing (Theory, 100 Ext + 50 Int = 150 Marks)",
    "6. CS217 Object Oriented Programming Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "7. CS218 Data Processing Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "8. EE215 Basic Electrical Engineering Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
]),
("CSE II Year II Semester (Semester 4) – 8 Subjects Total", [
    "In CSE Semester 4 (II Year II Semester), there are 8 subjects in total (5 Theory + 3 Labs, Total 975 Marks):",
    "1. MH221 Mathematics-III (Theory, 100 Ext + 50 Int = 150 Marks)",
    "2. EI226 Basic Electronics (Theory, 100 Ext + 50 Int = 150 Marks)",
    "3. CS223 Data Structures (Theory, 100 Ext + 50 Int = 150 Marks)",
    "4. CS224 Computer Architecture and Organization (Theory, 100 Ext + 50 Int = 150 Marks)",
    "5. CS225 Principles of Programming Languages (Theory, 100 Ext + 50 Int = 150 Marks)",
    "6. CS229 Data Structures Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "7. CS228 System Software Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "8. EI227 Basic Electronics Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
]),
("CSE III Year I Semester (Semester 5) – 8 Subjects Total", [
    "In CSE Semester 5 (III Year I Semester), there are 8 subjects in total (5 Theory + 3 Labs, Total 975 Marks):",
    "1. OE311 Open Elective (Operations Research / MIS / Entrepreneurship Development / FOREX and Foreign Trade) (Theory, 150 Marks)",
    "2. CS310 Theory of Computation (Theory, 100 Ext + 50 Int = 150 Marks)",
    "3. CS316 Database System Design (Theory, 100 Ext + 50 Int = 150 Marks)",
    "4. CS314 Operating Systems (Theory, 100 Ext + 50 Int = 150 Marks)",
    "5. EC318 Digital Electronics (Theory, 100 Ext + 50 Int = 150 Marks)",
    "6. CS313 Database System Design Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "7. CS315 Java Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
    "8. EC319 Digital Electronics Laboratory (Lab, 50 Ext + 25 Int = 75 Marks)",
]),
("CSE III Year II Semester (Semester 6) – 8 Subjects Total", [
    "In CSE Semester 6 (III Year II Semester), there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. MH321 Management, Economics and Accountancy (Theory, 150 Marks)",
    "2. CS320 Algorithm Analysis and Design (Theory, 150 Marks)",
    "3. CS323 Software Engineering (Theory, 150 Marks)",
    "4. CS322 Language Processors / Compiler Design (Theory, 150 Marks)",
    "5. EC3211 Communication Systems (Theory, 150 Marks)",
    "6. EI327 Microprocessors and Interfacing (Theory, 150 Marks)",
    "7. CS3212 Language Processors Laboratory (Lab, 75 Marks)",
    "8. EI329 Microprocessors and Interfacing Laboratory (Lab, 75 Marks)",
]),
("CSE IV Year I Semester (Semester 7) – 8 Subjects Total", [
    "In CSE Semester 7 (IV Year I Semester), there are 8 subjects in total (5 Theory + 2 Labs + 1 Project, Total 950 Marks):",
    "1. CS410 Computer Networks (Theory, 150 Marks)",
    "2. CS411 Artificial Intelligence (Theory, 150 Marks)",
    "3. CS412 Computer Graphics and Multimedia (Theory, 150 Marks)",
    "4. CS413 VLSI System Design (Theory, 150 Marks)",
    "5. CS414 Professional Elective-I (Neural Networks / Advanced DBMS / Embedded Systems) (Theory, 150 Marks)",
    "6. CS415 Computer Graphics and Multimedia Laboratory (Lab, 75 Marks)",
    "7. CS416 GUI Laboratory (Lab, 75 Marks)",
    "8. CS417 Project Work Phase-I (50 Marks)",
]),
("CSE IV Year II Semester (Semester 8) – 6 Subjects Total", [
    "In CSE Semester 8 (IV Year II Semester), there are 6 subjects in total (3 Theory + 2 Labs + 1 Project, Total 850 Marks):",
    "1. CS420 Network Programming (Theory, 150 Marks)",
    "2. CS421 Professional Elective-II (Cryptography and Network Security / Simulation and Modeling / Real Time Systems) (Theory, 150 Marks)",
    "3. CS422 Professional Elective-III (Data Mining and Data Warehousing / Digital Image Processing / Wireless Communications) (Theory, 150 Marks)",
    "4. CS423 Network Programming Laboratory (Lab, 75 Marks)",
    "5. CS424 Object Oriented Analysis and Design Laboratory (Lab, 75 Marks)",
    "6. CS417 Project Work Final Phase & Viva (250 Marks)",
]),
])

# C. ECE Curriculum (Semesters 3 to 8)
make_pdf("data/syllabus/ESUT_ECE_Curriculum.pdf",
"ESUT Electronics & Communication Engineering (ECE) Curriculum", [
("ECE II Year I Semester (Semester 3) – 8 Subjects Total", [
    "In ECE Semester 3, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. MH 211 Mathematics – II (150 Marks)",
    "2. EI 213 Electronic Measurements & Instrumentation (150 Marks)",
    "3. EC 214 Switching Theory & Logic Design (150 Marks)",
    "4. EI 215 Electronic Devices & Circuits – I (150 Marks)",
    "5. EE 216 Electrical Technology (150 Marks)",
    "6. EE 218 Network Analysis and Synthesis (150 Marks)",
    "7. EE 219 Electrical Technology & Networks Lab (75 Marks)",
    "8. EI 2110 Electronic Devices & Circuits – I Lab (75 Marks)",
]),
("ECE II Year II Semester (Semester 4) – 8 Subjects Total", [
    "In ECE Semester 4, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. MH 221 Mathematics-III (150 Marks)",
    "2. EC 222 Electro Magnetic Waves & Transmission lines (150 Marks)",
    "3. EC 223 Digital Integrated Circuits (150 Marks)",
    "4. EI 224 Electronic Devices & Circuits – II (150 Marks)",
    "5. EC 225 Signals & Systems (150 Marks)",
    "6. CS 2210 Programming and Data Structures (150 Marks)",
    "7. EI 228 Electronic Devices & Circuits-II Lab (75 Marks)",
    "8. EC 227 Digital Electronics Lab (75 Marks)",
]),
("ECE III Year I Semester (Semester 5) – 8 Subjects Total", [
    "In ECE Semester 5, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. HS 311 Economics, Management & Accountancy (150 Marks)",
    "2. EC 311 Computer Architecture (150 Marks)",
    "3. EC 312 Analog Communication Systems (150 Marks)",
    "4. EE 319 Control System Engineering (150 Marks)",
    "5. EC 313 Pulse and Digital Circuits (150 Marks)",
    "6. EC 314 Linear Integrated Circuits (150 Marks)",
    "7. EC 315 Pulse and Digital Circuits Lab (75 Marks)",
    "8. EC 316 Linear Integrated Circuits Lab (75 Marks)",
]),
("ECE III Year II Semester (Semester 6) – 8 Subjects Total", [
    "In ECE Semester 6, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. OE 321 Open Elective (Operations Research / MIS / Entrepreneurship / Forex) (150 Marks)",
    "2. EC 322 Antennas & Wave Propagation (150 Marks)",
    "3. EI 323 Micro Processors & Micro Controllers (150 Marks)",
    "4. EC 324 Digital Communication Systems (150 Marks)",
    "5. EC 325 TV and Radar Engineering (150 Marks)",
    "6. EC 326 Digital Signal Processing (150 Marks)",
    "7. EC 327 Analog & Digital Communication Systems Lab (75 Marks)",
    "8. EI 328 Micro Processors & Micro Controllers Lab (75 Marks)",
]),
("ECE IV Year I Semester (Semester 7) – 7 Subjects Total", [
    "In ECE Semester 7, there are 7 subjects in total (4 Theory + 2 Labs + 1 Project, Total 800 Marks):",
    "1. EC 411 Microwave Engineering (150 Marks)",
    "2. EC 412 Optical & Satellite Communication Systems (150 Marks)",
    "3. EC 413 VLSI Design (150 Marks)",
    "4. EC 414 Professional Elective-I (Digital Image Processing / Neural Networks & Fuzzy Logic / Industrial Electronics / Adaptive Signal Processing) (150 Marks)",
    "5. EC 415 ECAD Lab (75 Marks)",
    "6. EC 416 Microwave Engineering Lab (75 Marks)",
    "7. EC 417 Project (50 Marks)",
]),
("ECE IV Year II Semester (Semester 8) – 5 Subjects Total", [
    "In ECE Semester 8, there are 5 subjects in total (3 Theory + 1 Lab + 1 Project, Total 775 Marks):",
    "1. EC 421 Cellular and Mobile Communication (150 Marks)",
    "2. EC 422 Data Communication Networks (150 Marks)",
    "3. EC 423 Professional Elective-II (Embedded System Design / Digital System Design / Mixed Signal Processing / Radar Signal Processing) (150 Marks)",
    "4. EC 424 DSP Lab (75 Marks)",
    "5. EC 425 Project Work & Seminar (250 Marks)",
]),
])

# D. EEE Curriculum (Semesters 3 to 8)
make_pdf("data/syllabus/ESUT_EEE_Curriculum.pdf",
"ESUT Electrical & Electronics Engineering (EEE) Curriculum", [
("EEE II Year I Semester (Semester 3) – 8 Subjects Total", [
    "In EEE Semester 3, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. MH 211 Mathematics-II (150 Marks)",
    "2. EE 212 Network Theory (150 Marks)",
    "3. EE 213 Basic Electrical Engineering (150 Marks)",
    "4. EE 214 Electrical Engineering Materials (150 Marks)",
    "5. EI 215 Electronic Devices and circuits-I (150 Marks)",
    "6. CE 218 Fluid Mechanics & Hydraulic Machines (150 Marks)",
    "7. EE 215 Basic Electrical Engineering Lab (75 Marks)",
    "8. EE 217 Networks Laboratory (75 Marks)",
]),
("EEE II Year II Semester (Semester 4) – 8 Subjects Total", [
    "In EEE Semester 4, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. MH 221 Mathematics –III (150 Marks)",
    "2. EE 222 Electrical Machines-I (150 Marks)",
    "3. EE 223 Electrical Measurements (150 Marks)",
    "4. EE 224 Electromagnetic fields (150 Marks)",
    "5. EI 224 Electronic devices and circuits –II (150 Marks)",
    "6. EC 225 Signals & Systems (150 Marks)",
    "7. EE 225 Electrical Measurements Lab (75 Marks)",
    "8. EI 2210 Electronic circuits Laboratory (75 Marks)",
]),
("EEE III Year I Semester (Semester 5) – 8 Subjects Total", [
    "In EEE Semester 5, there are 8 subjects in total (6 Theory + 2 Labs, Total 1050 Marks):",
    "1. HS 311 Management Economics and Accountancy (150 Marks)",
    "2. EE 313 Electrical Machines -II (150 Marks)",
    "3. EE 314 Power systems-I (150 Marks)",
    "4. EE 319 Control systems Engg (150 Marks)",
    "5. EC 314 Linear Integrated Circuits (150 Marks)",
    "6. EC 318 Digital Electronics (150 Marks)",
    "7. EE 316 Electrical Machines Lab-I (75 Marks)",
    "8. EC 317 Integrated Circuits Lab (75 Marks)",
]),
("EEE III Year II Semester (Semester 6) – 8 Subjects Total", [
    "In EEE Semester 6, there are 8 subjects in total (5 Theory + 3 Labs, Total 1125 Marks):",
    "1. OE 321 Open Elective (Operations Research / MIS / Entrepreneurship Development / Forex & Foreign Trade) (150 Marks)",
    "2. EI 322 Power Electronics (150 Marks)",
    "3. EE 324 Power Systems-II (150 Marks)",
    "4. EC 326 Digital Signal Processing (150 Marks)",
    "5. EI 323 Micro Processor and Micro Controllers (150 Marks)",
    "6. EE 327 Electrical Machines Lab-II (75 Marks)",
    "7. EI 328 Micro Processor and Micro Controllers Lab (75 Marks)",
    "8. EE 329 Control Systems Lab (75 Marks)",
]),
("EEE IV Year I Semester (Semester 7) – 8 Subjects Total", [
    "In EEE Semester 7, there are 8 subjects in total (5 Theory + 2 Labs + 1 Project, Total 950 Marks):",
    "1. EE 411 Power System Operation and Control (150 Marks)",
    "2. EE 412 Utilization of Electrical Energy (150 Marks)",
    "3. EE 413 Power Semi Conductor Drives (150 Marks)",
    "4. EE 414 Professional Elective-I (Neural Networks & Fuzzy Logic / High Voltage Engineering / Unified Theory of Electrical Machines / FACTS / Advanced Control Systems) (150 Marks)",
    "5. EE 415 Switch Gear & Protection (150 Marks)",
    "6. EE 416 Power Electronics & Drives Lab (75 Marks)",
    "7. EE 417 Digital Simulation Lab (75 Marks)",
    "8. EE 418 Project Work (50 Marks)",
]),
("EEE IV Year II Semester (Semester 8) – 5 Subjects Total", [
    "In EEE Semester 8, there are 5 subjects in total (3 Theory + 1 Lab + 1 Project, Total 775 Marks):",
    "1. EE 421 Computer Methods in Power System (150 Marks)",
    "2. EE 422 Professional Elective-II (Data Structures / Computer Organization / VLSI Design / Advanced DSP / Digital Control Systems) (150 Marks)",
    "3. EE 423 Professional Elective-III (Reliability Engineering / HVDC Transmission / Non-Conventional Energy Sources / Design of Electrical Machines / EHV AC Transmission) (150 Marks)",
    "4. EE 424 Power Systems Laboratory (75 Marks)",
    "5. EE 426 Project Work Final Phase & Viva (250 Marks)",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 6. ACADEMIC CALENDAR, ALMANAC & GENERAL HOLIDAYS 2026
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/calendar/ESUT_Academic_Calendar_Detailed.pdf",
"ESUT Academic Calendar, 2026-2027 Almanac & 2026 Holidays Circular", [
("B.Tech Almanac 2026-2027 (Circular No. 88/Acad. Audit/KU/2026)", [
    "Official Academic Almanac for B.Tech III, V, and VII Semesters for Academic Year 2026-2027:",
    "B.Tech III Semester (2026-2027):",
    "• Commencement of Classes: 17-08-2026",
    "• Class Work Phase 1: 17-08-2026 to 06-10-2026",
    "• I-Session / Mid-I Examinations: 07-10-2026 to 14-10-2026",
    "• Class Work Phase 2: 15-10-2026 to 08-12-2026",
    "• Short Term Vacation (Dussehra): 19-10-2026 to 24-10-2026",
    "• II-Session / Mid-II Examinations: 09-12-2026 to 16-12-2026",
    "• Last day of Instruction: 16-12-2026",
    "• Commencement of Annual Theory Examinations: 17-12-2026",
    "B.Tech V Semester (2026-2027):",
    "• Commencement of Classes: 23-07-2026",
    "• Class Work Phase 1: 23-07-2026 to 11-09-2026",
    "• I-Session / Mid-I Examinations: 15-09-2026 to 21-09-2026",
    "• Class Work Phase 2: 22-09-2026 to 16-11-2026",
    "• Short Term Vacation (Dussehra): 19-10-2026 to 24-10-2026",
    "• II-Session / Mid-II Examinations: 17-11-2026 to 23-11-2026",
    "• Last day of Instruction: 23-11-2026",
    "• Commencement of Annual Theory Examinations: 24-11-2026",
    "B.Tech VII Semester (2026-2027):",
    "• Commencement of Classes: 30-07-2026",
    "• Class Work Phase 1: 30-07-2026 to 21-09-2026",
    "• I-Session / Mid-I Examinations: 22-09-2026 to 28-09-2026",
    "• Class Work Phase 2: 29-09-2026 to 23-11-2026",
    "• Short Term Vacation (Dussehra): 19-10-2026 to 24-10-2026",
    "• II-Session / Mid-II Examinations: 25-11-2026 to 01-12-2026",
    "• Last day of Instruction: 01-12-2026",
    "• Commencement of Annual Theory Examinations: 02-12-2026",
]),
("Official 2026 General Holidays List (Circular No. 377/A5/KU/2025)", [
    "Complete list of 27 General Holidays for the year 2026:",
    "• Bhoghi: 14-01-2026 (Wednesday)",
    "• Sankranti / Pongal: 15-01-2026 (Thursday)",
    "• Republic Day: 26-01-2026 (Monday)",
    "• Maha Shivaratri: 15-02-2026 (Sunday)",
    "• Holi: 03-03-2026 (Tuesday)",
    "• Ugadi: 19-03-2026 (Thursday)",
    "• Ramzan (Eid-ul-Fitr): 21-03-2026 (Saturday)",
    "• Following day of Ramzan: 22-03-2026 (Sunday)",
    "• Sri Rama Navami: 27-03-2026 (Friday)",
    "• Babu Jagjivan Ram Birthday: 05-04-2026 (Sunday)",
    "• Good Friday: 03-04-2026 (Friday)",
    "• Dr. B.R. Ambedkar Birthday: 14-04-2026 (Tuesday)",
    "• Bakrid (Eid-ul-Adha): 27-05-2026 (Wednesday)",
    "• Moharam: 26-06-2026 (Friday)",
    "• Bonalu: 10-08-2026 (Monday)",
    "• Independence Day: 15-08-2026 (Saturday)",
    "• Sri Krishna Astami: 04-09-2026 (Friday)",
    "• Vinayaka Chavithi: 14-09-2026 (Monday)",
    "• Eid Miladun Nabi: 26-08-2026 (Wednesday)",
    "• Mahatma Gandhi Jayanthi: 02-10-2026 (Friday)",
    "• Bathukamma Starting Day: 10-10-2026 (Saturday)",
    "• Durgastami: 18-10-2026 (Sunday)",
    "• Vijaya Dasami / Dussehra: 20-10-2026 (Tuesday)",
    "• Following day of Dussehra: 21-10-2026 (Wednesday)",
    "• Deepavali: 08-11-2026 (Sunday)",
    "• Kartika Purnima / Guru Nanak Jayanti: 24-11-2026 (Tuesday)",
    "• Christmas: 25-12-2026 (Friday)",
    "• Boxing Day: 26-12-2026 (Saturday)",
]),
("Staff Leave Regulations (Circular No. 377/A5/KU/2025)", [
    "• Teaching Staff: 20 days casual leave (including 10 days special casual leave per calendar year).",
    "• Non-Teaching Staff: 20 days casual leave per calendar year.",
    "• Contract Employees: 12 days casual leave per calendar year.",
    "• Outsourcing Employees: 12 days casual leave per calendar year.",
    "• Women Employees: 5 days additional casual leave per calendar year.",
]),
("Examination Fee Schedule", [
    "B.Tech (CBCS) III, V & VII Semester Exam Notification Date: 20-11-2025.",
    "Commencement of III & V Semester Examinations: 03-12-2025.",
    "Commencement of VII Semester Examinations: 06-12-2025.",
    "Regular Examination Fee: Rs. 1,200 per candidate.",
    "Backlog / Ex-Students Fee: Rs. 1,100 (up to 3 subjects), Rs. 600 (up to 6 subjects), Rs. 300 (more than 6 subjects).",
    "Late Submission Fee: Rs. 250 / Rs. 300 (initial late window), Rs. 500+ for subsequent delay.",
]),
])

# ═══════════════════════════════════════════════════════════════════
# 7. ACADEMIC REGULATIONS (CBCS)
# ═══════════════════════════════════════════════════════════════════
make_pdf("data/regulations/ESUT_Academic_Regulations_Complete.pdf",
"ESUT B.Tech Academic Regulations – Attendance, Evaluation & Grading", [
("Attendance Regulations", [
    "Minimum Attendance: 75% of classes held in each subject is strictly mandatory.",
    "Condonation: Shortage between 65% and 74% may be condoned on valid medical grounds upon payment of a condonation fee of Rs. 1,000 per semester.",
    "Detention: Attendance below 65% aggregate will NOT be condoned under any circumstances; the student is detained and must repeat the semester.",
]),
("Evaluation Scheme (CIE + SEE)", [
    "Continuous Internal Evaluation (CIE): 30 marks per subject (2 Mid-term examinations: MID-I and MID-II).",
    "Semester End Examinations (SEE): 70 marks per subject (3-hour external examination).",
    "Passing Criteria: Minimum 35% in SEE (25 out of 70 marks) and minimum 40% aggregate (40 out of 100 marks total in CIE + SEE).",
    "Grading Scale: O (90-100%, 10 pts), A+ (80-89%, 9 pts), A (70-79%, 8 pts), B+ (60-69%, 7 pts), B (55-59%, 6 pts), C (50-54%, 5 pts), P (45-49%, 4 pts), F (Below 45%, 0 pts / Fail).",
]),
])

print("\nAll updated knowledge documents generated successfully!")
