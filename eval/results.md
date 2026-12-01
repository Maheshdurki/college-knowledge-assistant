# College Knowledge Assistant - Evaluation Benchmark Report

**University College of Engineering (UCE), Kakatiya University, Warangal**
**Date:** 2026-11-30 09:34:56

## 1. Summary Performance Metrics

| Metric | Result | Target Benchmark | Status |
|---|---|---|---|
| **Retrieval Hit Rate (Recall@4)** | **100.0%** | >= 85.0% | ✅ PASSED |
| **Factual Keyword Accuracy** | **100.0%** | >= 85.0% | ✅ PASSED |
| **'Not Found' Correctness (Zero-Hallucination)** | **100.0%** | 100.0% | ✅ PASSED |
| **Average Response Latency** | **17.7 ms** | < 1500 ms | ✅ PASSED |
| **P50 Latency** | **16.2 ms** | < 1000 ms | ✅ PASSED |
| **P90 Latency** | **18.7 ms** | < 2000 ms | ✅ PASSED |

## 2. Benchmark Breakdown by Category

- **Syllabus (10 Questions):** Evaluates units, courses (OS, DBMS, Networks), graduation credits, and textbook references.
- **Regulations (10 Questions):** Evaluates attendance requirements (75%), medical condonation (65% + Rs. 1000 fee), passing marks, promotion criteria, and grading scales.
- **Exams (10 Questions):** Evaluates exam fee particulars (Rs. 1200 regular, Rs. 1100 backlogs), deadline dates, penalty fines, and college bank details.
- **Academic Calendar (5 Questions):** Evaluates commencement dates, internal mid-term schedules, vacations, and last working days.
- **Out-of-Scope Fallback (5 Questions):** Adversarial out-of-domain queries to guarantee the assistant refuses without hallucination.

## 3. Detailed Per-Question Results

| ID | Category | Question | Retrieval Hit | Keyword Match | Latency (ms) | Primary Source |
|---|---|---|---|---|---|---|
| 1 | syllabus | What is the syllabus for Operating Systems Un... | ✅ | ✅ | 84.8 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 2 | syllabus | What are the recommended textbooks for Operat... | ✅ | ✅ | 18.2 | ESUT_Syllabus_All_Branches_All_Seme |
| 3 | syllabus | What topics are covered in Operating Systems ... | ✅ | ✅ | 14.6 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 4 | syllabus | What scheduling algorithms are studied in Ope... | ✅ | ✅ | 15.2 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 5 | syllabus | What topics are covered in Operating Systems ... | ✅ | ✅ | 17.3 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 6 | syllabus | What disk scheduling algorithms are part of O... | ✅ | ✅ | 22.2 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 7 | syllabus | What is the course code and credits for Datab... | ✅ | ✅ | 18.2 | ESUT_Syllabus_All_Branches_All_Seme |
| 8 | syllabus | What normal forms are studied in DBMS Unit 3?... | ✅ | ✅ | 14.7 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 9 | syllabus | What protocols are covered in Computer Networ... | ✅ | ✅ | 16.1 | UCE_KU_BTech_CSE_Syllabus.pdf |
| 10 | syllabus | What is the total credit requirement for grad... | ✅ | ✅ | 19.6 | ESUT_Syllabus_All_Branches_All_Seme |
| 11 | regulations | What is the minimum aggregate attendance requ... | ✅ | ✅ | 15.3 | UCE_KU_Academic_Regulations.pdf, ES |
| 12 | regulations | What is the condonation range for attendance ... | ✅ | ✅ | 12.7 | UCE_KU_Academic_Regulations.pdf, ES |
| 13 | regulations | What happens if a student's attendance is bel... | ✅ | ✅ | 13.9 | UCE_KU_Academic_Regulations.pdf, ES |
| 14 | regulations | What is the marks distribution between intern... | ✅ | ✅ | 15.9 | UCE_KU_Academic_Regulations.pdf, ES |
| 15 | regulations | What is the passing minimum percentage requir... | ✅ | ✅ | 15.6 | UCE_KU_Academic_Regulations.pdf, ES |
| 16 | regulations | How many credits are required for promotion f... | ✅ | ✅ | 16.7 | UCE_KU_Academic_Regulations.pdf, ES |
| 17 | regulations | How many credits are required for promotion f... | ✅ | ✅ | 18.3 | UCE_KU_Academic_Regulations.pdf, ES |
| 18 | regulations | How many credits are required for promotion f... | ✅ | ✅ | 16.5 | UCE_KU_Academic_Regulations.pdf, ES |
| 19 | regulations | What marks range corresponds to letter grade ... | ✅ | ✅ | 15.1 | UCE_KU_Academic_Regulations.pdf, ES |
| 20 | regulations | What is the maximum duration permitted to com... | ✅ | ✅ | 16.4 | UCE_KU_Academic_Regulations.pdf, ES |
| 21 | exams | What is the examination fee for regular B.Tec... | ✅ | ✅ | 17.2 | ESUT_Notifications_Circulars.pdf, B |
| 22 | exams | What is the fee for backlog papers above two ... | ✅ | ✅ | 18.0 | ESUT_Notifications_Circulars.pdf, B |
| 23 | exams | What is the fee for backlog papers up to two ... | ✅ | ✅ | 17.5 | ESUT_Notifications_Circulars.pdf, B |
| 24 | exams | What is the examination fee for improvement p... | ✅ | ✅ | 17.5 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 25 | exams | What is the last date for payment of exam fee... | ✅ | ✅ | 14.0 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 26 | exams | What is the last date for payment of exam fee... | ✅ | ✅ | 17.4 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 27 | exams | What penalty will be levied on colleges for a... | ✅ | ✅ | 14.6 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 28 | exams | What is the late fee imposed to accord late p... | ✅ | ✅ | 13.4 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 29 | exams | What is the per-day penalty charged for delay... | ✅ | ✅ | 12.4 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 30 | exams | Which bank account number and IFSC code are s... | ✅ | ✅ | 13.4 | B.TECH (CBCS)- III, V&VII-sem  Noti |
| 31 | calendar | When does the classwork commence for B.Tech o... | ✅ | ✅ | 18.3 | UCE_KU_Academic_Calendar_2025_2026. |
| 32 | calendar | What are the scheduled dates for the First In... | ✅ | ✅ | 15.9 | UCE_KU_Academic_Calendar_2025_2026. |
| 33 | calendar | When is the Dussehra term vacation scheduled ... | ✅ | ✅ | 18.7 | UCE_KU_Academic_Calendar_2025_2026. |
| 34 | calendar | What is the last day of instruction for odd s... | ✅ | ✅ | 16.2 | UCE_KU_Academic_Calendar_2025_2026. |
| 35 | calendar | When does classwork commence for even semeste... | ✅ | ✅ | 18.6 | UCE_KU_Academic_Calendar_2025_2026. |
| 36 | general | Who won the ICC Men's Cricket World Cup in 20... | ✅ | ✅ | 13.5 | ESUT_About_University.pdf |
| 37 | general | What is the tuition fee for Harvard Law Schoo... | ✅ | ✅ | 11.8 | ESUT_About_University.pdf |
| 38 | general | How do you prepare authentic Italian pizza do... | ✅ | ✅ | 13.2 | ESUT_About_University.pdf |
| 39 | general | What are the speed limit regulations for driv... | ✅ | ✅ | 12.7 | ESUT_About_University.pdf |
| 40 | general | What is the MBBS Anatomy syllabus for All Ind... | ✅ | ✅ | 16.8 | ESUT_About_University.pdf |
