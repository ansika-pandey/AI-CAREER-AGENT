import json, sys

INTERESTS = {
    "tech": "Computers & technology", "health": "Health, medicine & caring",
    "teach": "Teaching & training", "agri": "Farming, animals & agriculture",
    "defence": "Army, Navy, Air Force & police", "bank": "Banking, money & accounts",
    "govt": "Government & public service", "design": "Art, design & creativity",
    "biz": "Business & own work", "law": "Law & justice",
    "mind": "Psychology & counselling", "sports": "Sports & fitness",
    "media": "Media, writing & communication", "hosp": "Travel, hotels & food",
    "trade": "Working with hands (electrical, repair, building)",
    "science": "Science & research", "social": "Helping people & social work",
}
SKILLS = [
    "Basic maths & arithmetic", "Reasoning & aptitude", "General awareness / current affairs",
    "English reading & writing", "Spoken English", "Hindi / regional language writing",
    "General science", "Physics & maths (12th level)", "Biology & chemistry (12th level)",
    "Accounting basics", "Statistics basics",
    "Computer basics", "MS Office / typing", "Internet & smartphone skills",
    "Programming (Python/Java/C)", "Web development", "Data analysis (Excel/SQL)",
    "Digital marketing", "Video / photo editing",
    "Electrical wiring & safety", "Mechanical / fitting / welding", "Mobile & electronics repair",
    "Solar / renewable basics", "Driving", "Tailoring & stitching", "Cooking & food handling",
    "Farming practices", "Animal care", "Beauty & grooming", "Carpentry / construction",
    "Communication & confidence", "Customer handling & sales", "Teaching / explaining",
    "Counselling & empathy", "Leadership & teamwork", "Business & money management",
    "Physical fitness & discipline", "Basic first aid & health knowledge",
    "Legal & civic awareness", "Creativity & design sense", "Writing & storytelling",
    "Time management & self-study",
]
E = []
def exam(id, name, kind, level, fields, body, what, elig, url=""):
    E.append(dict(id=id, name=name, kind=kind, level=level, fields=fields, body=body, what=what, eligibility=elig, url=url))

exam("jee_main", "JEE Main", "entrance", "12th", ["pcm"], "NTA",
     "National exam for B.E./B.Tech and B.Arch at NITs, IIITs and many colleges. Also the gateway to JEE Advanced (IITs).",
     "12th (or appearing) with Physics, Chemistry and Maths. Check the current bulletin for marks and attempt limits.", "https://jeemain.nta.nic.in")
exam("jee_adv", "JEE Advanced", "entrance", "12th", ["pcm"], "IITs (organising IIT changes every year)",
     "Entrance for the IITs, taken by top JEE Main qualifiers.", "Qualify in the JEE Main merit list; attempt limits apply.", "https://jeeadv.ac.in")
exam("neet_ug", "NEET UG", "entrance", "12th", ["pcb"], "NTA",
     "Single national entrance for MBBS, BDS, AYUSH (BAMS/BHMS/BUMS), BVSc and many nursing and allied-health courses.",
     "12th with Physics, Chemistry and Biology/Biotechnology. Minimum age applies. Check the current bulletin.", "https://neet.nta.nic.in")
exam("cuet_ug", "CUET (UG)", "entrance", "12th", ["any"], "NTA",
     "Common entrance for BA, B.Sc, B.Com and other degrees at central universities and many state and private universities.",
     "12th pass or appearing. Subjects depend on the course and university.", "https://cuet.nta.nic.in")
exam("state_cet", "State CETs (for example MHT-CET in Maharashtra)", "entrance", "12th", ["pcm", "pcb"], "State CET cells",
     "State-level entrance for engineering, pharmacy, agriculture and other degrees in your own state's colleges.",
     "Usually 12th with the required subjects. Domicile rules and seat reservation differ by state.", "")
exam("bitsat", "BITSAT", "entrance", "12th", ["pcm"], "BITS Pilani",
     "Entrance for engineering and other degrees at BITS campuses (private university).",
     "12th with Physics, Chemistry and Maths with minimum marks. Check the website.", "https://www.bitsadmission.com")
exam("clat", "CLAT (UG)", "entrance", "12th", ["any"], "Consortium of National Law Universities",
     "Entrance for 5-year integrated law degrees (BA LLB) at National Law Universities.", "12th pass in any stream. Minimum marks vary.", "https://consortiumofnlus.ac.in")
exam("design_ent", "Design entrances (NIFT, NID DAT, UCEED)", "entrance", "12th", ["any"], "NIFT / NID / IIT Bombay",
     "Entrance for fashion, product, graphic and communication design degrees.", "12th pass in any stream. Check each exam.", "https://www.nift.ac.in")
exam("nchm_jee", "NCHM JEE", "entrance", "12th", ["any"], "NTA",
     "Entrance for the B.Sc in Hospitality and Hotel Administration at NCHM institutes.", "12th pass with English. Check the bulletin.", "https://nchmjee.nta.nic.in")
exam("ca_found", "CA Foundation (ICAI)", "entrance", "12th", ["commerce", "any"], "ICAI",
     "First level of the Chartered Accountant course. You can register early and appear after 12th.", "Check ICAI rules for registration and exam windows.", "https://www.icai.org")
exam("cs_cseet", "CS entry test (CSEET)", "entrance", "12th", ["commerce", "any"], "ICSI",
     "Entry test for the Company Secretary course.", "12th pass or appearing, any stream.", "https://www.icsi.edu")
exam("cma_found", "CMA Foundation", "entrance", "12th", ["commerce", "any"], "ICMAI",
     "First level of the Cost and Management Accountant course.", "12th pass or appearing.", "https://icmai.in")
exam("ipmat", "IPMAT and BBA/BMS entrances", "entrance", "12th", ["any"], "IIMs and business schools",
     "Entrance for 5-year integrated management programmes and BBA at top business schools.", "12th pass. Age and marks differ by institute.", "https://www.iimidr.ac.in")
exam("poly_adm", "Polytechnic (diploma) admission", "entrance", "10th", ["any"], "State technical education boards",
     "Admission to 3-year diploma engineering after 10th. Leads to junior engineer jobs or direct entry to the 2nd year of B.Tech.",
     "10th pass. Rules and entrance tests differ by state.", "")
