"""
Builds a deterministic, realistic 520-entry University FAQ corpus and a 240-query
stratified evaluation benchmark (30% dev = 72, 70% held-out test = 168) across:
  1. Entity-specific queries (course codes, form numbers, building/room codes)
  2. Short-fragment queries (1-3 words)
  3. Natural-language paraphrased questions (low lexical overlap with titles)
"""

import json
import os
import random

SEED = 42
random.seed(SEED)


def generate_dataset():
    faqs = []
    queries = []

    # -------------------------------------------------------------------------
    # 1. Core Curated High-Signal University FAQs + Stratified Queries
    #    Each entry: (category, title, answer, [(stratum, query_text), ...])
    # -------------------------------------------------------------------------
    curated_entries = [
        # --- COURSE PREREQUISITES & REGISTRATION (Entity-heavy + NL + Short) ---
        ("Academic Regulations", "Prerequisites for CS101: Introduction to Programming",
         "Students enrolling in CS101 must have completed MATH100 or placed into College Algebra via the departmental placement exam. No prior coding experience is required for CS101.",
         [("entity", "CS101 prerequisite"), ("entity", "what do I need before CS101"), ("short", "CS101"), ("natural", "do I need coding background for the intro programming class")]),

        ("Academic Regulations", "Prerequisites for CS201: Data Structures and Algorithms",
         "Enrollment in CS201 requires a minimum grade of C in CS101 and concurrent or prior completion of MATH141 (Discrete Mathematics). Override requests require instructor approval.",
         [("entity", "CS201 prerequisite"), ("entity", "can I take CS201 without MATH141"), ("natural", "minimum grade needed to advance to data structures")]),

        ("Academic Regulations", "Prerequisites for CS305: Operating Systems",
         "CS305 requires passing CS201 and CS220 (Computer Architecture) with a grade of C or better. Lab sections meet in Engineering Block Room EB-204.",
         [("entity", "CS305 prerequisite"), ("entity", "EB-204 operating systems lab"), ("natural", "which architecture class is required before taking OS")]),

        ("Academic Regulations", "Prerequisites for MATH201: Multivariable Calculus",
         "Students must earn at least a C- in MATH102 (Calculus II) or hold an AP Calculus BC score of 4 or higher before registering for MATH201.",
         [("entity", "MATH201 prerequisite"), ("entity", "AP score for MATH201"), ("natural", "what calculus grade lets me enter multivariable")]),

        ("Academic Regulations", "Prerequisites for PHYS150: Mechanics and Thermodynamics",
         "PHYS150 requires prior completion of MATH101 (Calculus I) with a C or higher. Laboratory sessions are conducted in Science Hall SH-112.",
         [("entity", "PHYS150 prerequisite"), ("entity", "SH-112 physics lab"), ("natural", "is calculus one required for introductory mechanics")]),

        ("Academic Regulations", "Prerequisites for BIO105: Cellular Biology",
         "BIO105 requires high school chemistry or CHEM100. Students majoring in biomedical sciences must also register for the companion lab BIO105L.",
         [("entity", "BIO105 prerequisite"), ("entity", "BIO105L companion lab"), ("natural", "do biology majors have to take a separate lab with cellular bio")]),

        ("Academic Regulations", "Prerequisites for ECON210: Intermediate Macroeconomics",
         "ECON210 requires completion of ECON101 (Microeconomics) and ECON102 (Macroeconomics) along with MATH101 or STAT110.",
         [("entity", "ECON210 prerequisite"), ("entity", "STAT110 for ECON210"), ("natural", "introductory economics classes needed before intermediate macro")]),

        ("Academic Regulations", "Course Add/Drop Period and Withdrawal Deadlines",
         "Students may add or drop courses without transcript notation during the first 10 instructional days of the semester. Withdrawals after Day 10 and before Week 9 receive a W grade on the academic transcript.",
         [("short", "drop deadline"), ("short", "withdrawal"), ("natural", "when is the last day to leave a class without a W on my record"), ("natural", "how late can I switch my registered subjects")]),

        ("Academic Regulations", "Academic Probation and Minimum GPA Standing",
         "Undergraduate students whose cumulative GPA falls below 2.00 at the end of any regular term are placed on academic probation. Two consecutive terms below 2.00 may result in academic suspension.",
         [("short", "probation"), ("short", "academic standing"), ("natural", "what grade point average triggers academic warning or suspension"), ("natural", "consequences of falling under a 2.0 average")]),

        ("Academic Regulations", "Official Academic Transcript Request Procedure",
         "Official electronic and sealed paper transcripts can be ordered through the Registrar Portal. Electronic transcripts are delivered within 24 hours for a $10 processing fee.",
         [("short", "transcript"), ("short", "official transcript"), ("natural", "how do I order a certified copy of my grades"), ("natural", "cost and delivery time for electronic grade records")]),

        ("Academic Regulations", "Grade Appeal and Re-evaluation Policy",
         "Students who believe a final course grade was assigned in error must first consult the instructor within 10 business days of grade posting, and may subsequently submit Form AA-12 to the Department Chair.",
         [("entity", "Form AA-12"), ("short", "grade appeal"), ("natural", "how can I contest an unfair final mark in a course"), ("natural", "steps to request a recheck of my semester grade")]),

        ("Academic Regulations", "Course Overload Permission Above 18 Credits",
         "Full-time undergraduates wishing to enroll in more than 18 credit hours per semester must hold a cumulative GPA of 3.25 or higher and submit Form REG-08 to the Dean's Office.",
         [("entity", "Form REG-08"), ("short", "credit overload"), ("natural", "how do I get permission to take extra credits beyond 18"), ("natural", "GPA needed for taking more than maximum credits")]),

        ("Academic Regulations", "Final Exam Conflict and Rescheduling Rules",
         "Students scheduled for three or more final examinations within a 24-hour window may request an alternate exam time using Form EX-04 at least two weeks before finals begin.",
         [("entity", "Form EX-04"), ("short", "exam conflict"), ("natural", "what if I have three finals on the exact same day"), ("natural", "can I move an overlapping final test")]),

        # --- TUITION, FEES, REFUNDS & TAX FORMS ---
        ("Financial Aid", "Installment Payment Plans for Semester Fees",
         "Eligible students may defer up to 75% of semester tuition into four monthly installments through the Bursar Portal. A one-time $35 enrollment fee applies, and the first 25% down payment is due before classes start.",
         [("short", "tuition plan"), ("short", "installments"), ("natural", "how do I defer tuition"), ("natural", "can I split my semester fee into monthly payments")]),

        ("Financial Aid", "Tuition Refund Schedule After Course Withdrawal",
         "Students dropping courses receive a 100% tuition refund during Week 1, 75% during Week 2, 50% during Week 3, and 0% refund from Week 4 onward. Refunds are credited to the original payment method within 14 business days.",
         [("short", "refund"), ("short", "tuition refund"), ("natural", "how much money do I get back if I drop out in week two"), ("natural", "when will my dropped class reimbursement arrive")]),

        ("Financial Aid", "Form 1098-T Tuition Statement for Tax Filing",
         "Form 1098-T summarizes qualified tuition and related expenses paid during the calendar year for IRS education tax credits. Electronic copies are downloadable from the Student Accounts Portal by January 31.",
         [("entity", "Form 1098-T"), ("entity", "1098-T tax form"), ("natural", "where do I download my annual tuition tax statement"), ("natural", "IRS education credit document availability")]),

        ("Financial Aid", "Form W-2 Wage and Tax Statement for Student Employees",
         "On-campus student workers, teaching assistants, and research assistants receive Form W-2 from Payroll Services in Administration Building Room AD-110 or online via Workday by January 31.",
         [("entity", "Form W-2"), ("entity", "W-2 AD-110"), ("natural", "tax form for campus job earnings"), ("natural", "where do teaching assistants get their annual wage statement")]),

        ("Financial Aid", "FAFSA Priority Deadline and Financial Aid Verification",
         "To receive maximum consideration for institutional grants and work-study awards, students must submit the FAFSA using school code 003745 by March 1. Selected students must upload tax transcripts for verification.",
         [("entity", "FAFSA 003745"), ("short", "FAFSA"), ("natural", "what is the school code and cutoff date for federal aid"), ("natural", "financial aid verification document upload")]),

        ("Financial Aid", "Late Payment Penalties and Registration Holds",
         "Accounts with unpaid balances after the published due date incur a $75 late fee and a Bursar financial hold, which prevents adding courses, viewing grades, or ordering official transcripts.",
         [("short", "financial hold"), ("short", "late fee"), ("natural", "why am I blocked from registering due to unpaid balance"), ("natural", "penalty for missing the fee payment deadline")]),

        ("Financial Aid", "Emergency Short-Term Student Loan Program",
         "Degree-seeking students facing unexpected financial hardship may apply for an interest-free emergency loan of up to $1,000 through Financial Aid Office Room FA-205, repayable within 90 days.",
         [("entity", "FA-205 emergency loan"), ("short", "emergency loan"), ("natural", "can the university lend me money for sudden urgent expenses"), ("natural", "short term zero interest cash assistance for students")]),

        # --- HOUSING, DINING & CAMPUS LIFE ---
        ("Housing", "Freshman On-Campus Residency Requirement and Exemptions",
         "All first-year undergraduates under age 21 are required to reside in university residence halls. Exemptions are granted only to students living with parents within 30 miles via Form HS-01.",
         [("entity", "Form HS-01"), ("short", "dorm exemption"), ("natural", "do freshmen have to live in campus housing"), ("natural", "how to commute from home instead of staying in a dorm")]),

        ("Housing", "Residence Hall Contract Cancellation and Room Deposit",
         "Students cancelling their housing contract before July 1 forfeit only the $150 application fee. Cancellations after move-in require approved withdrawal or graduation and incur a prorated termination charge.",
         [("short", "housing cancellation"), ("short", "dorm refund"), ("natural", "how do I cancel my campus room booking without losing full fees"), ("natural", "penalty for moving out of the residence hall mid semester")]),

        ("Housing", "Meal Plan Changes and Dining Dollars Rollover",
         "Students may downgrade or upgrade their semester meal plan during the first two weeks of classes via the Housing Portal. Unused Dining Dollars roll over from Fall to Spring but expire at the end of Spring.",
         [("short", "meal plan"), ("short", "dining dollars"), ("natural", "can I switch to a cheaper food plan after classes begin"), ("natural", "do leftover campus dining credits carry over to next semester")]),

        ("Housing", "Maintenance Requests for Dormitories and Campus Apartments",
         "Non-emergency plumbing, electrical, or HVAC issues in residence halls should be submitted through the FixIt Facilities Portal. Urgent after-hours emergencies should be reported to Facilities Desk at Hall H-01.",
         [("entity", "Hall H-01 FixIt"), ("short", "dorm repair"), ("natural", "who do I contact when my dorm room AC is broken"), ("natural", "how to report a leaking pipe in student housing")]),

        # --- INTERNATIONAL STUDENTS ---
        ("International", "Form I-20 Issuance and Visa Renewal Support",
         "Admitted F-1 international students receive Form I-20 after submitting financial certification and passport copies to the Office of Global Services in Building GS-301.",
         [("entity", "Form I-20"), ("entity", "GS-301 I-20"), ("natural", "documents needed to get my F1 student visa form"), ("natural", "where is the international student office for visa extensions")]),

        ("International", "Curricular Practical Training (CPT) Authorization for Internships",
         "F-1 students seeking off-campus internships must complete two full-time semesters and obtain CPT authorization on Form I-20 before starting work. Submit the offer letter and Form CPT-02 at least 10 days prior.",
         [("entity", "Form CPT-02"), ("short", "CPT"), ("natural", "work permit rules for international students doing summer internships"), ("natural", "can F1 visa holders work off campus during degree")]),

        ("International", "Optional Practical Training (OPT) Application Timeline",
         "Graduating F-1 students may apply for post-completion OPT up to 90 days before their program end date and no later than 60 days after graduation, following an mandatory advising session.",
         [("short", "OPT"), ("short", "OPT timeline"), ("natural", "when can international graduates apply for 12 month US work authorization"), ("natural", "post graduation work permit filing window")]),

        # --- IT, LIBRARY, HEALTH & PARKING ---
        ("IT Services", "Campus Wi-Fi (Eduroam) Setup and MFA Password Reset",
         "Connect to Eduroam using your full university email address and portal password. For locked accounts or Duo Two-Factor Authentication resets, visit the IT Helpdesk in Library Room LB-102 with a photo ID.",
         [("entity", "LB-102 Eduroam"), ("short", "password reset"), ("natural", "how do I fix my locked campus login or two factor app"), ("natural", "connecting laptop to university wireless network")]),

        ("IT Services", "Free Student Software Licenses (MATLAB, Office 365, Adobe)",
         "Enrolled students receive complimentary access to Microsoft 365, MATLAB Campus-Wide License, and discounted Adobe Creative Cloud through the Campus Software Store using single sign-on.",
         [("short", "MATLAB license"), ("short", "free software"), ("natural", "how can students download Microsoft Word or engineering tools for free"), ("natural", "university software portal access")]),

        ("Library", "Library Book Loan Periods, Renewals, and Interlibrary Loan",
         "Undergraduates may borrow up to 25 circulating books for 28 days with up to three online renewals. Items unavailable locally can be requested free of charge through Interlibrary Loan (ILL).",
         [("short", "book renewal"), ("short", "interlibrary loan"), ("natural", "how long can I keep borrowed library textbooks"), ("natural", "getting a research book that our campus library does not own")]),

        ("Library", "24/7 Study Room Reservations and Quiet Zones",
         "Group study rooms in Central Library Levels 2 and 3 can be booked up to 7 days in advance for 2-hour blocks via LibCal. Level 4 is designated as a strict silent study floor.",
         [("short", "study room"), ("short", "silent floor"), ("natural", "how do I reserve a group discussion space in the library"), ("natural", "where is the quietest place to study on campus")]),

        ("Health Services", "Mandatory Student Health Insurance Waiver (Form SH-09)",
         "Full-time students are automatically billed for the University Student Health Plan unless they submit proof of comparable private coverage via Form SH-09 before September 15.",
         [("entity", "Form SH-09"), ("short", "insurance waiver"), ("natural", "how do I opt out of campus medical insurance if I have my own"), ("natural", "deadline to waive student health plan charges")]),

        ("Health Services", "Immunization Records and MMR Vaccine Hold",
         "All incoming students must upload proof of two MMR doses and meningitis vaccination to the Wellness Portal prior to orientation; missing records trigger a registration hold.",
         [("short", "immunization hold"), ("short", "vaccine records"), ("natural", "why is there a medical hold blocking my class sign up"), ("natural", "where to submit vaccination proof before orientation")]),

        ("Campus Life", "Student Parking Permits and Shuttle Bus Routes",
         "Commuter and resident parking decals are sold online by semester zone via Parking Services (Building PK-12). Campus shuttle buses run every 10 minutes between Lot C and the Academic Quad.",
         [("entity", "PK-12 parking"), ("short", "parking permit"), ("natural", "how much and where do I buy a car pass for campus"), ("natural", "bus schedule from commuter lot to main buildings")]),

        ("Campus Life", "Replacement Student ID Card Fee and Lost Card Reporting",
         "Lost or stolen campus ID cards must be deactivated immediately in the Card Portal to protect dining funds. Replacement cards are issued at Student Union SU-105 for a $20 fee.",
         [("entity", "SU-105 ID card"), ("short", "lost ID"), ("natural", "what should I do if I lose my university identity badge"), ("natural", "cost to print a new campus card")]),
    ]

    for cat, title, ans, q_list in curated_entries:
        fid = f"FAQ_{len(faqs)+1:04d}"
        faqs.append({"id": fid, "category": cat, "title": title, "answer": ans})
        for stratum, q_text in q_list:
            queries.append({"query": q_text, "gold_id": fid, "stratum": stratum, "category": cat})

    # -------------------------------------------------------------------------
    # 2. Expand Corpus to 520 Realistic University FAQ Entries + Additional
    #    Non-Verbatim Stratified Queries (to match Section VI.A: >=500 FAQs, >=200 queries)
    # -------------------------------------------------------------------------
    departments = [
        ("CS", "Computer Science"), ("MATH", "Mathematics"), ("PHYS", "Physics"),
        ("CHEM", "Chemistry"), ("BIO", "Biology"), ("ECON", "Economics"),
        ("ENG", "English Literature"), ("HIST", "History"), ("MECH", "Mechanical Engineering"),
        ("ECE", "Electrical Engineering"), ("STAT", "Statistics"), ("PSY", "Psychology"),
        ("BUS", "Business Administration"), ("ARCH", "Architecture"), ("LAW", "Legal Studies")
    ]

    course_levels = [
        ("102", "Foundations II", "101", "C-"),
        ("210", "Intermediate Theory", "102", "C"),
        ("250", "Applied Methods", "210", "C"),
        ("310", "Advanced Seminar", "250", "B-"),
        ("340", "Systems Design", "250", "C+"),
        ("401", "Senior Capstone I", "310", "C"),
        ("450", "Research Thesis", "401", "B"),
    ]

    buildings = ["Hall A", "Science Block SB", "Engineering Wing EW", "Liberal Arts LA", "Business Center BC"]

    # Generate ~105 realistic course-level FAQs (distinct codes so entity matching is tested!)
    course_faq_ids = []
    for dept_code, dept_name in departments:
        for num, cname, prereq_num, min_grade in course_levels:
            fid = f"FAQ_{len(faqs)+1:04d}"
            bldg = random.choice(buildings)
            room = f"{bldg.split()[-1]}-{random.randint(101, 499)}"
            title = f"Prerequisites and Syllabus for {dept_code}{num}: {cname}"
            ans = (
                f"To enroll in {dept_code}{num} ({dept_name} - {cname}), students must pass "
                f"{dept_code}{prereq_num} with a minimum grade of {min_grade}. "
                f"Lectures and lab tutorials are held in {room}. Attendance is mandatory for credit."
            )
            faqs.append({"id": fid, "category": "Academic Regulations", "title": title, "answer": ans})
            course_faq_ids.append((fid, dept_code, num, dept_name, cname, prereq_num, min_grade, room))

    # Sample 45 entity-specific queries from these distinct course FAQs
    for fid, dcode, num, dname, cname, pnum, mgrade, room in random.sample(course_faq_ids, 45):
        variant = random.choice([
            f"{dcode}{num} prerequisite",
            f"minimum grade for {dcode}{num}",
            f"room {room} {dcode}{num}",
            f"can I take {dcode}{num} without {dcode}{pnum}",
        ])
        queries.append({"query": variant, "gold_id": fid, "stratum": "entity", "category": "Academic Regulations"})

    # Generate ~380 diverse administrative, policy, scholarship, facility, & research FAQs
    admin_templates = [
        ("Financial Aid", "Scholarship Renewal Criteria for {topic} Award",
         "Recipients of the {topic} Scholarship must maintain full-time enrollment (12+ credits per term) and a minimum cumulative GPA of {gpa} evaluated every May. Failure to meet renewal criteria triggers one probationary semester.",
         [("short", "{topic_short} renewal"), ("natural", "what GPA keeps my {topic} grant active next year")]),

        ("Academic Regulations", "Transfer Credit Evaluation for {topic} Courses",
         "Courses completed at accredited external institutions in {topic} may transfer if the earned grade is C or higher and syllabi match 80% of university learning outcomes. Submit Form TC-{code} to Admissions.",
         [("entity", "Form TC-{code}"), ("natural", "can I bring in {topic} credits earned at a community college")]),

        ("Campus Life", "{topic} Student Club Registration and Room Booking",
         "Recognized {topic} student organizations may reserve campus auditoriums and receive annual activity funding by submitting Form SA-{code} to Student Affairs before Week 3.",
         [("entity", "Form SA-{code}"), ("short", "{topic_short} club")]),

        ("Career Services", "{topic} Co-op Program Eligibility and Credit",
         "Junior and senior students pursuing a full-time {topic} co-op placement may earn 3 pass/fail academic credits by registering for COOP-{code} and submitting employer evaluations.",
         [("entity", "COOP-{code}"), ("natural", "getting university credit for a paid {topic} work term")]),

        ("IT Services", "Access and Quotas for {topic} Computing Cluster",
         "Researchers and students needing high-memory compute for {topic} workloads can request an account on Node-{code} via the Research Computing Portal with faculty sponsor sign-off.",
         [("entity", "Node-{code}"), ("natural", "how to request GPU or server access for {topic} projects")]),

        ("Housing", "Summer Storage and Break Stay Policy for {topic} Wing",
         "Residents assigned to the {topic} Wing wishing to remain on campus during Winter or Spring Break must register via Housing Form BR-{code} at least 7 days prior to hall closure.",
         [("entity", "Form BR-{code}"), ("natural", "can students stay in {topic} dorms over winter vacation")]),

        ("Health Services", "Counseling and Wellness Workshops for {topic}",
         "The Campus Wellness Center offers confidential weekly support groups and workshops focused on {topic} in Wellness Annex WA-{code}, free to all enrolled students.",
         [("entity", "WA-{code}"), ("natural", "free confidential student counseling sessions for {topic}")]),

        ("Library", "Special Collections and Archival Access for {topic}",
         "Rare manuscripts and archival datasets in {topic} are housed in Special Collections Reading Room SC-{code} and require a 48-hour advance appointment.",
         [("entity", "SC-{code}"), ("short", "{topic_short} archives")]),
    ]

    topics = [
        ("Merit Honors", "merit"), ("STEM Leadership", "STEM"), ("Community Service", "service"),
        ("First-Generation", "first-gen"), ("Performing Arts", "arts"), ("Sustainability", "green"),
        ("Data Analytics", "analytics"), ("Cybersecurity", "cyber"), ("Biomedical", "biomed"),
        ("Robotics", "robotics"), ("Global Studies", "global"), ("Entrepreneurship", "startup"),
        ("Journalism", "media"), ("Public Policy", "policy"), ("Environmental", "enviro"),
        ("Quantum Computing", "quantum"), ("Machine Learning", "ML"), ("Civil Engineering", "civil"),
        ("Aerospace", "aero"), ("Digital Humanities", "humanities"), ("Supply Chain", "logistics"),
        ("Bioinformatics", "bioinfo"), ("Urban Planning", "urban"), ("Renewable Energy", "energy"),
        ("Microbiology", "microbio"), ("Astrophysics", "astro"), ("Linguistics", "ling"),
        ("Cognitive Science", "cogsci"), ("Financial Engineering", "fineng"), ("Sociology", "soc"),
        ("International Trade", "trade"), ("Marine Biology", "marine"), ("Materials Science", "materials"),
        ("Ethics and Law", "ethics"), ("Graphic Design", "design"), ("Music Production", "music"),
        ("Film Studies", "film"), ("Sports Management", "sports"), ("Nutrition", "nutrition"),
        ("Kinesiology", "kines"), ("Social Work", "social"), ("Nursing", "nursing"),
        ("Pharmacy", "pharm"), ("Veterinary Prep", "vet"), ("Hospitality", "hosp"),
        ("Actuarial Science", "actuary"), ("Geology", "geology"), ("Philosophy", "phil")
    ]

    admin_faq_pool = []
    code_counter = 100
    for topic, topic_short in topics:
        for cat, title_t, ans_t, q_templates in admin_templates:
            if len(faqs) >= 520:
                break
            code_counter += 1
            gpa = random.choice(["3.00", "3.25", "3.50"])
            fid = f"FAQ_{len(faqs)+1:04d}"
            title = title_t.format(topic=topic, code=code_counter)
            ans = ans_t.format(topic=topic, gpa=gpa, code=code_counter)
            faqs.append({"id": fid, "category": cat, "title": title, "answer": ans})
            admin_faq_pool.append((fid, cat, topic, topic_short, code_counter, q_templates))

    # Add queries from admin_faq_pool until we have >= 240 total queries balanced across strata
    random.shuffle(admin_faq_pool)
    for fid, cat, topic, topic_short, code, q_templates in admin_faq_pool:
        if len(queries) >= 240:
            break
        for stratum, qt in q_templates:
            if len(queries) >= 240:
                break
            q_text = qt.format(topic=topic, topic_short=topic_short, code=code)
            queries.append({"query": q_text, "gold_id": fid, "stratum": stratum, "category": cat})

    # Deduplicate queries by lowercase text
    seen_q = set()
    unique_queries = []
    for q in queries:
        norm = q["query"].strip().lower()
        if norm not in seen_q:
            seen_q.add(norm)
            unique_queries.append(q)

    # Stratified 30% dev / 70% test split
    by_stratum = {"entity": [], "short": [], "natural": []}
    for q in unique_queries:
        by_stratum[q["stratum"]].append(q)

    dev_queries = []
    test_queries = []
    for stratum, items in by_stratum.items():
        random.shuffle(items)
        n_dev = max(1, int(round(0.30 * len(items))))
        dev_queries.extend(items[:n_dev])
        test_queries.extend(items[n_dev:])

    os.makedirs("data", exist_ok=True)
    with open("data/university_faqs.json", "w", encoding="utf-8") as f:
        json.dump(faqs, f, indent=2)
    with open("data/queries_dev.json", "w", encoding="utf-8") as f:
        json.dump(dev_queries, f, indent=2)
    with open("data/queries_test.json", "w", encoding="utf-8") as f:
        json.dump(test_queries, f, indent=2)

    print(f"Total FAQs: {len(faqs)}")
    print(f"Total unique queries: {len(unique_queries)}")
    print(f"Dev split: {len(dev_queries)} | Test split: {len(test_queries)}")
    for s in ["entity", "short", "natural"]:
        print(f"  Stratum '{s}': dev={sum(1 for x in dev_queries if x['stratum']==s)}, test={sum(1 for x in test_queries if x['stratum']==s)}")


if __name__ == "__main__":
    generate_dataset()