exam("iti_adm", "ITI admission (NCVT / SCVT)", "entrance", "10th", ["any"], "State ITI admission portals, DGT",
     "Join trade courses of 6 months to 2 years, such as Electrician, Fitter, Welder and COPA (computer operator).",
     "8th or 10th pass depending on the trade. Check your state portal.", "https://dgt.gov.in")
exam("deled", "D.El.Ed (teacher education, state)", "entrance", "12th", ["any"], "State education boards / SCERT",
     "2-year diploma for primary-school teaching. Followed by TET/CTET.", "12th pass. Marks and process vary by state.", "")
exam("bed", "B.Ed entrance (state / NCET)", "entrance", "graduate", ["any"], "State bodies / NTA",
     "Teacher-training degree after graduation. Needed for secondary school teaching.", "Bachelor's degree with minimum marks. Check your state.", "")
exam("gate", "GATE", "entrance", "graduate", ["pcm"], "IITs / IISc (organiser changes every year)",
     "Entrance for M.Tech and used by many PSUs to hire engineers.", "Bachelor's degree (or final year) in engineering, technology or science.", "")
exam("cat", "CAT and other MBA entrances", "entrance", "graduate", ["any"], "IIMs (CAT), others (MAT, XAT)",
     "Entrance for MBA/PGDM at IIMs and other business schools.", "Bachelor's degree with minimum marks (final year allowed).", "https://iimcat.ac.in")
exam("ugc_net", "UGC NET", "entrance", "graduate", ["any"], "NTA",
     "Qualifies you to become an Assistant Professor and for research fellowships (JRF).", "Master's degree (or final year) in the subject.", "https://ugcnet.nta.ac.in")
exam("ctet", "CTET / State TET", "entrance", "graduate", ["any"], "CBSE / state boards",
     "Eligibility test to teach in central and state government schools.", "D.El.Ed or B.Ed (or appearing). Check primary or upper-primary level.", "https://ctet.nic.in")
exam("rrb_group_d", "RRB Group D (Indian Railways)", "govt", "10th", ["any"], "Railway Recruitment Boards",
     "Track maintainer, helper and assistant posts in Indian Railways.", "10th pass or ITI/NCVT (see notification). Age and medical standards apply.", "https://indianrailways.gov.in")
exam("rrb_alp", "RRB ALP & Technician", "govt", "10th", ["any"], "Railway Recruitment Boards",
     "Assistant Loco Pilot and technician posts in Indian Railways.", "10th plus ITI in listed trades, or a diploma/degree in engineering (as notified).", "https://indianrailways.gov.in")
exam("rrb_ntpc", "RRB NTPC (12th and graduate level posts)", "govt", "12th", ["any"], "Railway Recruitment Boards",
     "Clerk, typist, accounts clerk, station master and similar posts. Separate posts for 12th pass and graduates.",
     "12th pass for undergraduate-level posts, graduation for graduate-level posts. See notification.", "https://indianrailways.gov.in")
exam("rrb_je", "RRB JE (Junior Engineer)", "govt", "diploma", ["pcm"], "Railway Recruitment Boards",
     "Junior Engineer posts in Indian Railways.", "Diploma or degree in the relevant engineering branch.", "https://indianrailways.gov.in")
exam("ssc_mts", "SSC MTS and Havaldar", "govt", "10th", ["any"], "Staff Selection Commission",
     "Support-staff posts in central government offices.", "10th pass. Age limits apply.", "https://ssc.gov.in")
exam("ssc_gd", "SSC GD Constable", "defence", "10th", ["any"], "Staff Selection Commission",
     "Constable posts in BSF, CRPF, CISF, ITBP, SSB, Assam Rifles and NCB.", "10th pass. Physical standards and fitness tests apply.", "https://ssc.gov.in")
exam("ssc_chsl", "SSC CHSL", "govt", "12th", ["any"], "Staff Selection Commission",
     "Lower Division Clerk, Postal/Sorting Assistant and Data Entry Operator posts.", "12th pass.", "https://ssc.gov.in")
exam("ssc_cgl", "SSC CGL", "govt", "graduate", ["any"], "Staff Selection Commission",
     "Officer-level posts such as Inspector, Auditor and Tax Assistant in central departments.", "Bachelor's degree in any stream. Some posts need extra qualifications.", "https://ssc.gov.in")
exam("ssc_je", "SSC JE", "govt", "diploma", ["pcm"], "Staff Selection Commission",
     "Junior Engineer posts (civil, electrical, mechanical) in central departments.", "Diploma or degree in the relevant branch.", "https://ssc.gov.in")
exam("ibps_clerk", "IBPS Clerk", "govt", "graduate", ["any"], "IBPS",
     "Clerical posts in public sector banks.", "Bachelor's degree in any stream. Computer knowledge expected.", "https://www.ibps.in")
exam("ibps_po", "IBPS PO", "govt", "graduate", ["any"], "IBPS",
     "Probationary Officer posts in public sector banks.", "Bachelor's degree in any stream.", "https://www.ibps.in")
exam("ibps_rrb", "IBPS RRB (Gramin banks)", "govt", "graduate", ["any"], "IBPS",
     "Office Assistant and Officer posts in Regional Rural Banks that serve villages.", "Bachelor's degree for most posts. Knowing the local language helps.", "https://www.ibps.in")
exam("sbi_exams", "SBI Clerk / PO", "govt", "graduate", ["any"], "State Bank of India",
     "Clerk (Junior Associate) and Probationary Officer posts at SBI.", "Bachelor's degree in any stream.", "https://sbi.co.in/web/careers")
exam("ibps_so", "IBPS SO (including Agriculture Field Officer)", "govt", "graduate", ["pcb", "any"], "IBPS",
     "Specialist Officer posts such as Agriculture Field Officer, IT Officer and Law Officer.", "Degree in the relevant subject (for example agriculture for AFO).", "https://www.ibps.in")
exam("upsc_cse", "UPSC Civil Services (IAS/IPS/IFS)", "govt", "graduate", ["any"], "UPSC",
     "India's top civil services exam for administrative, police and foreign service officers.", "Bachelor's degree in any stream. Age and attempt limits apply.", "https://upsc.gov.in")
exam("state_psc", "State PSC exams", "govt", "graduate", ["any"], "State Public Service Commissions",
     "State civil services and other state government officer posts.", "Bachelor's degree. Domicile rules vary.", "")
exam("nabard", "NABARD Grade A/B", "govt", "graduate", ["any", "pcb"], "NABARD",
     "Officer posts in the bank for agriculture and rural development.", "Bachelor's degree with minimum marks. Check the notification.", "https://www.nabard.org")
exam("kvs_nvs", "KVS / NVS teacher recruitment", "govt", "graduate", ["any"], "KVS / NVS",
     "Teacher posts in Kendriya and Navodaya Vidyalayas.", "Degree plus B.Ed and CTET for most teaching posts.", "https://kvsangathan.nic.in")
exam("india_post_gds", "India Post Gramin Dak Sevak", "govt", "10th", ["any"], "India Post",
     "Branch postmaster and dak sevak posts in village post offices, selected mainly on 10th marks.",
     "10th pass with local language and cycling/smartphone skills. See notification.", "https://indiapostgdsonline.gov.in")
exam("anganwadi_asha", "Anganwadi / ASHA / Panchayat-level posts", "govt", "10th", ["any"], "District and state departments",
     "Local posts such as Anganwadi worker and helper or ASHA, announced district by district.",
     "Local residence and education rules differ by district. Follow your district notices.", "")
exam("police_const", "State Police constable / SI", "defence", "12th", ["any"], "State police recruitment boards",
     "Constable and Sub-Inspector posts in your state police.", "Usually 12th pass for constable, graduation for SI. Physical tests apply.", "")
exam("aai", "AAI recruitment (Air Traffic Control and other posts)", "govt", "graduate", ["pcm"], "Airports Authority of India",
     "Junior Executive (Air Traffic Control) needs a B.Sc with Physics and Maths or an engineering degree. AAI also hires Junior Assistants and others.",
     "As per the current AAI notification.", "https://www.aai.aero")
exam("army_agniveer", "Indian Army Agniveer", "defence", "10th", ["any"], "Indian Army",
     "Four-year Agniveer entry as soldier in General Duty, Technical, Clerk/Store Keeper and Tradesman roles.",
     "8th, 10th or 12th depending on the role. Age and physical standards apply.", "https://joinindianarmy.nic.in")
exam("army_tes", "Army Technical Entry Scheme (10+2 TES)", "defence", "12th", ["pcm"], "Indian Army",
     "Join as an officer cadet after 12th with PCM. Selection by JEE Main score and SSB interview.",
     "12th with Physics, Chemistry and Maths with minimum marks.", "https://joinindianarmy.nic.in")
exam("nda", "NDA & NA (UPSC)", "defence", "12th", ["any"], "UPSC",
     "Entry to the National Defence Academy. Army wing: any stream. Navy and Air Force wings: 12th with Physics and Maths. Held twice a year.",
     "Unmarried candidates in the notified age band. Check the current notice.", "https://upsc.gov.in")
exam("navy_mr", "Navy Agniveer MR (Matric Recruit)", "defence", "10th", ["any"], "Indian Navy",
     "Navy roles such as chef, steward and hygienist for 10th pass candidates.", "10th pass. Age, medical and physical standards apply.", "https://www.joinindiannavy.gov.in")
exam("navy_ssr", "Navy Agniveer SSR (Senior Secondary Recruit)", "defence", "12th", ["pcm", "pcb"], "Indian Navy",
     "Sailor roles for 12th pass candidates.", "12th with Maths and Physics plus Chemistry, Biology or Computer Science. Check the notification.", "https://www.joinindiannavy.gov.in")
exam("navy_btech", "Navy 10+2 (B.Tech) Cadet Entry", "defence", "12th", ["pcm"], "Indian Navy",
     "Join as an officer cadet and study B.Tech at the Naval Academy. Selected by JEE Main rank and SSB interview.",
     "12th with Physics, Chemistry and Maths with minimum marks.", "https://www.joinindiannavy.gov.in")
exam("iaf_agniveer", "IAF Agniveervayu", "defence", "12th", ["any"], "Indian Air Force",
     "Airman roles with separate science and non-science vacancies.", "12th (Maths, Physics and English for science posts) or an equivalent diploma. Check the notification.", "https://agnipathvayu.cdac.in")
exam("coast_guard", "Indian Coast Guard Navik (GD / DB)", "defence", "10th", ["any"], "Indian Coast Guard",
     "Navik General Duty (12th with Maths and Physics) and Domestic Branch (10th pass).", "Depends on the branch. Age and medical standards apply.", "https://joinindiancoastguard.cdac.in")
exam("cds", "CDS (UPSC)", "defence", "graduate", ["any"], "UPSC",
     "Officer entry to IMA, Indian Naval Academy, Air Force Academy and OTA after graduation.", "Bachelor's degree (Navy/Air Force need specific subjects). Age limits apply.", "https://upsc.gov.in")
exam("afcat", "AFCAT", "defence", "graduate", ["any"], "Indian Air Force",
     "Officer entry to the Air Force in flying, technical and ground-duty branches.", "Bachelor's degree. Flying branch needs Physics and Maths in 12th.", "https://afcat.cdac.in")
exam("skill_india", "Skill India Digital Hub and short courses (PMKVY)", "scheme", "10th", ["any"], "Ministry of Skill Development",
     "Free or subsidised short skill courses with certificates, plus a job-linked training portal.", "Open to most youth. Course eligibility differs. Check the current status of each scheme.", "https://www.skillindiadigital.gov.in")
exam("ddugky", "DDU-GKY (rural placement-linked training)", "scheme", "10th", ["any"], "Ministry of Rural Development",
     "Free training and placement for rural poor youth in partner training centres.", "Rural youth in the notified age band. Check the current status and your district centres.", "https://ddugky.info")
exam("rseti", "RSETI (Rural Self-Employment Training)", "scheme", "10th", ["any"], "Banks with Ministry of Rural Development",
     "Free residential short courses to start your own work: dairy, tailoring, mobile repair, beauty, agri-enterprise and more.", "Rural youth, with simple education requirements. Check your district RSETI.", "https://www.nirdpr.org.in")
exam("pm_vishwakarma", "PM Vishwakarma (traditional artisans)", "scheme", "10th", ["any"], "Government of India",
     "Support for traditional artisans and craftspeople: training, toolkit support and credit.", "Artisans in the listed trades. Check current status.", "https://pmvishwakarma.gov.in")
exam("mudra", "Mudra loans (small business)", "scheme", "10th", ["any"], "Banks / MUDRA",
     "Collateral-free loans for small businesses and self-employment.", "Apply at a bank. Terms change, so ask the bank.", "https://www.mudra.org.in")
exam("startup_india", "Startup India", "scheme", "12th", ["any"], "DPIIT",
     "Registration, learning and funding support for new businesses.", "Open to new entrepreneurs.", "https://www.startupindia.gov.in")
exam("nrlm", "NRLM / Self-Help Groups (Aajeevika)", "scheme", "10th", ["any"], "Ministry of Rural Development",
     "Self-help groups, bank linkage and livelihood support, especially for rural women.", "Join through your local SHG or block office.", "https://aajeevika.gov.in")
exam("apprenticeship", "Apprenticeship India", "scheme", "10th", ["any"], "Ministry of Skill Development",
     "Paid on-the-job training with employers.", "Eligibility depends on the trade. Check the portal.", "https://www.apprenticeshipindia.gov.in")
exam("pm_internship", "PM Internship Scheme", "scheme", "10th", ["any"], "Ministry of Corporate Affairs",
     "Internships with top companies. Eligibility and stipend rules change, so check the portal.", "Age and education conditions apply. Check the portal.", "https://pminternship.mca.gov.in")
exam("ncs", "National Career Service (NCS) portal", "scheme", "10th", ["any"], "Ministry of Labour and Employment",
     "Free government job portal with openings, career counselling and local career centres.", "Open to all job seekers.", "https://www.ncs.gov.in")
exam("csc", "Common Service Centre (CSC) / Digital Seva", "scheme", "10th", ["any"], "CSC e-Governance Services",
     "Become a village-level entrepreneur offering government and digital services.", "Basic education and computer skills. Apply on the CSC portal.", "https://csc.gov.in")
exam("kvk", "Krishi Vigyan Kendra (KVK) training", "scheme", "10th", ["any"], "ICAR",
     "Free or low-cost farmer training in every district: crops, dairy, poultry, mushroom, processing.", "Open to farmers and rural youth. Check your district KVK.", "https://kvk.icar.gov.in")
exam("manage", "MANAGE agri-business training", "scheme", "12th", ["any"], "MANAGE, Hyderabad",
     "Training and incubation for agri-entrepreneurs.", "Open to farmers, graduates and entrepreneurs.", "https://www.manage.gov.in")
exam("drone_rpto", "Drone pilot training (DGCA-approved RPTO)", "scheme", "10th", ["any"], "DGCA-approved training organisations",
     "Training for a remote pilot certificate, used in agriculture, surveying and photography.", "Check the current age and education rules on the DGCA site.", "https://digitalsky.dgca.gov.in")
EXAM_IDS = {e["id"] for e in E}

C = []
def career(id, title, group, level, fields, interests, routes, kind, skills, blurb):
    sk = []
    for s in skills:
        name, req = (s, 3) if isinstance(s, str) else s
        assert name in SKILLS, (id, name)
        sk.append({"skill": name, "required": req})
    for i in interests:
        assert i in INTERESTS, (id, i)
    C.append(dict(id=id, title=title, group=group, level=level, fields=fields, interests=interests,
                  routes=routes, kind=kind, skills=sk, blurb=blurb))

G_GOV, G_DEF, G_STU, G_TRADE, G_BIZ, G_PRIV, G_AGRI, G_HEALTH = (
    "Government job", "Defence & uniformed services", "Study & profession", "Skilled trade",
    "Business & self-employment", "Private sector job", "Agriculture & rural livelihood", "Healthcare")
BM, RS, GA, ENG, SENG, HIN, GS, PM_, BIO, ACC, STA = (
    "Basic maths & arithmetic", "Reasoning & aptitude", "General awareness / current affairs",
    "English reading & writing", "Spoken English", "Hindi / regional language writing", "General science",
    "Physics & maths (12th level)", "Biology & chemistry (12th level)", "Accounting basics", "Statistics basics")
CB, OFF, NET, PROG, WEB, DATA, DM, VID = (
    "Computer basics", "MS Office / typing", "Internet & smartphone skills", "Programming (Python/Java/C)",
    "Web development", "Data analysis (Excel/SQL)", "Digital marketing", "Video / photo editing")
ELEC, MECH, MOB, SOL, DRV, TAIL, COOK, FARM, ANIM, BEAUTY, CARP = (
    "Electrical wiring & safety", "Mechanical / fitting / welding", "Mobile & electronics repair",
    "Solar / renewable basics", "Driving", "Tailoring & stitching", "Cooking & food handling",
    "Farming practices", "Animal care", "Beauty & grooming", "Carpentry / construction")
COMM, CUST, TEACH, COUNS, LEAD, BIZ, FIT, AID, LAW, CREA, WRITE, SELF = (
    "Communication & confidence", "Customer handling & sales", "Teaching / explaining", "Counselling & empathy",
    "Leadership & teamwork", "Business & money management", "Physical fitness & discipline",
    "Basic first aid & health knowledge", "Legal & civic awareness", "Creativity & design sense",
    "Writing & storytelling", "Time management & self-study")

career("railway_group_d", "Railway Group D / track maintainer", G_GOV, "10th", ["any"], ["govt", "trade"], ["rrb_group_d"], "exam", [BM, RS, GS, GA, FIT], "Stable railway job with physical work. Selected through a computer test, a physical test and medical.")
career("railway_alp", "Railway Assistant Loco Pilot / Technician", G_GOV, "10th", ["any", "vocational"], ["govt", "trade", "tech"], ["rrb_alp", "iti_adm"], "exam", [BM, RS, GS, MECH, ELEC], "Run and maintain trains. Usually needs 10th plus ITI in a technical trade.")
career("ssc_mts_role", "Government office staff (SSC MTS)", G_GOV, "10th", ["any"], ["govt"], ["ssc_mts"], "exam", [BM, RS, GA, ENG, SELF], "Support-staff jobs in central government offices after the 10th.")
career("police_ssc_gd", "Paramilitary constable (BSF, CRPF, CISF...)", G_DEF, "10th", ["any"], ["defence", "sports", "govt"], ["ssc_gd"], "exam", [BM, RS, GA, FIT, HIN], "Join central armed police forces as a constable. Fitness and medical tests are important.")
career("army_soldier", "Indian Army soldier (Agniveer)", G_DEF, "10th", ["any"], ["defence", "sports"], ["army_agniveer"], "exam", [BM, GS, GA, FIT, LEAD], "Serve as a soldier through the Agniveer scheme. Several roles open for 10th and 12th pass.")
career("navy_sailor_mr", "Indian Navy sailor (Agniveer MR)", G_DEF, "10th", ["any"], ["defence", "hosp"], ["navy_mr"], "exam", [BM, GA, FIT, COOK, LEAD], "Navy roles like chef, steward and hygienist for 10th pass candidates.")
career("coast_guard_navik", "Coast Guard Navik", G_DEF, "10th", ["any"], ["defence", "sports"], ["coast_guard"], "exam", [BM, GS, GA, FIT, RS], "Serve on ships and coastal duty. Domestic Branch needs 10th, General Duty needs 12th with Maths and Physics.")
career("gramin_dak_sevak", "Village post office worker (Gramin Dak Sevak)", G_GOV, "10th", ["any"], ["govt", "social"], ["india_post_gds"], "exam", [BM, HIN, NET, COMM, SELF], "Run the village post office. Selection is mainly on 10th marks, so no big exam.")
career("anganwadi_asha_worker", "Anganwadi / ASHA community health worker", G_GOV, "10th", ["any"], ["social", "health", "teach"], ["anganwadi_asha"], "exam", [COMM, COUNS, AID, HIN, LEAD], "Serve mothers and children in your own village. Hiring is local, announced by district.")
career("electrician", "Electrician (ITI) / wireman", G_TRADE, "10th", ["any", "vocational"], ["trade", "tech", "biz"], ["iti_adm", "skill_india", "rseti"], "skill", [ELEC, BM, FIT, CUST, SOL], "In demand in every village and town. Can work for a company or run your own repair and wiring work.")
career("fitter_welder", "Fitter / welder / machinist (ITI)", G_TRADE, "10th", ["any", "vocational"], ["trade"], ["iti_adm", "skill_india"], "skill", [MECH, BM, FIT, SELF], "Factory and workshop jobs, also self-employment with a small workshop.")
career("mobile_repair", "Mobile and electronics repair technician", G_TRADE, "10th", ["any"], ["tech", "trade", "biz"], ["skill_india", "rseti"], "business", [MOB, CB, CUST, BIZ], "Low-cost start, high local demand. Run your own repair shop or work with a service centre.")
career("solar_technician", "Solar panel installer / technician", G_TRADE, "10th", ["any", "pcm"], ["trade", "tech", "science"], ["skill_india", "iti_adm"], "skill", [SOL, ELEC, BM, FIT, CUST], "Fast-growing green job. Install and service rooftop and village solar systems.")
career("computer_operator", "Computer operator / data entry (COPA)", G_PRIV, "10th", ["any"], ["tech", "govt"], ["iti_adm", "skill_india"], "skill", [CB, OFF, ENG, NET, SELF], "Entry-level office job and the base for many government clerical posts.")
career("csc_operator", "Village digital service centre (CSC) operator", G_BIZ, "10th", ["any"], ["tech", "biz", "social"], ["csc", "skill_india"], "business", [CB, NET, CUST, BIZ, COMM], "Offer government forms, banking and digital services in your village and earn from every service.")
career("tailor_fashion", "Tailoring, garments and fashion work", G_TRADE, "10th", ["any"], ["design", "biz"], ["rseti", "skill_india", "nrlm"], "business", [TAIL, CREA, CUST, BIZ], "Start with stitching and boutique work, then grow into garment units or online selling.")
career("beauty_wellness", "Beauty and wellness professional", G_TRADE, "10th", ["any"], ["design", "biz", "health"], ["rseti", "skill_india"], "business", [BEAUTY, CUST, COMM, BIZ], "Parlour or home-based services. Strong demand and women-friendly work.")
career("hospitality_staff", "Hotel, restaurant and food service", G_PRIV, "10th", ["any"], ["hosp"], ["skill_india"], "skill", [COOK, CUST, COMM, SENG, FIT], "Kitchen, front desk and service jobs in hotels and restaurants. Short courses can open doors.")
career("retail_sales", "Retail and customer service executive", G_PRIV, "10th", ["any"], ["biz", "hosp"], ["skill_india", "ncs"], "skill", [CUST, COMM, BM, CB, SENG], "Shops, malls and call centres hire freshers. Good spoken skills matter most.")
career("modern_farmer", "Modern farming and agri-entrepreneur", G_AGRI, "10th", ["any", "pcb"], ["agri", "biz", "science"], ["kvk", "manage", "mudra", "nrlm"], "business", [FARM, BIZ, BM, CUST, NET], "Move beyond traditional farming: better crops, organic produce, direct selling and farmer groups (FPOs).")
career("dairy_poultry", "Dairy, poultry and fisheries enterprise", G_AGRI, "10th", ["any", "pcb"], ["agri", "biz"], ["kvk", "rseti", "mudra"], "business", [ANIM, BIZ, BM, AID, CUST], "Run a small unit with bank support. Training is available free through KVKs and RSETIs.")
career("food_processing", "Village food processing (pickles, millets, bakery)", G_AGRI, "10th", ["any"], ["biz", "hosp", "agri"], ["nrlm", "rseti", "mudra"], "business", [COOK, BIZ, CUST, DM, BM], "Turn local produce into packaged products. Self-help groups can start together.")
career("drone_operator", "Agriculture drone operator", G_AGRI, "10th", ["any", "pcm"], ["tech", "agri", "science"], ["drone_rpto", "skill_india"], "skill", [CB, NET, FARM, CUST, GS], "New skilled job: spray, survey and photograph fields using drones. Needs approved training.")
career("bank_mitra_agent", "Bank Mitra / insurance and finance agent", G_BIZ, "10th", ["any", "commerce"], ["bank", "biz", "social"], ["skill_india", "csc"], "business", [BM, CUST, COMM, BIZ, CB], "Serve villagers as a banking correspondent or licensed insurance agent, earning commission.")
career("startup_business", "Start your own business", G_BIZ, "10th", ["any"], ["biz"], ["rseti", "mudra", "startup_india", "nrlm"], "business", [BIZ, CUST, BM, COMM, LEAD], "From a village shop to a startup. Free training (RSETI), loans (Mudra) and support (Startup India) exist.")
career("diploma_engineer", "Diploma engineer / Junior Engineer", G_STU, "10th", ["any", "pcm", "vocational"], ["tech", "trade", "science"], ["poly_adm", "rrb_je", "ssc_je"], "study", [BM, GS, MECH, ELEC, CB], "3-year diploma after 10th. Leads to junior engineer jobs or lateral entry into B.Tech.")
career("ssc_chsl_clerk", "Government clerk (SSC CHSL)", G_GOV, "12th", ["any"], ["govt"], ["ssc_chsl"], "exam", [BM, RS, GA, ENG, OFF], "Clerk, postal assistant and data entry posts in central departments after 12th.")
career("railway_ntpc_ug", "Railway clerk / accounts clerk (NTPC 12th level)", G_GOV, "12th", ["any"], ["govt"], ["rrb_ntpc"], "exam", [BM, RS, GA, ENG, OFF], "Clerical and ticketing posts in Indian Railways.")
career("nda_officer", "Armed forces officer through NDA", G_DEF, "12th", ["any", "pcm"], ["defence", "sports", "science"], ["nda"], "exam", [PM_, BM, ENG, GA, FIT], "Train at the National Defence Academy and become an Army, Navy or Air Force officer after graduation.")
career("army_navy_tech_officer", "Technical officer cadet (Army TES / Navy B.Tech)", G_DEF, "12th", ["pcm"], ["defence", "tech", "science"], ["army_tes", "navy_btech", "jee_main"], "exam", [PM_, BM, ENG, FIT, LEAD], "Study engineering while training as an officer cadet. Needs 12th PCM.")
career("navy_sailor_ssr", "Indian Navy sailor (Agniveer SSR)", G_DEF, "12th", ["pcm", "pcb"], ["defence", "tech"], ["navy_ssr"], "exam", [PM_, GS, GA, FIT, RS], "Technical sailor roles for 12th pass candidates with Maths and Physics.")
career("airman_iaf", "Indian Air Force airman (Agniveervayu)", G_DEF, "12th", ["any", "pcm"], ["defence", "tech"], ["iaf_agniveer"], "exam", [BM, GS, ENG, FIT, RS], "Serve in technical and non-technical airman roles.")
career("state_police", "State police constable / sub-inspector", G_DEF, "12th", ["any"], ["defence", "law", "govt"], ["police_const"], "exam", [GA, RS, FIT, LAW, HIN], "Serve in your state police. Process and rules are set by each state.")
career("engineer_btech", "Engineer (B.Tech / B.E.)", G_STU, "12th", ["pcm"], ["tech", "science", "trade"], ["jee_main", "jee_adv", "state_cet", "bitsat"], "study", [PM_, PROG, BM, ENG, SELF], "4-year degree leading to jobs in IT, manufacturing, civil, electrical and many other fields.")
career("software_developer", "Software developer / IT professional", G_PRIV, "12th", ["pcm", "any"], ["tech"], ["jee_main", "cuet_ug", "state_cet"], "study", [PROG, WEB, DATA, ENG, SELF], "Build apps and websites. Possible through B.Tech, BCA or strong self-learning with projects.")
career("data_analyst", "Data analyst / AI helper roles", G_PRIV, "12th", ["pcm", "commerce", "any"], ["tech", "science", "bank"], ["cuet_ug", "state_cet"], "study", [DATA, STA, CB, ENG, PROG], "Work with data in Excel, SQL and Python. Growing demand in banks, retail and health.")
career("doctor_mbbs", "Doctor (MBBS / BDS)", G_HEALTH, "12th", ["pcb"], ["health", "science", "social"], ["neet_ug"], "study", [BIO, GS, COUNS, SELF, AID], "5.5-year degree after NEET UG. Government colleges are low cost, seats are limited.")
career("ayush_doctor", "AYUSH doctor (BAMS / BHMS / BUMS)", G_HEALTH, "12th", ["pcb"], ["health", "science", "social"], ["neet_ug"], "study", [BIO, GS, COUNS, AID, SELF], "Ayurveda, homoeopathy and Unani doctors. Admission through NEET UG counselling.")
career("nurse_midwife", "Nurse / midwife (ANM, GNM, B.Sc Nursing)", G_HEALTH, "12th", ["pcb", "any"], ["health", "social"], ["neet_ug"], "study", [AID, BIO, COUNS, COMM, FIT], "High demand everywhere including rural hospitals. Entry rules differ for ANM, GNM and B.Sc, so check your state nursing council.")
career("lab_paramedic", "Lab technician / paramedic (DMLT, OT, radiology)", G_HEALTH, "12th", ["pcb"], ["health", "science", "tech"], ["skill_india"], "study", [BIO, AID, CB, COMM, GS], "Shorter courses with quick jobs in hospitals, labs and diagnostic centres.")
career("pharmacist", "Pharmacist (D.Pharm / B.Pharm)", G_HEALTH, "12th", ["pcb", "pcm"], ["health", "science", "biz"], ["state_cet"], "study", [BIO, GS, CUST, ACC, SELF], "Work in medical stores, hospitals and pharma companies, or open your own pharmacy after registration.")
career("physio_ot", "Physiotherapist / occupational therapist", G_HEALTH, "12th", ["pcb"], ["health", "sports", "social"], ["state_cet", "cuet_ug"], "study", [BIO, AID, COUNS, FIT, COMM], "Help people recover from injury and illness. Strong demand in clinics and sports.")
career("psychologist", "Psychologist / counsellor", G_STU, "12th", ["any"], ["mind", "social", "health", "teach"], ["cuet_ug"], "study", [COUNS, COMM, WRITE, STA, SELF], "BA/B.Sc Psychology, then MA/M.Sc. For clinical work, a recognised M.Phil/PG route and registration are needed, so plan 5+ years.")
career("social_worker", "Social worker / NGO programme officer", G_STU, "12th", ["any"], ["social", "mind", "govt"], ["cuet_ug"], "study", [COMM, COUNS, LEAD, WRITE, LAW], "BSW/MSW or related degree. Work with NGOs, government schemes and community projects.")
career("school_teacher", "School teacher", G_GOV, "12th", ["any"], ["teach", "social", "govt"], ["deled", "bed", "ctet", "kvs_nvs"], "exam", [TEACH, COMM, ENG, GA, SELF], "Primary teacher after D.El.Ed or B.Ed and TET/CTET. Government and private schools both hire.")
career("ca_cs_cma", "Chartered Accountant / Company Secretary / Cost Accountant", G_STU, "12th", ["commerce", "any"], ["bank", "biz", "law"], ["ca_found", "cs_cseet", "cma_found"], "study", [ACC, BM, ENG, SELF, LAW], "Professional courses with exams in stages. High respect and demand but needs steady study.")
career("accountant_gst", "Accountant / GST and tax assistant", G_PRIV, "12th", ["commerce", "any"], ["bank", "biz"], ["cuet_ug", "skill_india"], "skill", [ACC, OFF, BM, CB, COMM], "B.Com plus Tally and GST skills. Work in firms, shops or start a tax-filing service.")
career("lawyer", "Lawyer", G_STU, "12th", ["any"], ["law", "govt", "social"], ["clat", "cuet_ug"], "study", [LAW, ENG, WRITE, COMM, RS], "BA LLB or LLB after graduation. District court practice, corporate law, judiciary exams.")
career("designer", "Designer (fashion, graphics, product)", G_STU, "12th", ["any"], ["design", "media", "biz"], ["design_ent"], "study", [CREA, VID, COMM, CB, BIZ], "Design degrees through NIFT, NID, UCEED or private colleges, or start with short digital design courses.")
career("journalist_creator", "Journalist / content creator", G_PRIV, "12th", ["any"], ["media", "design", "social"], ["cuet_ug"], "study", [WRITE, COMM, VID, NET, ENG], "Reporting, video and social media. Local-language content creators are in high demand.")
career("hotel_management", "Hotel management and tourism", G_STU, "12th", ["any"], ["hosp", "biz"], ["nchm_jee"], "study", [COOK, CUST, COMM, SENG, LEAD], "Degree or diploma with jobs in hotels, airlines and travel companies.")
career("sports_fitness", "Sports coach / fitness trainer", G_PRIV, "12th", ["any"], ["sports", "health", "teach"], ["cuet_ug"], "study", [FIT, TEACH, COMM, AID, LEAD], "Coaching, gym training and physical education. Courses are available at sports universities.")
career("freelance_digital", "Freelancer in digital skills (content, video, marketing)", G_BIZ, "12th", ["any"], ["tech", "media", "design", "biz"], ["skill_india"], "business", [DM, VID, WRITE, CB, CUST], "Earn from home or village by serving clients online. Start with free courses and sample work.")
career("agri_graduate", "Agriculture officer / agri scientist", G_STU, "12th", ["pcb", "pcm"], ["agri", "science", "govt"], ["cuet_ug", "state_cet", "ibps_so"], "study", [FARM, BIO, GS, DATA, COMM], "B.Sc Agriculture then jobs in banks, state departments, research and agri-companies.")
career("veterinary", "Veterinary doctor", G_HEALTH, "12th", ["pcb"], ["agri", "health", "science"], ["neet_ug"], "study", [ANIM, BIO, AID, COMM, GS], "BVSc after NEET UG. Strong need in rural areas for livestock health.")
career("forest_guard", "Forest guard / ranger", G_GOV, "12th", ["any"], ["agri", "govt", "science"], ["state_psc"], "exam", [FIT, GA, GS, HIN, LEAD], "Protect forests and wildlife. Recruitment is by state; physical tests are important.")
career("ssc_cgl_officer", "Central government officer (SSC CGL)", G_GOV, "graduate", ["any"], ["govt", "bank"], ["ssc_cgl"], "exam", [BM, RS, GA, ENG, OFF], "Inspector, auditor and tax assistant posts in central departments.")
career("bank_officer", "Bank clerk / officer (IBPS, SBI, Gramin banks)", G_GOV, "graduate", ["any", "commerce"], ["bank", "govt", "social"], ["ibps_clerk", "ibps_po", "ibps_rrb", "sbi_exams"], "exam", [BM, RS, ENG, GA, CB], "Public sector bank jobs. Gramin banks serve villages and value local language skills.")
career("civil_services", "Civil services officer (IAS / IPS / state PSC)", G_GOV, "graduate", ["any"], ["govt", "law", "social"], ["upsc_cse", "state_psc"], "exam", [GA, WRITE, ENG, LAW, SELF], "Top administrative and police posts. Needs long preparation but any degree is accepted.")
career("defence_officer", "Armed forces officer (CDS / AFCAT)", G_DEF, "graduate", ["any"], ["defence", "sports"], ["cds", "afcat"], "exam", [ENG, GA, RS, FIT, LEAD], "Join as an officer after graduation through CDS or AFCAT.")
career("air_traffic_controller", "Air Traffic Controller (AAI)", G_GOV, "graduate", ["pcm"], ["tech", "govt", "science"], ["aai"], "exam", [PM_, ENG, SENG, RS, SELF], "Guide aircraft at airports. Needs a B.Sc with Physics and Maths or an engineering degree, then AAI selection and training.")
career("lecturer_researcher", "College lecturer / researcher", G_STU, "graduate", ["any"], ["teach", "science"], ["ugc_net", "gate"], "exam", [TEACH, WRITE, ENG, STA, SELF], "Postgraduate degree, then NET/JRF or PhD. Teach and do research.")
career("mba_manager", "Business manager (MBA)", G_STU, "graduate", ["any"], ["biz", "bank"], ["cat"], "study", [BM, ENG, COMM, LEAD, BIZ], "MBA through CAT/MAT and similar exams. Careers in sales, operations, finance and HR.")
career("gate_engineer", "Engineer in PSU / M.Tech through GATE", G_GOV, "graduate", ["pcm"], ["tech", "govt", "science"], ["gate"], "exam", [PM_, PROG, ENG, SELF, BM], "Use a GATE score for M.Tech or for engineer jobs in public sector companies.")
career("graduate_teacher", "Graduate / secondary teacher (B.Ed + TET)", G_GOV, "graduate", ["any"], ["teach", "social", "govt"], ["bed", "ctet", "kvs_nvs"], "exam", [TEACH, COMM, ENG, GA, SELF], "B.Ed after graduation and TET/CTET lets you teach in government and private schools.")
career("rural_development_pro", "Rural development / NGO professional", G_PRIV, "graduate", ["any"], ["social", "agri", "govt"], ["nrlm", "nabard"], "skill", [COMM, WRITE, LEAD, DATA, COUNS], "Work with NGOs, banks and government missions on livelihoods, water, farming and women's groups.")
career("nabard_officer", "Rural bank officer (NABARD)", G_GOV, "graduate", ["any", "pcb"], ["bank", "agri", "govt"], ["nabard"], "exam", [BM, ENG, GA, DATA, WRITE], "Officer posts in the bank for agriculture and rural development.")

for c in C:
    for r in c["routes"]:
        assert r in EXAM_IDS, (c["id"], r)
assert len({c["id"] for c in C}) == len(C) and len(EXAM_IDS) == len(E)

RESOURCES = [
    {"name": "SWAYAM", "url": "https://swayam.gov.in", "use": "Free online courses from Indian universities, with certificates"},
    {"name": "NPTEL", "url": "https://nptel.ac.in", "use": "Free engineering, science and skills lectures from IITs and IISc"},
    {"name": "Skill India Digital Hub", "url": "https://www.skillindiadigital.gov.in", "use": "Government skill courses and job-linked training"},
    {"name": "DIKSHA / NCERT books", "url": "https://diksha.gov.in", "use": "Free school-level lessons and NCERT textbooks (class 6 to 12)"},
    {"name": "National Career Service (NCS)", "url": "https://www.ncs.gov.in", "use": "Government job search and career counselling"},
    {"name": "Khan Academy", "url": "https://www.khanacademy.org", "use": "Free maths and science lessons"},
    {"name": "freeCodeCamp", "url": "https://www.freecodecamp.org", "use": "Free coding and web development courses"},
    {"name": "British Council LearnEnglish", "url": "https://learnenglish.britishcouncil.org", "use": "Free spoken and written English practice"},
    {"name": "Krishi Vigyan Kendra (KVK)", "url": "https://kvk.icar.gov.in", "use": "Free farmer and livelihood training in your district"},
    {"name": "RSETI", "url": "https://www.nirdpr.org.in", "use": "Free self-employment training"},
    {"name": "ITI / local training centres", "url": "https://dgt.gov.in", "use": "Hands-on trade training"},
    {"name": "Google Digital Garage / YouTube tutorials", "url": "https://learndigital.withgoogle.com", "use": "Free digital marketing and computer basics lessons"},
]
OFFICIAL = ["nta.nic.in", "nta.ac.in", "jeemain.nta.nic.in", "neet.nta.nic.in", "cuet.nta.nic.in", "ugcnet.nta.ac.in",
    "nchmjee.nta.nic.in", "upsc.gov.in", "ssc.gov.in", "ssc.nic.in", "indianrailways.gov.in", "rrbcdg.gov.in", "rrbapply.gov.in",
    "ibps.in", "sbi.co.in", "joinindianarmy.nic.in", "joinindiannavy.gov.in", "joinindiancoastguard.cdac.in",
    "agnipathvayu.cdac.in", "afcat.cdac.in", "aai.aero", "indiapostgdsonline.gov.in", "indiapost.gov.in", "ncs.gov.in",
    "apprenticeshipindia.gov.in", "pminternship.mca.gov.in", "employmentnews.gov.in", "nabard.org", "kvsangathan.nic.in",
    "navodaya.gov.in", "ctet.nic.in", "icai.org", "icsi.edu", "icmai.in", "consortiumofnlus.ac.in", "jeeadv.ac.in",
    "josaa.nic.in", "mcc.nic.in", "dgt.gov.in", "skillindiadigital.gov.in", "msde.gov.in", "ddugky.info",
    "pmvishwakarma.gov.in", "startupindia.gov.in", "aajeevika.gov.in", "csc.gov.in", "icar.gov.in", "icar.org.in",
    "kvk.icar.gov.in", "manage.gov.in", "swayam.gov.in", "nptel.ac.in", "mahacet.org", "cetcell.mahacet.org",
    "nift.ac.in", "nid.edu", "uceed.iitb.ac.in", "iimcat.ac.in", "mudra.org.in", "nirdpr.org.in", "digitalsky.dgca.gov.in",
    "diksha.gov.in", "ncert.nic.in", "bitsadmission.com", "iimidr.ac.in"]
kb = {"meta": {"reviewed": "December 2026", "note": "Curated guide for stable facts. Dates, vacancies, cutoffs and notifications are fetched live."},
      "interests": INTERESTS, "skills": SKILLS, "exams": E, "careers": C, "resources": RESOURCES,
      "domains": {"official": OFFICIAL, "cutoff_extra": ["shiksha.com", "careers360.com", "collegedunia.com"],
                  "jobs_extra": ["internshala.com", "apna.co", "freejobalert.com", "indeed.co.in"]}}
json.dump(kb, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(E), "exams/schemes,", len(C), "careers,", len(SKILLS), "skills")
