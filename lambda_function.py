import json
import os
import urllib.request
import re

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────

HF_TOKEN = os.environ.get("HF_API_TOKEN", "")
HF_MODEL_URL = "https://api-inference.huggingface.co/models/google/flan-t5-base"

# ─────────────────────────────────────────────────────────────────────────────
# MULTILINGUAL KEYWORD BANKS
# ─────────────────────────────────────────────────────────────────────────────

HOW_TO_APPLY_KEYWORDS = [
    # English
    "how to apply","apply","application process","register","where to apply",
    "apply online","apply offline","how do i apply","sign up","enroll","enrollment",
    "join","get started",
    # Hindi
    "kaise apply","apply kaise","apply kaise kare","kaise kare","apply karna",
    "registration kaise","kahan apply","kaise milega","kaise le sakte",
    "kaise register","kaise jude","aveden kaise","avedan",
    # Bengali
    "kivabe apply","kivabe register","apply korbo kivabe","nomination kora",
    "registration kivabe","kothay apply","kivabe paabo",
    # Marathi
    "kase apply","arj kasa","kasa milel","kasa nondvave","kasa bharu",
    "kase register","kase sahbhagi","arj kasa karave",
    # Tamil
    "yeppadi apply","pattivugal","engae apply","padivoo yeppadi",
    # Telugu
    "ela apply","ela register","ela pandu","apply cheyandi","ela cheyali",
    "nondana ela","ela paadukovalenu",
    # Kannada
    "hege apply","hege register","elli apply","hege padeyuvudu",
    "hege saguthade","apply maduvudu hege",
    # Malayalam
    "epidi apply","engane register","apply cheyyan","registration engane",
]

ELIGIBILITY_KEYWORDS = [
    # English
    "eligibility","eligible","who can","qualification","criteria",
    "who is eligible","am i eligible","can i apply","income limit",
    "age limit","who qualifies","requirement","qualify","entitled",
    "can i get","do i qualify",
    # Hindi
    "kaun apply kar sakta","eligible kaun","kaun le sakta","yogyata",
    "kaun hai eligible","kya main apply kar sakta","patrata","arh",
    "kis ke liye","kon eligible","kaun fayda utha sakta",
    # Bengali
    "ke apply korte pare","eligible ke","yogy ke","patrata",
    "ami ki eligible","ke paabe","kadar jonno",
    # Marathi
    "kon apply karu shakto","patrata","eligible kon","kona milel",
    "kona sathi","mazyasathi aahe ka","yogyata",
    # Tamil
    "thaguthi","yaar paduvar","naan eligible aa",
    # Telugu
    "ela arhulu","arhata","ela paatrudu","evaru apply cheyachu",
    "nenu eligible aa","evaru paadukovalenu",
    # Kannada
    "yaru apply madabahudu","arhateyaru","eligible yaru","nanu eligible aa",
    # Malayalam
    "arkkum kittum","ente yoyhyatha","entitled aano","eligible aano",
]

DOCUMENTS_KEYWORDS = [
    # English
    "documents","document","papers","paperwork","required","proof",
    "certificate","what papers","id proof","mandatory","attachment",
    "what do i need","forms needed",
    # Hindi
    "kya chahiye","kaun se documents","kaagaz","praman patra",
    "kya kya chahiye","zaruri documents","document list","kaagaz kya",
    "praman","dastaveez",
    # Bengali
    "ki ki lagbe","documents ki ki","kaagoj ki ki","proman patra",
    "ki ki dorkar","ki ki dite hobe",
    # Marathi
    "kai kaagad","kai lagel","kaagad patre","kai shurit kaagad",
    "kai pahije","kon kon kaagad",
    # Tamil
    "aavana enna","enna vennum","documents enna",
    # Telugu
    "emi kavali","ela kaagitaalu","prastuthinchali","emi submit cheyali",
    # Kannada
    "yaava documents","enu beku","yaava kaagathagalu","enu submit",
    # Malayalam
    "ent venam","enth bekkanu","documents enthokkeyanu",
]

DEADLINE_KEYWORDS = [
    # English
    "deadline","last date","when to apply","time limit","expiry",
    "validity","still active","discontinued","active","scheme active",
    "when apply","closing date","end date","apply by when",
    # Hindi
    "antim tithi","kab tak apply","deadline kya hai","last date kya",
    "band ho gaya","kab se shuru","kab tak milega","abhi active hai",
    "kab expire","time limit kya",
    # Bengali
    "shesh tarik","kobe porjonto","deadline koto","ki shesh hoyeche",
    "ekhono active ache ki","kobe shuru",
    # Marathi
    "shevtchi tarikh","kiti diwas baki","aaj aahe ka","kevha band",
    "shevtcha din",
    # Tamil
    "deadline enna","innum irukka","eppo mudiyu",
    # Telugu
    "chivari tariku","deadline em","inkaa active gaa","epudu band",
    # Kannada
    "kadeyina dinanka","deadline yaavaga","inkoo active ideyaa",
    # Malayalam
    "deadline ent","ippozum nadata","eppo expire",
]

BENEFIT_KEYWORDS = [
    # English
    "benefit","amount","how much","money","advantage","what do i get",
    "payment","subsidy","grant","loan amount","pension amount",
    "scholarship amount","how much money","what is given","insurance amount",
    "what will i receive","what is offered",
    # Hindi
    "kitna milega","kitne paise","kya milta hai","kya fayda",
    "labh","kitni rashi","kitna paisa","pension kitni","loan kitna",
    "kitna subsidy","kitna benefit","kya milega mujhe",
    # Bengali
    "koto taka","ki paabo","koto paabo","labh ki","ki ki paabo",
    "koto taka dewa hoy","ki ki subidha",
    # Marathi
    "kitna milel","kitke paise","kaay fayde","kitna labh",
    "kiti rupaye","kitki madad","kiti anudan",
    # Tamil
    "evvalavu kidaikkum","palan enna","entha alavuku",
    # Telugu
    "entha vastundi","labham em","entha ichtharu","entha rupayalu",
    # Kannada
    "eshtu siguttade","labhagalu yaavuve","eshtu hana",
    # Malayalam
    "entha kittu","etra panam","labham enth",
]

STATUS_KEYWORDS = [
    # English
    "status","track","check status","application status","payment status",
    "check my","how to check","where to check","track application",
    "is it processed","payment received","approved",
    # Hindi
    "status kaise dekhe","kaise check kare","payment kab aayega",
    "mera status","rejected kyu","kyc pending","payment nahi aaya",
    "naam list mein hai","check karna hai",
    # Bengali
    "status kivabe dekhbo","ki status","payment aseni","rejected keno",
    "kivabe track korbo","aamar naam ache ki",
    # Marathi
    "status kasa baghave","status kaay aahe","payment kase tapasave",
    # Tamil
    "status paakka","payment vanthuchaa","approved aa",
    # Telugu
    "status ela chudali","ela track","payment vastundaa","reject chesaaru",
    # Kannada
    "status hege nodali","ela check madali","payment banditaa",
    # Malayalam
    "track cheyyan","payment vanno","reject aayo",
]

COMPLAINT_KEYWORDS = [
    # English
    "complaint","helpline","toll free","problem","issue","grievance",
    "fraud","scam","report","customer care","contact","not working",
    "where to complain","raise complaint",
    # Hindi
    "shikayat","problem hai","helpline number","toll free number",
    "fraud hua","kahan complain kare","contact kaise kare",
    "dhoka diya","problem report",
    # Bengali
    "oboigan","helpline number ki","somosya","fraud hoyeche",
    # Marathi
    "takar","samasyaa","helpline kasa","fraud zala",
    # Tamil
    "helpline number","contact enna","fraud nadanthathu",
    # Telugu
    "complaint ela","samasya","helpline number em","contact ela",
    # Kannada
    "complaint hege","helpline number yenu","samasyae ide",
    # Malayalam
    "complaint cheyyan","helpline number ent","fraud ayi",
]

RENEWAL_KEYWORDS = [
    # English
    "renew","renewal","update","change bank","correct name",
    "update details","reapply","modify","edit","correction",
    # Hindi
    "navenikaran","details update kare","bank account badle",
    "naam correct kaise","aadhaar link kaise","dobara apply",
    "mobile number update","sudhar karna",
    # Bengali
    "nobokayon","details update korbo","bank change korbo",
    # Marathi
    "naveen karna","update kasa karave","bank badle","naav sudharawa",
    # Tamil
    "update cheyya","bank change","maru apply",
    # Telugu
    "update ela","bank change ela","pera correct","renew ela",
    # Kannada
    "update madali","bank badali","hesaru tiddali","renew madali",
    # Malayalam
    "update cheyyan","bank change","renewal epidi",
]

TELL_ME_KEYWORDS = [
    # English
    "tell me about","tell me","explain","details","information about",
    "what is","describe","overview","about","full details","summary",
    # Hindi
    "bata do","batao","kya hai","samjhao","jankari do",
    "ke baare mein batao","poori jankari",
    # Bengali
    "bolo","ki","bolun","janaun","details bolo",
    # Marathi
    "sangaa","kaay aahe","mahiti dya","samjava",
    # Tamil
    "sollunga","enna","vivarangal",
    # Telugu
    "cheppandi","em","vivaram cheppandi",
    # Kannada
    "heli","yenu","vivara heli",
    # Malayalam
    "parayo","ent","vivaram parayo",
]

COMPARE_KEYWORDS = [
    "difference","compare","better","vs","versus","which is better",
    "fark","better hai","comparison","similar scheme","alternative",
]

# ─────────────────────────────────────────────────────────────────────────────
# LANGUAGE DETECTION
# ─────────────────────────────────────────────────────────────────────────────

LANGUAGE_INDICATORS = {
    "hindi": ["kya","hai","kaise","mera","meri","aap","hum","nahi","ko","se",
              "ke","ka","ki","ho","karo","kab","kahan","kitna","milega","chahiye","batao"],
    "bengali": ["ami","tumi","aamar","ki","keno","kivabe","kothay","hoyeche",
                "korbo","paabo","dekhbo","ache"],
    "marathi": ["kasa","kaay","aahe","mala","tula","amhi","kiti","milel",
                "karave","kaayam","sathi","dya"],
    "tamil": ["enna","epdi","yaar","evvalavu","vanthu","kidaikkum","sollu",
              "paarunga","naan","oru","thaa"],
    "telugu": ["ela","em","nenu","meru","vastundi","cheyali","undi",
               "cheppandi","kaadu","avutundi"],
    "kannada": ["hege","yenu","nanu","neevu","baruttade","madali","illi",
                "alli","siguttade","illa"],
    "malayalam": ["epidi","ent","njan","ningal","kittum","cheyyan",
                  "engane","ithanu","allatha","venam"],
}

def detect_language(text):
    q = text.lower()
    scores = {lang: 0 for lang in LANGUAGE_INDICATORS}
    for lang, indicators in LANGUAGE_INDICATORS.items():
        for word in indicators:
            if word in q:
                scores[lang] += 1
    best_lang = max(scores, key=scores.get)
    if scores[best_lang] >= 1:
        return best_lang
    return "english"

# ─────────────────────────────────────────────────────────────────────────────
# FULL 124+ SCHEMES DATABASE
# ─────────────────────────────────────────────────────────────────────────────

SCHEMES = [
    # ── AGRICULTURE & FARMERS WELFARE ──────────────────────────────────────
    {
        "name": "Pradhan Mantri Kisan Samman Nidhi",
        "keywords": ["pm kisan","kisan samman","farmer income","kisan nidhi","kisaan","6000"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Financial assistance of Rs. 6,000 per year (3 installments of Rs. 2,000 each) directly to farmers' bank accounts.",
        "eligibility": "Small and marginal farmers with cultivable land up to 2 hectares. Excludes institutional landholders, constitutional post holders, government employees, income taxpayers.",
        "documents": ["Aadhaar Card","Land Records / Khatoni","Bank Account Passbook","Mobile Number"],
        "apply": "Visit pmkisan.gov.in or nearest CSC. Self-register on PM Kisan portal.",
        "website": "https://pmkisan.gov.in",
        "start_date": "December 1, 2018",
        "end_date": "Ongoing",
        "helpline": "155261 / 1800-115-526 (Toll Free)"
    },
    {
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "keywords": ["fasal bima","crop insurance","pmfby","kisan bima","fasal suraksha"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Crop insurance for losses due to natural calamities. Premium 1.5% Rabi, 2% Kharif, 5% commercial crops.",
        "eligibility": "All farmers including sharecroppers growing notified crops in notified areas.",
        "documents": ["Aadhaar Card","Land Records","Bank Account","Sowing Certificate","Photo"],
        "apply": "Apply at bank, insurance company, CSC or pmfby.gov.in before seasonal cut-off.",
        "website": "https://pmfby.gov.in",
        "start_date": "Kharif 2016",
        "end_date": "Ongoing (Seasonal)",
        "helpline": "1800-200-7710"
    },
    {
        "name": "Pradhan Mantri Krishi Sinchai Yojana",
        "keywords": ["krishi sinchai","irrigation scheme","sinchai yojana","water farming","drip irrigation"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Subsidy up to 55% (small/marginal farmers) and 45% (others) for drip/sprinkler irrigation systems.",
        "eligibility": "All farmers. Priority to small/marginal farmers, SC/ST, land reform beneficiaries.",
        "documents": ["Aadhaar Card","Land Records","Bank Account","Caste Certificate (if applicable)"],
        "apply": "Apply through State Agriculture Department or pmksy.gov.in.",
        "website": "https://pmksy.gov.in",
        "start_date": "2015-16",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "Soil Health Card Scheme",
        "keywords": ["soil health card","mitti jach","soil card","soil testing","mitti"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Free soil health card with nutrient status and fertilizer recommendations to improve yield and reduce input costs.",
        "eligibility": "All farmers across India.",
        "documents": ["Land Records","Aadhaar Card"],
        "apply": "Contact nearest KVK (Krishi Vigyan Kendra) or Agriculture Department. Online at soilhealth.dac.gov.in.",
        "website": "https://soilhealth.dac.gov.in",
        "start_date": "February 19, 2015",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "Paramparagat Krishi Vikas Yojana",
        "keywords": ["paramparagat krishi","organic farming","jaivik kheti","pkvy"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Rs. 50,000/hectare for 3 years for organic farming. Covers certification, marketing, and organic inputs.",
        "eligibility": "Farmers forming clusters of 20 hectares for organic farming.",
        "documents": ["Aadhaar Card","Land Records","Bank Account","Cluster Formation Documents"],
        "apply": "Contact District Agriculture Officer. Apply via pgsindia.net.",
        "website": "https://pgsindia-ncof.gov.in",
        "start_date": "2015-16",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "National Food Security Mission",
        "keywords": ["national food security","nfsm","food grain production","wheat rice pulse"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Subsidized seeds, inputs, machinery, training to increase production of rice, wheat, pulses, coarse cereals.",
        "eligibility": "Farmers in identified districts. Priority to small/marginal farmers.",
        "documents": ["Aadhaar Card","Land Records","Bank Account"],
        "apply": "Contact Block or District Agriculture Officer.",
        "website": "https://nfsm.gov.in",
        "start_date": "2007-08",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "PM Matsya Sampada Yojana",
        "keywords": ["matsya sampada","fish farming","fisheries scheme","aquaculture","machli palan"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "40-60% subsidy (SC/ST/women), 25-40% (general) for fisheries development. Up to Rs. 3 lakh per unit.",
        "eligibility": "Fishers, fish farmers, workers, vendors, SHGs, cooperatives in fisheries sector.",
        "documents": ["Aadhaar Card","Bank Account","Land/Water Body Documents","Caste Certificate (if applicable)"],
        "apply": "Apply through State Fisheries Department or pmmsy.gov.in.",
        "website": "https://pmmsy.dof.gov.in",
        "start_date": "September 10, 2020",
        "end_date": "Ongoing (till 2024-25)",
        "helpline": "1800-425-1660"
    },
    {
        "name": "National Mission on Oilseeds and Oil Palm",
        "keywords": ["oilseeds mission","oil palm","nmoop","til sarson","mustard","groundnut"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Financial assistance for oilseed production, certified seeds, plant protection, oil palm cultivation.",
        "eligibility": "Farmers in identified districts growing oilseeds or oil palm.",
        "documents": ["Aadhaar Card","Land Records","Bank Account"],
        "apply": "Contact District Agriculture Office or State Agriculture Department.",
        "website": "https://nmoop.gov.in",
        "start_date": "2014-15",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "Kisan Credit Card Scheme",
        "keywords": ["kisan credit card","kcc","farm loan card","kisan loan","crop loan"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Short-term credit for crop production at 4% interest (7% - 3% subvention). Covers post-harvest, farm maintenance, allied activities.",
        "eligibility": "Farmers, sharecroppers, oral lessees, tenant farmers, SHG/JLG groups.",
        "documents": ["Aadhaar Card","Land Records","Photo","Bank Account","Passport-size photo"],
        "apply": "Apply at any bank branch (commercial banks, RRBs, cooperative banks).",
        "website": "https://www.nabard.org",
        "start_date": "1998-99",
        "end_date": "Ongoing",
        "helpline": "Contact nearest bank branch"
    },
    {
        "name": "Agriculture Infrastructure Fund",
        "keywords": ["agriculture infrastructure","aif","agri infra fund","farm storage","cold storage"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Medium-long term financing at 3% interest subvention. Credit guarantee up to Rs. 2 crore for post-harvest infrastructure.",
        "eligibility": "Farmers, FPOs, PACS, marketing cooperatives, SHGs, JLGs, agri-entrepreneurs, startups.",
        "documents": ["Aadhaar Card","Project Report","Bank Account","Business Registration"],
        "apply": "Apply at agriinfra.dac.gov.in or nearest bank.",
        "website": "https://agriinfra.dac.gov.in",
        "start_date": "August 8, 2020",
        "end_date": "Ongoing (till 2029)",
        "helpline": "1800-180-1551"
    },
    {
        "name": "e-NAM (National Agriculture Market)",
        "keywords": ["enam","e-nam","online mandi","national agriculture market","online sell crop"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Pan-India electronic trading platform. Better price discovery, reduced transaction costs, and wider market access.",
        "eligibility": "All farmers registered with local APMC mandi.",
        "documents": ["Aadhaar Card","Bank Account","Mandi Registration"],
        "apply": "Register at enam.gov.in or at nearest mandi.",
        "website": "https://enam.gov.in",
        "start_date": "April 14, 2016",
        "end_date": "Ongoing",
        "helpline": "1800-270-0224"
    },
    {
        "name": "Rashtriya Krishi Vikas Yojana",
        "keywords": ["rashtriya krishi vikas","rkvy","agriculture development grant"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Grants for agriculture development projects including infrastructure, new technologies, farmer training.",
        "eligibility": "State-implemented. Farmers and agricultural organizations as ultimate beneficiaries.",
        "documents": ["Aadhaar Card","Land Records","Project-specific documents"],
        "apply": "Contact State Agriculture Department or District Agriculture Office.",
        "website": "https://rkvy.nic.in",
        "start_date": "2007-08",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "National Bamboo Mission",
        "keywords": ["bamboo mission","bamboo farming","baans ki kheti"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Financial assistance for bamboo plantation, processing units, and market development. Subsidy for farmers.",
        "eligibility": "Farmers, entrepreneurs, SHGs in identified states.",
        "documents": ["Aadhaar Card","Land Records","Bank Account"],
        "apply": "Contact State Bamboo Mission or Forest Department.",
        "website": "https://nbm.nic.in",
        "start_date": "2006 (Revamped 2018)",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture/Forest Department"
    },
    {
        "name": "Mission Organic Value Chain Development",
        "keywords": ["organic value chain","movcdf","northeast organic","organic northeast"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Full supply chain support for organic farming in Northeastern states. Covers production, certification, and market linkage.",
        "eligibility": "Farmers in Northeastern states of India.",
        "documents": ["Aadhaar Card","Land Records","Bank Account"],
        "apply": "Contact State Agriculture Department in NE states.",
        "website": "https://movcdf.nic.in",
        "start_date": "2015-16",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "Blue Revolution Scheme",
        "keywords": ["blue revolution","neel kranti","fisheries development","fish production"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Integrated development of fisheries. Financial assistance for aquaculture, inland fisheries, marine fisheries.",
        "eligibility": "Fish farmers, fishers, entrepreneurs in fisheries sector.",
        "documents": ["Aadhaar Card","Bank Account","Land/Water body documents"],
        "apply": "Contact State Fisheries Department.",
        "website": "https://dahd.nic.in",
        "start_date": "2015-16",
        "end_date": "Subsumed in PM Matsya Sampada Yojana (2020)",
        "helpline": "Contact State Fisheries Department"
    },
    {
        "name": "National Beekeeping and Honey Mission",
        "keywords": ["beekeeping mission","honey mission","madhumakhi palan","nbhm"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Subsidy and support for bee colonies, hive boxes, equipment, training, and marketing for beekeepers.",
        "eligibility": "Beekeepers, farmers, SHGs, cooperatives.",
        "documents": ["Aadhaar Card","Bank Account","Land Records"],
        "apply": "Contact National Bee Board or District Horticulture Department.",
        "website": "https://nbb.gov.in",
        "start_date": "2020",
        "end_date": "Ongoing",
        "helpline": "Contact National Bee Board"
    },
    {
        "name": "Integrated Scheme for Agricultural Marketing",
        "keywords": ["isam","agricultural marketing","mandi upgrade","ware house"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Grants for construction of rural godowns, cold chains, and market infrastructure improvement.",
        "eligibility": "State governments, cooperatives, FPOs, farmers.",
        "documents": ["Depends on specific sub-scheme"],
        "apply": "Contact Department of Agriculture & Cooperation.",
        "website": "https://agmarknet.gov.in",
        "start_date": "2014-15",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Marketing Board"
    },
    {
        "name": "National Mission on Sustainable Agriculture",
        "keywords": ["sustainable agriculture","nmsa","climate smart","mausam ke anusar kheti"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Financial support for climate-adaptive practices, water-use efficiency, soil health management, diversification.",
        "eligibility": "Farmers in identified districts and agro-climatic zones.",
        "documents": ["Aadhaar Card","Land Records","Bank Account"],
        "apply": "Contact District Agriculture Office.",
        "website": "https://nmsa.dac.gov.in",
        "start_date": "2014-15",
        "end_date": "Ongoing",
        "helpline": "Contact State Agriculture Department"
    },
    {
        "name": "Dairy Entrepreneurship Development Scheme",
        "keywords": ["dairy scheme","milk farming","dood udyog","pashu palan","dairy entrepreneurship"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Capital subsidy 25% (33% for SC/ST) for small dairy units of 2-10 milch animals. Covers animal purchase, equipment, infrastructure.",
        "eligibility": "Farmers, individual entrepreneurs, SHGs, dairy cooperatives.",
        "documents": ["Aadhaar Card","Project Report","Bank Account","Land Documents","Caste Certificate (if applicable)"],
        "apply": "Apply through NABARD or nearest bank. Contact State Animal Husbandry Department.",
        "website": "https://dahd.nic.in",
        "start_date": "2010",
        "end_date": "Ongoing",
        "helpline": "Contact NABARD or State Dairy Development Board"
    },
    {
        "name": "PM KUSUM Scheme",
        "keywords": ["pm kusum","kusum yojana","solar pump","kisan solar","solar irrigation","solar bijli kisan"],
        "category": "Agriculture & Farmers Welfare",
        "benefit": "Solar pump installation with 60% subsidy (30% central + 30% state). Farmers can sell extra solar power to DISCOMs.",
        "eligibility": "Individual farmers, farmer groups, FPOs, water user associations, panchayats, cooperatives.",
        "documents": ["Aadhaar Card","Land Records","Bank Account","Electricity Bill (if applicable)"],
        "apply": "Apply through State Nodal Agency or mnre.gov.in.",
        "website": "https://mnre.gov.in/solar/schemes",
        "start_date": "February 2019",
        "end_date": "Ongoing (till 2026)",
        "helpline": "1800-180-3333"
    },

    # ── EDUCATION ─────────────────────────────────────────────────────────
    {
        "name": "Sarva Shiksha Abhiyan",
        "keywords": ["sarva shiksha","ssa","primary education","basic education"],
        "category": "Education",
        "benefit": "Free and compulsory elementary education age 6-14. Free textbooks, uniforms, mid-day meals.",
        "eligibility": "All children aged 6-14 years.",
        "documents": ["Birth Certificate","Aadhaar Card"],
        "apply": "Enroll children at nearest government school. Contact Block Education Officer.",
        "website": "https://samagra.education.gov.in",
        "start_date": "2001",
        "end_date": "Merged into Samagra Shiksha (2018)",
        "helpline": "1800-180-8004"
    },
    {
        "name": "Samagra Shiksha Abhiyan",
        "keywords": ["samagra shiksha","integrated school","school education"],
        "category": "Education",
        "benefit": "Integrated scheme pre-school to Class XII. Free textbooks, uniforms, ICT education, vocational training.",
        "eligibility": "All students from pre-primary to Class XII in government and aided schools.",
        "documents": ["Birth Certificate","Aadhaar Card","Previous Academic Records"],
        "apply": "Enroll at nearest government school. Contact District Education Officer.",
        "website": "https://samagra.education.gov.in",
        "start_date": "2018-19",
        "end_date": "Ongoing",
        "helpline": "1800-180-8004"
    },
    {
        "name": "PM Poshan (Mid-Day Meal Scheme)",
        "keywords": ["midday meal","pm poshan","school meal","poshan scheme","khana school"],
        "category": "Education",
        "benefit": "Free cooked hot meal every school day for government school students (Classes I-VIII). Nutritional support.",
        "eligibility": "Students studying in Classes I-VIII in government and government-aided schools.",
        "documents": ["School Enrollment Record"],
        "apply": "Automatically available to enrolled students.",
        "website": "https://pmposhan.education.gov.in",
        "start_date": "August 15, 1995",
        "end_date": "Ongoing",
        "helpline": "1800-180-8004"
    },
    {
        "name": "National Means-cum-Merit Scholarship",
        "keywords": ["nmmss","means merit scholarship","class 9 scholarship","merit scholarship","nms"],
        "category": "Education",
        "benefit": "Scholarship of Rs. 12,000/year (Rs. 1,000/month) for Class IX to XII students.",
        "eligibility": "Class VIII students from govt schools. Family income below Rs. 3.5 lakh/year. Must pass NMMS exam.",
        "documents": ["Aadhaar Card","Income Certificate","School Certificate","Bank Account","Caste Certificate (if applicable)"],
        "apply": "Apply through scholarships.gov.in. Appear for NMMS exam.",
        "website": "https://scholarships.gov.in",
        "start_date": "2008-09",
        "end_date": "Ongoing (Annual)",
        "helpline": "0120-6619540"
    },
    {
        "name": "INSPIRE Scholarship Scheme",
        "keywords": ["inspire scholarship","science scholarship","dst scholarship","inspire award"],
        "category": "Education",
        "benefit": "Scholarship of Rs. 80,000/year for BSc/BS/Int. MSc students in natural and basic sciences.",
        "eligibility": "Top 1% in Class XII board. Or top 10,000 in JEE/NEET/KVPY.",
        "documents": ["Class XII Marksheet","Aadhaar Card","Bank Account","College Enrollment Letter"],
        "apply": "Apply at online-inspire.gov.in within one year of enrollment.",
        "website": "https://online-inspire.gov.in",
        "start_date": "2008",
        "end_date": "Ongoing (Annual)",
        "helpline": "011-23386990"
    },
    {
        "name": "Begum Hazrat Mahal Scholarship",
        "keywords": ["begum hazrat mahal","minority girls scholarship","madrasa scholarship"],
        "category": "Education",
        "benefit": "Scholarship of Rs. 5,000 (Class IX-X) and Rs. 6,000 (Class XI-XII) for minority community girls.",
        "eligibility": "Girls from Muslim, Christian, Sikh, Buddhist, Jain, Zoroastrian (Parsi) communities. Class IX-XII. Marks above 50%. Income below Rs. 2 lakh/year.",
        "documents": ["Aadhaar Card","Income Certificate","Community Certificate","Marksheet","Bank Account"],
        "apply": "Apply through Maulana Azad Education Foundation (maef.nic.in).",
        "website": "https://maef.nic.in",
        "start_date": "2003-04",
        "end_date": "Ongoing",
        "helpline": "011-23583788"
    },
    {
        "name": "PM Research Fellowship",
        "keywords": ["pm research fellowship","pmrf","phd fellowship","research scholarship"],
        "category": "Education",
        "benefit": "Fellowship Rs. 70,000-80,000/month + Rs. 2 lakh research grant/year for PhD at IITs/IISc/NITs.",
        "eligibility": "Top B.Tech/M.Tech/BS/MS graduates from recognized institutes with excellent records.",
        "documents": ["Academic Certificates","Aadhaar Card","Bank Account","Recommendation Letters"],
        "apply": "Apply through pmrf.in during open application windows.",
        "website": "https://www.pmrf.in",
        "start_date": "2019",
        "end_date": "Ongoing (Biannual applications)",
        "helpline": "pmrf@iitm.ac.in"
    },
    {
        "name": "National Digital Library Mission",
        "keywords": ["national digital library","ndl","digital books","free ebooks","online library"],
        "category": "Education",
        "benefit": "Free access to millions of digital books, research papers, theses, audio/video lectures.",
        "eligibility": "Open to all students and learners.",
        "documents": ["Email ID for registration"],
        "apply": "Register at ndl.gov.in.",
        "website": "https://ndl.gov.in",
        "start_date": "2016",
        "end_date": "Ongoing",
        "helpline": "Contact IIT Kharagpur"
    },
    {
        "name": "SWAYAM Online Education",
        "keywords": ["swayam","online course","mooc","free course","swayam portal","free digital education"],
        "category": "Education",
        "benefit": "Free online courses from top teachers. Credit transfer facility. School to postgraduate level courses.",
        "eligibility": "Open to all. Anyone can register and learn.",
        "documents": ["Email ID","Aadhaar Card (for credit transfer)"],
        "apply": "Register at swayam.gov.in.",
        "website": "https://swayam.gov.in",
        "start_date": "July 9, 2017",
        "end_date": "Ongoing",
        "helpline": "swayam@nmeict.in"
    },
    {
        "name": "Vidyanjali Scheme",
        "keywords": ["vidyanjali","school volunteer","education volunteer","adopt school"],
        "category": "Education",
        "benefit": "Connect volunteers, professionals, and companies with government schools to enhance education quality through voluntary contributions.",
        "eligibility": "Any citizen, professional, or organization wishing to volunteer for schools.",
        "documents": ["Identity Proof","Registration on portal"],
        "apply": "Register at vidyanjali.education.gov.in.",
        "website": "https://vidyanjali.education.gov.in",
        "start_date": "2021",
        "end_date": "Ongoing",
        "helpline": "1800-180-8004"
    },
    {
        "name": "PM SHRI Schools Scheme",
        "keywords": ["pm shri","model school","school upgrade","pmshri","shri school"],
        "category": "Education",
        "benefit": "Upgrade of selected government schools with modern infrastructure, smart classrooms, labs, NEP implementation.",
        "eligibility": "Schools selected by government. Students enrolled automatically benefit.",
        "documents": ["School Enrollment Records"],
        "apply": "Schools selected by government. Enroll at designated PM SHRI school.",
        "website": "https://pmshrischools.education.gov.in",
        "start_date": "September 5, 2022",
        "end_date": "Ongoing (2022-27)",
        "helpline": "1800-180-8004"
    },
    {
        "name": "Kasturba Gandhi Balika Vidyalaya",
        "keywords": ["kasturba gandhi","kgbv","girls residential school","girls hostel school"],
        "category": "Education",
        "benefit": "Residential schools for girls from disadvantaged communities (SC, ST, OBC, minority, BPL). Free education, boarding, and lodging.",
        "eligibility": "Girls from SC, ST, OBC, minority, and BPL families. Especially school dropouts and out-of-school girls.",
        "documents": ["Birth Certificate","Aadhaar Card","Caste/BPL Certificate"],
        "apply": "Contact District Education Office or Block Resource Centre.",
        "website": "https://samagra.education.gov.in",
        "start_date": "2004",
        "end_date": "Ongoing",
        "helpline": "1800-180-8004"
    },
    {
        "name": "National Apprenticeship Promotion Scheme",
        "keywords": ["apprenticeship scheme","naps","apprentice training","on job training","learn earn"],
        "category": "Education",
        "benefit": "Stipend support: 25% of prescribed stipend shared by government (max Rs. 1,500/month). Industry-linked skill training.",
        "eligibility": "Indian nationals who have passed Class V or above. Aged 14+ years.",
        "documents": ["Aadhaar Card","Educational Certificate","Bank Account"],
        "apply": "Register at apprenticeshipindia.gov.in.",
        "website": "https://apprenticeshipindia.gov.in",
        "start_date": "2016",
        "end_date": "Ongoing",
        "helpline": "1800-425-1514"
    },
    {
        "name": "National Scheme of Incentive to Girls for Secondary Education",
        "keywords": ["nsigse","girl incentive secondary","class 8 girl scholarship","girls class 9"],
        "category": "Education",
        "benefit": "Fixed deposit of Rs. 3,000 for girls from SC/ST communities passing Class VIII, redeemable on reaching 18 years and passing Class X.",
        "eligibility": "Girls from SC/ST communities enrolled in Class IX (passed Class VIII from govt school). Must be unmarried below 16 years.",
        "documents": ["Birth Certificate","Class VIII Marksheet","Caste Certificate","Aadhaar Card","Bank Account"],
        "apply": "Apply through school principal. Form at scholarships.gov.in.",
        "website": "https://scholarships.gov.in",
        "start_date": "2008-09",
        "end_date": "Ongoing",
        "helpline": "0120-6619540"
    },
    {
        "name": "Unnat Bharat Abhiyan",
        "keywords": ["unnat bharat","village adoption institute","rural development university","higher education village"],
        "category": "Education",
        "benefit": "Higher education institutions adopt villages to provide technical knowledge for rural development and community upliftment.",
        "eligibility": "Rural communities. Institutions participate voluntarily.",
        "documents": ["Village Gram Sabha resolution"],
        "apply": "Contact nearest participating higher education institution.",
        "website": "https://unnatbharatabhiyan.gov.in",
        "start_date": "November 11, 2014",
        "end_date": "Ongoing",
        "helpline": "unnatbharat@iitd.ac.in"
    },

    # ── HEALTH ───────────────────────────────────────────────────────────
    {
        "name": "Ayushman Bharat – PM Jan Arogya Yojana",
        "keywords": ["ayushman bharat","pmjay","health insurance","5 lakh insurance","ayushman card","health cover","free hospital"],
        "category": "Health",
        "benefit": "Health insurance of Rs. 5 lakh/family/year for secondary and tertiary hospitalization. Cashless treatment at empanelled hospitals.",
        "eligibility": "Families listed in SECC 2011 database (~10 crore families). Deprived rural and occupational urban.",
        "documents": ["Aadhaar Card","Ration Card","PM-JAY eligibility letter"],
        "apply": "Check eligibility at pmjay.gov.in. Visit empanelled hospital or CSC for Ayushman card.",
        "website": "https://pmjay.gov.in",
        "start_date": "September 23, 2018",
        "end_date": "Ongoing",
        "helpline": "14555 / 1800-111-565 (Toll Free)"
    },
    {
        "name": "National Health Mission",
        "keywords": ["national health mission","nhm","asha worker","health center","primary health","swasthya mission"],
        "category": "Health",
        "benefit": "Free medicines, diagnostics, treatment at government health facilities. ASHA and ANM workers for doorstep services.",
        "eligibility": "All citizens. Priority to rural, poor, vulnerable populations.",
        "documents": ["Aadhaar Card or any ID proof"],
        "apply": "Visit nearest PHC, CHC, government hospital, or call ASHA worker.",
        "website": "https://nhm.gov.in",
        "start_date": "2005",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "Mission Indradhanush",
        "keywords": ["mission indradhanush","vaccination","immunization","vaccine children","tikakaran"],
        "category": "Health",
        "benefit": "Free vaccination for children under 2 years and pregnant women against 12 preventable diseases.",
        "eligibility": "All children under 2 years and pregnant women.",
        "documents": ["Mother and Child Protection Card","Aadhaar Card (optional)"],
        "apply": "Visit Anganwadi center, PHC, or government hospital during vaccination drives.",
        "website": "https://nhm.gov.in",
        "start_date": "December 25, 2014",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "Janani Suraksha Yojana",
        "keywords": ["janani suraksha","jsy","delivery benefit","pregnancy cash","maternity yojana","prasav"],
        "category": "Health",
        "benefit": "Cash assistance: Rs. 1,400 (rural) and Rs. 1,000 (urban) for institutional delivery in LPS states.",
        "eligibility": "All pregnant women delivering in government health facilities. No age/parity limit in LPS states.",
        "documents": ["Aadhaar Card","Bank Account","ANC Card","JSY Card from ASHA"],
        "apply": "Register at nearest Anganwadi or PHC. Contact ASHA worker.",
        "website": "https://nhm.gov.in",
        "start_date": "April 12, 2005",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "Pradhan Mantri Matru Vandana Yojana",
        "keywords": ["matru vandana","pmmvy","maternity benefit","pregnancy benefit","maternity cash"],
        "category": "Health",
        "benefit": "Maternity benefit of Rs. 5,000 in 3 installments for first live birth.",
        "eligibility": "Pregnant and lactating women aged 19+ for first live birth. Excludes government employees.",
        "documents": ["Aadhaar Card","Bank Account","MCP Card","Age Proof"],
        "apply": "Register at Anganwadi Centre. Claim in 3 installments at pmmvy.wcd.gov.in.",
        "website": "https://pmmvy.wcd.gov.in",
        "start_date": "January 1, 2017",
        "end_date": "Ongoing",
        "helpline": "7998799804"
    },
    {
        "name": "Jan Aushadhi Yojana",
        "keywords": ["jan aushadhi","generic medicines","cheap medicine","pm jan aushadhi","medicine store","sasti dawa"],
        "category": "Health",
        "benefit": "Quality generic medicines at 50-90% lower price than branded medicines. 1,800+ medicines, 300+ surgical items.",
        "eligibility": "Open to all. Entrepreneurs can also open Jan Aushadhi Kendra.",
        "documents": ["Doctor's Prescription","Aadhaar Card"],
        "apply": "Visit nearest PMBJK (Pradhan Mantri Bhartiya Janaushadhi Kendra). Locate at janaushadhi.gov.in.",
        "website": "https://janaushadhi.gov.in",
        "start_date": "2008 (revamped 2015)",
        "end_date": "Ongoing",
        "helpline": "1800-111-255 (Toll Free)"
    },
    {
        "name": "Rashtriya Bal Swasthya Karyakram",
        "keywords": ["rbsk","child health screening","bal swasthya","school health program","4D child"],
        "category": "Health",
        "benefit": "Free health screening of children (0-18) for 4Ds: defects at birth, diseases, deficiencies, developmental delays.",
        "eligibility": "All children from birth to 18 years in government schools and Anganwadis.",
        "documents": ["Birth Certificate","Aadhaar Card"],
        "apply": "Mobile health teams visit schools and Anganwadis. No application needed.",
        "website": "https://nhm.gov.in/rbsk",
        "start_date": "February 2013",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "Pradhan Mantri Swasthya Suraksha Yojana",
        "keywords": ["swasthya suraksha","aiims new","new aiims","medical college","pmssy"],
        "category": "Health",
        "benefit": "Establishment of new AIIMS and upgradation of existing government medical colleges to improve tertiary healthcare availability.",
        "eligibility": "All citizens benefit through improved healthcare infrastructure.",
        "documents": ["N/A – Infrastructure scheme"],
        "apply": "Citizens benefit automatically from improved government hospitals.",
        "website": "https://mohfw.gov.in",
        "start_date": "2003",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "National TB Elimination Programme",
        "keywords": ["tb elimination","nikshay","tuberculosis","tb treatment free","ntep"],
        "category": "Health",
        "benefit": "Free diagnosis, treatment, and Nikshay Poshan Yojana (Rs. 500/month nutritional support) for TB patients.",
        "eligibility": "All TB patients in India.",
        "documents": ["Aadhaar Card","Bank Account","TB diagnosis documents"],
        "apply": "Visit nearest DOTS center or government hospital. Register on Nikshay portal.",
        "website": "https://nikshay.in",
        "start_date": "Revamped 2017 (Elimination target 2025)",
        "end_date": "Ongoing",
        "helpline": "1800-11-6666"
    },
    {
        "name": "Pradhan Mantri Surakshit Matritva Abhiyan",
        "keywords": ["surakshit matritva","antenatal care","pregnancy check","pmssa","9th of every month check"],
        "category": "Health",
        "benefit": "Free comprehensive antenatal checkup on 9th of every month at government health facilities.",
        "eligibility": "All pregnant women, especially 2nd and 3rd trimester.",
        "documents": ["Aadhaar Card","MCP Card"],
        "apply": "Visit nearest government health facility on 9th of every month.",
        "website": "https://pmsma.nhp.gov.in",
        "start_date": "June 9, 2016",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "Poshan Abhiyaan",
        "keywords": ["poshan abhiyaan","nutrition mission","malnutrition","stunting","wasting children"],
        "category": "Health",
        "benefit": "Comprehensive nutrition interventions targeting children under 6, pregnant women, and lactating mothers to reduce malnutrition.",
        "eligibility": "Children 0-6 years, pregnant women, lactating mothers.",
        "documents": ["Aadhaar Card","Anganwadi registration"],
        "apply": "Register at nearest Anganwadi Centre.",
        "website": "https://poshanabhiyaan.gov.in",
        "start_date": "March 8, 2018",
        "end_date": "Ongoing",
        "helpline": "1800-180-4040"
    },
    {
        "name": "Ayushman Bharat Digital Mission",
        "keywords": ["ayushman digital","abdm","health id","abha id","digital health","health card"],
        "category": "Health",
        "benefit": "Unique ABHA (Ayushman Bharat Health Account) ID. Digital health records linked to health services.",
        "eligibility": "All Indian citizens.",
        "documents": ["Aadhaar Card or Mobile Number"],
        "apply": "Create ABHA ID at healthid.ndhm.gov.in or via ABHA app.",
        "website": "https://abdm.gov.in",
        "start_date": "September 27, 2021",
        "end_date": "Ongoing",
        "helpline": "1800-11-4477 / 14477"
    },
    {
        "name": "Rashtriya Arogya Nidhi",
        "keywords": ["rashtriya arogya nidhi","ran","serious illness help","bpl medical help","costly treatment"],
        "category": "Health",
        "benefit": "One-time financial assistance up to Rs. 15 lakh to BPL patients suffering from serious/life-threatening diseases.",
        "eligibility": "BPL patients needing organ transplants or treatment for serious diseases like cancer, heart disease.",
        "documents": ["Aadhaar Card","BPL Certificate","Medical Certificate","Bank Account"],
        "apply": "Apply through Medical Superintendent of government hospital or mohfw.gov.in.",
        "website": "https://mohfw.gov.in",
        "start_date": "1997",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },
    {
        "name": "National Mental Health Programme",
        "keywords": ["mental health","nmhp","depression help","psychiatrist free","manasik swasthya"],
        "category": "Health",
        "benefit": "Free mental health services at district and community level. Trained mental health professionals and awareness programs.",
        "eligibility": "All citizens, especially those with mental illness.",
        "documents": ["Aadhaar Card or ID"],
        "apply": "Visit District Mental Health Programme (DMHP) clinic or government hospital psychiatry OPD.",
        "website": "https://nhm.gov.in/nmhp",
        "start_date": "1982 (revamped regularly)",
        "end_date": "Ongoing",
        "helpline": "iCall: 9152987821 / Vandrevala Foundation: 1860-2662-345"
    },
    {
        "name": "Free Drugs Service Initiative",
        "keywords": ["free drugs service","free medicine government","sarkari dawai free","govt free medicine"],
        "category": "Health",
        "benefit": "Free essential medicines at government health facilities for all outpatients and inpatients.",
        "eligibility": "All patients visiting government hospitals and health centers.",
        "documents": ["Doctor's prescription at government hospital"],
        "apply": "Visit government hospital or PHC and collect prescribed medicines from the drug dispensing unit.",
        "website": "https://nhm.gov.in",
        "start_date": "2012",
        "end_date": "Ongoing",
        "helpline": "1800-180-1104"
    },

    # ── WOMEN & CHILD WELFARE ─────────────────────────────────────────────
    {
        "name": "Beti Bachao Beti Padhao",
        "keywords": ["beti bachao","bbbp","save girl child","girl education","beti padhao"],
        "category": "Women & Child Welfare",
        "benefit": "Programs for girl child survival, protection, and education. Awareness campaigns and enforcement against sex determination.",
        "eligibility": "Focus on girl child and families. Multi-sector implementation.",
        "documents": ["Depends on specific sub-scheme"],
        "apply": "Contact District Women and Child Development Office or Anganwadi.",
        "website": "https://wcd.nic.in/bbbp-schemes",
        "start_date": "January 22, 2015",
        "end_date": "Ongoing",
        "helpline": "181 (Women Helpline)"
    },
    {
        "name": "Sukanya Samriddhi Yojana",
        "keywords": ["sukanya samriddhi","girl savings","ssy","beti savings","beti ki padhai savings"],
        "category": "Women & Child Welfare",
        "benefit": "High-interest savings (~8.2% p.a.) for girl child. Tax benefits under 80C. Maturity for education/marriage.",
        "eligibility": "Girl child below 10 years. One account per girl, maximum 2 per family.",
        "documents": ["Girl's Birth Certificate","Parent/Guardian Aadhaar","Parent/Guardian PAN","Address Proof"],
        "apply": "Open account at nearest post office or authorized bank.",
        "website": "https://www.indiapost.gov.in",
        "start_date": "December 2, 2014",
        "end_date": "Ongoing",
        "helpline": "1800-180-5232"
    },
    {
        "name": "Mahila Shakti Kendra Scheme",
        "keywords": ["mahila shakti kendra","women empowerment centre","village women programme"],
        "category": "Women & Child Welfare",
        "benefit": "Community engagement through student volunteers to empower rural women with awareness and access to government schemes.",
        "eligibility": "Rural women in targeted districts.",
        "documents": ["Aadhaar Card"],
        "apply": "Contact Anganwadi or District Women and Child Development office.",
        "website": "https://wcd.nic.in",
        "start_date": "2017-18",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "One Stop Centre Scheme",
        "keywords": ["one stop centre","sakhi centre","violence against women","domestic violence help"],
        "category": "Women & Child Welfare",
        "benefit": "Integrated support: police assistance, medical aid, legal aid, psychosocial counseling, temporary shelter for women affected by violence.",
        "eligibility": "All women above 18 affected by violence, regardless of caste/religion.",
        "documents": ["Any identity proof"],
        "apply": "Visit nearest One Stop Centre (Sakhi Centre) or call 181.",
        "website": "https://wcd.nic.in/schemes/one-stop-centre-scheme",
        "start_date": "April 1, 2015",
        "end_date": "Ongoing",
        "helpline": "181 (Toll Free Women Helpline)"
    },
    {
        "name": "Ujjawala Scheme (Anti-Trafficking)",
        "keywords": ["ujjawala scheme","human trafficking","rehabilitation victims","anti trafficking"],
        "category": "Women & Child Welfare",
        "benefit": "Prevention, rescue, rehabilitation, reintegration of trafficking victims. Shelter homes, counseling, vocational training.",
        "eligibility": "Women and child victims of trafficking. NGOs implementing rehabilitation programs.",
        "documents": ["Identity Proof","Rescue Documents"],
        "apply": "Contact District Women and Child Development or State Anti-Trafficking Cell.",
        "website": "https://wcd.nic.in",
        "start_date": "2007-08",
        "end_date": "Ongoing",
        "helpline": "1098 (Childline) / 181"
    },
    {
        "name": "Working Women Hostel Scheme",
        "keywords": ["working women hostel","ladies hostel","women accommodation","career women hostel"],
        "category": "Women & Child Welfare",
        "benefit": "Safe, affordable hostel accommodation for working women. Subsidy for construction/expansion of hostels.",
        "eligibility": "Working women with income up to Rs. 50,000/month (Rs. 60,000 for metro cities). Priority to single women, widows, divorced.",
        "documents": ["Aadhaar Card","Employment Certificate","Income Proof"],
        "apply": "Apply at nearest approved Working Women Hostel or wcd.nic.in.",
        "website": "https://wcd.nic.in",
        "start_date": "1972 (Revised)",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "Swadhar Greh Scheme",
        "keywords": ["swadhar greh","destitute women","women in distress","women shelter home"],
        "category": "Women & Child Welfare",
        "benefit": "Temporary shelter, food, clothing, counseling, legal aid, medical care for women in distress.",
        "eligibility": "Women in distress: survivors of violence, trafficking, abandoned, destitute, mentally ill. No home or family support.",
        "documents": ["Any available ID"],
        "apply": "Contact District Women and Child Development Office.",
        "website": "https://wcd.nic.in",
        "start_date": "2002 (Revised 2015)",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "Pradhan Mantri Ujjwala Yojana",
        "keywords": ["ujjwala yojana","pmuy","lpg connection","gas connection","free gas","rasoi gas"],
        "category": "Women & Child Welfare",
        "benefit": "Free LPG connection + first refill + stove for BPL families. Rs. 1,600 financial assistance per connection.",
        "eligibility": "Adult women from BPL households (SECC list). Must not already have LPG connection.",
        "documents": ["Aadhaar Card","Ration Card / BPL Certificate","Bank Account","Address Proof"],
        "apply": "Apply at nearest LPG distributor or mylpg.in or pmuy.gov.in.",
        "website": "https://pmuy.gov.in",
        "start_date": "May 1, 2016",
        "end_date": "Ongoing (Ujjwala 2.0 - 2021)",
        "helpline": "1906 (LPG Emergency) / 1800-233-3555"
    },
    {
        "name": "National Creche Scheme",
        "keywords": ["national creche","daycare scheme","child daycare working mother","creche"],
        "category": "Women & Child Welfare",
        "benefit": "Affordable daycare for children aged 6 months to 6 years of working mothers. Nutrition, health care, and pre-school education.",
        "eligibility": "Children of working mothers, especially BPL/daily wage earners.",
        "documents": ["Birth Certificate","Aadhaar Card","Mother's Work Certificate"],
        "apply": "Contact District Women and Child Development Office.",
        "website": "https://wcd.nic.in",
        "start_date": "1975 (Revised 2017)",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "Balika Samriddhi Yojana",
        "keywords": ["balika samriddhi","girl scholarship village","bpl girl scholarship"],
        "category": "Women & Child Welfare",
        "benefit": "Post-birth grant of Rs. 500 for BPL families. Annual scholarships from Class I to X for girls.",
        "eligibility": "Girl child born to BPL families on or after August 15, 1997.",
        "documents": ["Birth Certificate","BPL Certificate","Bank Account","Aadhaar Card"],
        "apply": "Contact nearest Anganwadi Centre or Block Development Office.",
        "website": "https://wcd.nic.in",
        "start_date": "August 15, 1997",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "Subhadra Yojana",
        "keywords": ["subhadra yojana","odisha women scheme","subhadra cash transfer"],
        "category": "Women & Child Welfare",
        "benefit": "Rs. 10,000/year (Rs. 50,000 over 5 years) cash benefit to women in Odisha on their birthday.",
        "eligibility": "Women aged 21-60 years in Odisha. BPL and non-APL families excluding income tax payers.",
        "documents": ["Aadhaar Card","Bank Account","Age Proof"],
        "apply": "Apply at Subhadra portal or nearest Mo Seva Kendra in Odisha.",
        "website": "https://subhadra.odisha.gov.in",
        "start_date": "September 17, 2024",
        "end_date": "Ongoing (Odisha State Scheme)",
        "helpline": "14678"
    },
    {
        "name": "Mahila E-Haat",
        "keywords": ["mahila e-haat","women online market","women sell online","women entrepreneur platform"],
        "category": "Women & Child Welfare",
        "benefit": "Online marketing platform for women entrepreneurs and SHGs to showcase and sell products directly to buyers.",
        "eligibility": "Women entrepreneurs, SHGs, NGOs.",
        "documents": ["Aadhaar Card","Business Registration","Product Photos"],
        "apply": "Register at mahilaehaat.gov.in.",
        "website": "https://mahilaehaat.gov.in",
        "start_date": "March 7, 2016",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "STEP Scheme (Support to Training and Employment Programme)",
        "keywords": ["step scheme","women skill training","women employment scheme"],
        "category": "Women & Child Welfare",
        "benefit": "Skill training and employment to marginalised women in traditional sectors like agriculture, textiles, handicrafts.",
        "eligibility": "Women above 16 years, especially marginalized and BPL women.",
        "documents": ["Aadhaar Card","Income Certificate"],
        "apply": "Apply through implementing NGOs or contact WCD Ministry.",
        "website": "https://wcd.nic.in",
        "start_date": "1986-87",
        "end_date": "Ongoing",
        "helpline": "181"
    },
    {
        "name": "Scheme for Adolescent Girls",
        "keywords": ["scheme adolescent girls","sag","kishori","kishor balika","teen girl scheme"],
        "category": "Women & Child Welfare",
        "benefit": "Non-formal education, life skills, nutrition, health guidance for out-of-school adolescent girls aged 11-14.",
        "eligibility": "Out-of-school girls aged 11-14 years from Anganwadi beneficiary families.",
        "documents": ["Aadhaar Card","School dropout certificate"],
        "apply": "Register at nearest Anganwadi Centre.",
        "website": "https://wcd.nic.in",
        "start_date": "2010-11",
        "end_date": "Ongoing",
        "helpline": "181"
    },

    # ── EMPLOYMENT & SKILL DEVELOPMENT ───────────────────────────────────
    {
        "name": "Skill India Mission",
        "keywords": ["skill india","skilling","skills training","skill mission","hunar se rozgar"],
        "category": "Employment & Skill Development",
        "benefit": "Umbrella mission for skill training, industry certifications, and placement assistance across multiple sectors.",
        "eligibility": "Youth aged 15+ years. Sub-schemes have specific criteria.",
        "documents": ["Aadhaar Card","Educational Certificate","Bank Account"],
        "apply": "Register at skillindia.gov.in or nearest Skill Development Center.",
        "website": "https://www.skillindia.gov.in",
        "start_date": "July 15, 2015",
        "end_date": "Ongoing",
        "helpline": "18001239626 (Toll Free)"
    },
    {
        "name": "PM Kaushal Vikas Yojana",
        "keywords": ["pmkvy","kaushal vikas","skill training free","vocational training certificate"],
        "category": "Employment & Skill Development",
        "benefit": "Free short-term skill training (150-300 hours). Certification and monetary reward Rs. 500-10,000.",
        "eligibility": "Indian citizens above 18 years. School/college dropouts or those seeking new skills.",
        "documents": ["Aadhaar Card","Bank Account","Educational Certificate"],
        "apply": "Register at pmkvyofficial.org or nearest PMKVY Training Centre.",
        "website": "https://www.pmkvyofficial.org",
        "start_date": "2015 (PMKVY 4.0 - 2022)",
        "end_date": "Ongoing (PMKVY 4.0 till 2026)",
        "helpline": "18001239626"
    },
    {
        "name": "MGNREGA",
        "keywords": ["mgnrega","nrega","mahatma gandhi rojgar","100 days work","job card","guaranteed employment"],
        "category": "Employment & Skill Development",
        "benefit": "100 days guaranteed unskilled manual work per year to rural households at minimum wages.",
        "eligibility": "Any rural household whose adult members volunteer to do unskilled manual work.",
        "documents": ["Job Card","Aadhaar Card","Bank/Post Office Account"],
        "apply": "Apply at Gram Panchayat for Job Card. Request work at Gram Panchayat.",
        "website": "https://nregs.nic.in",
        "start_date": "February 2, 2006",
        "end_date": "Ongoing (Permanent Act)",
        "helpline": "1800-345-22-44 (Toll Free)"
    },
    {
        "name": "Deen Dayal Upadhyaya Grameen Kaushalya Yojana",
        "keywords": ["ddu gky","ddugky","rural skill training","village youth training","grameen kaushal"],
        "category": "Employment & Skill Development",
        "benefit": "Free skill training and placement for rural youth from poor families. Post-placement support. Monthly stipend.",
        "eligibility": "Rural youth 15-35 years from BPL families. SC/ST and women up to 45 years.",
        "documents": ["Aadhaar Card","BPL/Income Certificate","Educational Certificate","Bank Account"],
        "apply": "Apply at nearest Project Implementing Agency or ddugky.gov.in.",
        "website": "https://ddugky.gov.in",
        "start_date": "September 25, 2014",
        "end_date": "Ongoing",
        "helpline": "1800-180-6127"
    },
    {
        "name": "Garib Kalyan Rojgar Abhiyaan",
        "keywords": ["garib kalyan rojgar","migrant worker scheme","gkra","return migrant employment"],
        "category": "Employment & Skill Development",
        "benefit": "Employment to returned migrant workers during COVID. Public works in villages. Infrastructure and livelihood creation.",
        "eligibility": "Returned migrant workers in 116 identified districts across 6 states.",
        "documents": ["Aadhaar Card","MGNREGA Job Card"],
        "apply": "Contact Gram Panchayat or District Collector.",
        "website": "https://gkra.nic.in",
        "start_date": "June 20, 2020",
        "end_date": "Concluded (125-day program)",
        "helpline": "Contact District Collector Office"
    },
    {
        "name": "Prime Minister Employment Generation Programme",
        "keywords": ["pmegp","self employment","business loan","micro enterprise","rozgar programme"],
        "category": "Employment & Skill Development",
        "benefit": "Margin money subsidy 15-35% for non-farm micro enterprises. Project up to Rs. 50 lakh manufacturing, Rs. 20 lakh services.",
        "eligibility": "Any individual above 18. Above Rs. 10 lakh projects require VIII pass. SHGs, trusts also eligible.",
        "documents": ["Aadhaar Card","Project Report","Education Certificate","Bank Account","Caste Certificate"],
        "apply": "Apply online at kviconline.gov.in/pmegpeportal. Contact nearest KVIC/KVIB.",
        "website": "https://www.kviconline.gov.in/pmegpeportal",
        "start_date": "August 15, 2008",
        "end_date": "Ongoing",
        "helpline": "1800-180-6763"
    },
    {
        "name": "National Career Service",
        "keywords": ["national career service","ncs","job portal","government job search","rozgar portal"],
        "category": "Employment & Skill Development",
        "benefit": "Free online job portal connecting job seekers and employers. Career counseling, skill courses, job fairs.",
        "eligibility": "All job seekers and employers.",
        "documents": ["Aadhaar Card","Educational Certificate"],
        "apply": "Register at ncs.gov.in.",
        "website": "https://www.ncs.gov.in",
        "start_date": "July 20, 2015",
        "end_date": "Ongoing",
        "helpline": "1800-425-1514"
    },
    {
        "name": "PM Vishwakarma Yojana",
        "keywords": ["pm vishwakarma","vishwakarma yojana","artisan scheme","karigar yojana","craftsman support"],
        "category": "Employment & Skill Development",
        "benefit": "Rs. 15,000 toolkit incentive, skill training with stipend, collateral-free loan up to Rs. 3 lakh at 5% interest.",
        "eligibility": "Artisans in 18 traditional trades aged 18+. Not enrolled in similar government schemes.",
        "documents": ["Aadhaar Card","Bank Account","Mobile (linked to Aadhaar)"],
        "apply": "Register at pmvishwakarma.gov.in or CSC.",
        "website": "https://pmvishwakarma.gov.in",
        "start_date": "September 17, 2023",
        "end_date": "Ongoing (2023-28)",
        "helpline": "18002677777"
    },
    {
        "name": "PM Internship Scheme",
        "keywords": ["pm internship","internship scheme","corporate internship youth","500 rupee internship"],
        "category": "Employment & Skill Development",
        "benefit": "12-month internship in top 500 companies. Rs. 5,000/month stipend (Rs. 4,500 DBT + Rs. 500 from company). One-time Rs. 6,000 assistance.",
        "eligibility": "Youth aged 21-24 years not in full-time employment or education. Not IIT/IIM/NLU/IISER graduates.",
        "documents": ["Aadhaar Card","Bank Account","Educational Certificate","Mobile Number"],
        "apply": "Apply at pminternship.mca.gov.in.",
        "website": "https://pminternship.mca.gov.in",
        "start_date": "October 2024",
        "end_date": "Ongoing",
        "helpline": "Contact Ministry of Corporate Affairs"
    },
    {
        "name": "National Livelihood Mission (DAY-NRLM)",
        "keywords": ["national livelihood","nrlm","ajeevika","shg loan","self help group","aajeevika"],
        "category": "Employment & Skill Development",
        "benefit": "Subsidized bank loans at 7% (3% for timely repayment) for SHGs. Skill training, capacity building, market linkage.",
        "eligibility": "Rural BPL households, especially women forming Self Help Groups.",
        "documents": ["Aadhaar Card","Bank Account","SHG Formation Documents"],
        "apply": "Join or form SHG at Gram Panchayat. Contact Block Mission Management Unit.",
        "website": "https://aajeevika.gov.in",
        "start_date": "2011",
        "end_date": "Ongoing",
        "helpline": "1800-180-5999"
    },
    {
        "name": "e-Shram Portal",
        "keywords": ["e-shram","e shram card","unorganized worker","labour card","majdoor card"],
        "category": "Employment & Skill Development",
        "benefit": "Registration and database of unorganized workers. Rs. 2 lakh accident insurance (PMSBY). Priority for social security schemes.",
        "eligibility": "Unorganized workers aged 16-59 years not covered under EPFO/ESIC.",
        "documents": ["Aadhaar Card","Bank Account","Mobile Number (linked to Aadhaar)"],
        "apply": "Register at eshram.gov.in or nearest CSC.",
        "website": "https://eshram.gov.in",
        "start_date": "August 26, 2021",
        "end_date": "Ongoing",
        "helpline": "14434 (Toll Free)"
    },
    {
        "name": "Start-Up India",
        "keywords": ["startup india","startup scheme","new business","entrepreneur scheme","startup recognition"],
        "category": "Employment & Skill Development",
        "benefit": "Tax exemption for 3 years, patent assistance, fund of funds Rs. 10,000 crore, faster compliance, easier exit.",
        "eligibility": "Companies incorporated as Pvt Ltd / LLP / Partnership. Innovation-driven. Turnover < Rs. 100 crore, age < 10 years.",
        "documents": ["Incorporation Certificate","Aadhaar Card of founders","Business Description","Recommendation Letter"],
        "apply": "Register at startupindia.gov.in for DPIIT recognition.",
        "website": "https://www.startupindia.gov.in",
        "start_date": "January 16, 2016",
        "end_date": "Ongoing",
        "helpline": "1800-115-565"
    },
    {
        "name": "Stand-Up India",
        "keywords": ["stand up india","sc st loan","women business loan","greenfield enterprise"],
        "category": "Employment & Skill Development",
        "benefit": "Bank loans Rs. 10 lakh to Rs. 1 crore to SC/ST and women entrepreneurs for greenfield enterprises.",
        "eligibility": "SC/ST borrowers and women above 18 years. Non-individual enterprises: 51% SC/ST or women-owned.",
        "documents": ["Aadhaar Card","Business Plan","Caste Certificate (SC/ST)","Bank Account"],
        "apply": "Apply at standupmitra.in or nearest bank branch.",
        "website": "https://www.standupmitra.in",
        "start_date": "April 5, 2016",
        "end_date": "Ongoing (extended to 2025)",
        "helpline": "1800-180-1111"
    },
    {
        "name": "Digital India Programme",
        "keywords": ["digital india","digital literacy","internet village","e-governance","csc center"],
        "category": "Employment & Skill Development",
        "benefit": "Digital infrastructure, digital services, digital literacy. Common Service Centres (CSC) in every village.",
        "eligibility": "All Indian citizens.",
        "documents": ["Aadhaar Card for digital services"],
        "apply": "Access digital services at csc.gov.in or digitalindia.gov.in.",
        "website": "https://digitalindia.gov.in",
        "start_date": "July 1, 2015",
        "end_date": "Ongoing",
        "helpline": "1800-111-555"
    },
    {
        "name": "Atal Innovation Mission",
        "keywords": ["atal innovation","aim","tinkering lab","atal tinkering","incubation startup"],
        "category": "Employment & Skill Development",
        "benefit": "Atal Tinkering Labs (ATL) in schools, Atal Incubation Centers (AIC), grants for innovation startups.",
        "eligibility": "Schools for ATL. Startups and entrepreneurs for incubation.",
        "documents": ["School Registration","Startup Registration","Project Proposal"],
        "apply": "Apply at aim.gov.in.",
        "website": "https://aim.gov.in",
        "start_date": "2016",
        "end_date": "Ongoing",
        "helpline": "aim@niti.gov.in"
    },

    # ── FINANCIAL INCLUSION & INSURANCE ──────────────────────────────────
    {
        "name": "Pradhan Mantri Jan Dhan Yojana",
        "keywords": ["jan dhan","pmjdy","zero balance account","bank account free","jan dhan yojana"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Zero balance bank account + RuPay card + Rs. 2 lakh accident insurance + Rs. 30,000 life insurance + overdraft up to Rs. 10,000.",
        "eligibility": "Any Indian citizen above 10 years without a bank account.",
        "documents": ["Aadhaar Card OR Voter ID/Passport/Driving License + Photo"],
        "apply": "Visit any bank branch and fill PMJDY account opening form.",
        "website": "https://pmjdy.gov.in",
        "start_date": "August 28, 2014",
        "end_date": "Ongoing",
        "helpline": "1800-110-001"
    },
    {
        "name": "Pradhan Mantri Mudra Yojana",
        "keywords": ["mudra yojana","mudra loan","small business loan","shishu tarun kishore","pmmy"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Collateral-free loans: Shishu (up to Rs. 50K), Kishore (Rs. 50K-5L), Tarun (Rs. 5L-10L), Tarun Plus (up to Rs. 20L).",
        "eligibility": "Non-farm income-generating micro enterprises. Individuals, proprietorships, partnerships, companies.",
        "documents": ["Aadhaar Card","Business Plan","Address Proof","Bank Account","Educational Certificate"],
        "apply": "Apply at any bank, MFI, NBFC or mudra.org.in.",
        "website": "https://www.mudra.org.in",
        "start_date": "April 8, 2015",
        "end_date": "Ongoing",
        "helpline": "1800-180-1111 / 1800-11-0001"
    },
    {
        "name": "Atal Pension Yojana",
        "keywords": ["atal pension","apy","pension scheme","old age savings","nps lite","60 sal pension"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Guaranteed pension Rs. 1,000-5,000/month from age 60 based on contribution and age of joining.",
        "eligibility": "Indian citizens aged 18-40 years with savings bank account. Unorganized sector workers.",
        "documents": ["Aadhaar Card","Bank Account (savings)","Mobile Number"],
        "apply": "Apply at bank branch or net banking/post offices.",
        "website": "https://npscra.nsdl.co.in",
        "start_date": "June 1, 2015",
        "end_date": "Ongoing",
        "helpline": "1800-110-069"
    },
    {
        "name": "Pradhan Mantri Jeevan Jyoti Bima Yojana",
        "keywords": ["jeevan jyoti","pmjjby","life insurance","2 lakh life insurance","death benefit"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Life insurance of Rs. 2 lakh on death for any reason. Annual premium just Rs. 436.",
        "eligibility": "Bank account holders aged 18-50 years.",
        "documents": ["Bank Account","Aadhaar Card"],
        "apply": "Apply at bank branch or net banking. Enroll before May 31 each year.",
        "website": "https://financialservices.gov.in",
        "start_date": "June 1, 2015",
        "end_date": "Ongoing (Annual renewal)",
        "helpline": "Contact your bank branch"
    },
    {
        "name": "Pradhan Mantri Suraksha Bima Yojana",
        "keywords": ["suraksha bima","pmsby","accident insurance","2 lakh accident","durghatna bima"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Accidental death/full disability cover Rs. 2 lakh, partial disability Rs. 1 lakh. Annual premium only Rs. 20.",
        "eligibility": "Bank account holders aged 18-70 years.",
        "documents": ["Bank Account","Aadhaar Card"],
        "apply": "Apply at bank branch or net banking. Renew before June 1.",
        "website": "https://financialservices.gov.in",
        "start_date": "June 1, 2015",
        "end_date": "Ongoing (Annual renewal)",
        "helpline": "Contact your bank branch"
    },
    {
        "name": "Pradhan Mantri Vaya Vandana Yojana",
        "keywords": ["vaya vandana","senior citizen pension","pmvvy","vriddha pension","old age scheme"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Guaranteed pension of 7.4% p.a. for 10 years for senior citizens. One-time investment up to Rs. 15 lakh.",
        "eligibility": "Senior citizens aged 60 years and above.",
        "documents": ["Aadhaar Card","Age Proof","Bank Account","PAN Card"],
        "apply": "Apply through LIC of India offices or licindia.in.",
        "website": "https://licindia.in",
        "start_date": "May 4, 2017",
        "end_date": "Scheme closed for new subscriptions (March 31, 2023)",
        "helpline": "LIC: 022-67819281"
    },
    {
        "name": "Senior Citizen Savings Scheme",
        "keywords": ["senior citizen savings","scss","vriddha bachat","senior savings post office"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "High-interest savings (currently ~8.2% p.a.) for senior citizens. Quarterly interest payout. Tax benefit under 80C.",
        "eligibility": "Citizens aged 60 years and above (55 for retired defence/VRS). Max deposit Rs. 30 lakh.",
        "documents": ["Aadhaar Card","Age Proof","PAN Card","Bank/Post Office Account"],
        "apply": "Open account at post office or authorized bank.",
        "website": "https://www.indiapost.gov.in",
        "start_date": "2004",
        "end_date": "Ongoing",
        "helpline": "1800-180-5232"
    },
    {
        "name": "Sovereign Gold Bond Scheme",
        "keywords": ["sovereign gold bond","sgb","gold bond","digital gold invest","gold scheme"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Gold bonds at issue price with 2.5% interest p.a. Capital gains on redemption tax-exempt. No storage risk.",
        "eligibility": "Resident Indian individuals, HUFs, trusts, universities, charitable institutions.",
        "documents": ["PAN Card","Aadhaar Card","Bank Account","KYC documents"],
        "apply": "Apply through banks, post offices, Stock Exchange, or rbi.org.in during open subscription.",
        "website": "https://rbi.org.in",
        "start_date": "November 30, 2015",
        "end_date": "Ongoing (Periodic tranches)",
        "helpline": "Contact nearest bank or RBI"
    },
    {
        "name": "PM Shram Yogi Maandhan",
        "keywords": ["pm shram yogi maandhan","pm sym","unorganized pension","majdoor pension","shram yogi"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Pension of Rs. 3,000/month after 60 years. Government contributes equal amount to worker's contribution.",
        "eligibility": "Unorganized sector workers aged 18-40, monthly income up to Rs. 15,000. Not EPFO/ESIC/NPS member.",
        "documents": ["Aadhaar Card","Savings Bank Account / Jan Dhan Account","Mobile Number"],
        "apply": "Apply at nearest CSC center or maandhan.in.",
        "website": "https://maandhan.in",
        "start_date": "March 5, 2019",
        "end_date": "Ongoing",
        "helpline": "14434"
    },
    {
        "name": "National Pension Scheme",
        "keywords": ["national pension","nps","pension fund","retirement fund","tier 1 pension"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Market-linked pension fund. Tax benefits under 80CCD. Flexibility in investment and partial withdrawal.",
        "eligibility": "Indian citizens aged 18-70 years. NRIs also eligible.",
        "documents": ["Aadhaar Card","PAN Card","Bank Account","Photo"],
        "apply": "Open account at bank, post office, or enps.nsdl.com.",
        "website": "https://www.npstrust.org.in",
        "start_date": "January 1, 2004 (public: 2009)",
        "end_date": "Ongoing",
        "helpline": "1800-110-069"
    },
    {
        "name": "Credit Guarantee Scheme for MSME",
        "keywords": ["credit guarantee msme","cgtmse","msme loan guarantee","small business guarantee"],
        "category": "Financial Inclusion & Insurance",
        "benefit": "Credit guarantee cover of 75-85% on collateral-free loans up to Rs. 5 crore for MSMEs.",
        "eligibility": "Micro, Small, and Medium Enterprises (manufacturing and services).",
        "documents": ["Business Registration","Aadhaar Card","Project Report","Bank Account"],
        "apply": "Apply through member lending institutions at cgtmse.in.",
        "website": "https://www.cgtmse.in",
        "start_date": "August 30, 2000",
        "end_date": "Ongoing",
        "helpline": "022-67994200"
    },

    # ── HOUSING & INFRASTRUCTURE ──────────────────────────────────────────
    {
        "name": "Pradhan Mantri Awas Yojana",
        "keywords": ["pm awas","pmay","housing scheme","gramin awas","house for all","pucca house","makan"],
        "category": "Housing & Infrastructure",
        "benefit": "PMAY-U: Credit subsidy up to Rs. 2.67 lakh. PMAY-G: Rs. 1.20-1.30 lakh for rural houses.",
        "eligibility": "PMAY-U: EWS/LIG/MIG without pucca house. PMAY-G: Homeless/kutcha house in rural areas per SECC 2011.",
        "documents": ["Aadhaar Card","Bank Account","Income Certificate","Land Documents"],
        "apply": "Apply at pmaymis.gov.in (Urban) or pmayg.nic.in (Gramin) or CSC.",
        "website": "https://pmaymis.gov.in",
        "start_date": "June 25, 2015",
        "end_date": "Ongoing (PMAY 2.0 - 2024)",
        "helpline": "1800-11-6446 (Toll Free)"
    },
    {
        "name": "Smart Cities Mission",
        "keywords": ["smart city","smart cities mission","urban development","smart infrastructure"],
        "category": "Housing & Infrastructure",
        "benefit": "Development of urban infrastructure, technology solutions, and livability in 100 selected cities.",
        "eligibility": "Citizens of selected 100 Smart Cities benefit from improved urban services.",
        "documents": ["N/A (Implemented by city authorities)"],
        "apply": "Citizens benefit automatically. Participate in citizen engagement activities at smartcities.gov.in.",
        "website": "https://smartcities.gov.in",
        "start_date": "June 25, 2015",
        "end_date": "Ongoing (extended to 2024)",
        "helpline": "Contact City Mission Management Unit"
    },
    {
        "name": "AMRUT Mission",
        "keywords": ["amrut","atal mission urban","urban water supply","urban sewerage","urban transport"],
        "category": "Housing & Infrastructure",
        "benefit": "Water supply, sewerage, urban transport, greenspace in 500 cities. AMRUT 2.0 – water supply to all households.",
        "eligibility": "Residents of 500 AMRUT cities benefit.",
        "documents": ["N/A"],
        "apply": "Citizens benefit automatically from improved infrastructure.",
        "website": "https://amrut.gov.in",
        "start_date": "June 25, 2015",
        "end_date": "Ongoing (AMRUT 2.0 till 2026)",
        "helpline": "Contact City Municipal Corporation"
    },
    {
        "name": "Pradhan Mantri Gram Sadak Yojana",
        "keywords": ["gram sadak","pmgsy","rural road","village road","kachcha road pucca"],
        "category": "Housing & Infrastructure",
        "benefit": "All-weather road connectivity to unconnected rural habitations. Road maintenance funding.",
        "eligibility": "Unconnected habitations: 500+ population (plain), 250+ (hills/tribal areas).",
        "documents": ["N/A (State/District implemented)"],
        "apply": "Habitations selected by State governments. Track at ommas.nic.in.",
        "website": "https://pmgsy.nic.in",
        "start_date": "December 25, 2000",
        "end_date": "Ongoing (Phase IV)",
        "helpline": "Contact State Rural Development Department"
    },
    {
        "name": "Bharatmala Project",
        "keywords": ["bharatmala","highway project","national highway","road infrastructure"],
        "category": "Housing & Infrastructure",
        "benefit": "Development of 34,800 km of national highways. Better road connectivity, economic corridors.",
        "eligibility": "All road users benefit.",
        "documents": ["N/A"],
        "apply": "No citizen application. Follow progress at bharatmala.gov.in.",
        "website": "https://bharatmala.gov.in",
        "start_date": "October 2017",
        "end_date": "Phase I target 2027",
        "helpline": "Contact NHAI: 1033"
    },
    {
        "name": "Sagarmala Project",
        "keywords": ["sagarmala","port development","coastal shipping","coastal community"],
        "category": "Housing & Infrastructure",
        "benefit": "Port modernization, new ports, coastal communities development, coastal economic zones.",
        "eligibility": "Coastal communities, fishers, and industries benefit.",
        "documents": ["N/A"],
        "apply": "No citizen application. Coastal communities benefit automatically.",
        "website": "https://sagarmala.gov.in",
        "start_date": "2015",
        "end_date": "Ongoing (till 2035)",
        "helpline": "Contact Ministry of Ports, Shipping"
    },
    {
        "name": "SVAMITVA Scheme",
        "keywords": ["svamitva","property card","village property rights","gramin land record"],
        "category": "Housing & Infrastructure",
        "benefit": "Property rights cards for rural residents. Enables bank loans, reduces land disputes.",
        "eligibility": "Residents of rural inhabited areas.",
        "documents": ["Aadhaar Card","Existing property details"],
        "apply": "Contact Gram Panchayat. Scheme implemented by State through drone surveying.",
        "website": "https://svamitva.nic.in",
        "start_date": "April 24, 2020",
        "end_date": "Ongoing (till 2025)",
        "helpline": "Contact State Revenue Department"
    },
    {
        "name": "Jal Jeevan Mission",
        "keywords": ["jal jeevan","jjm","tap water","nal jal","piped water","har ghar jal"],
        "category": "Housing & Infrastructure",
        "benefit": "Functional household tap connections (FHTC) with safe drinking water 55 LPCD to every rural household.",
        "eligibility": "All rural households without piped water supply.",
        "documents": ["Aadhaar Card","House Ownership Proof"],
        "apply": "Contact Gram Panchayat for connection. Track at jaljeevanmission.gov.in.",
        "website": "https://jaljeevanmission.gov.in",
        "start_date": "August 15, 2019",
        "end_date": "Ongoing",
        "helpline": "Contact State PHED Department"
    },
    {
        "name": "Saubhagya Scheme",
        "keywords": ["saubhagya","electricity connection","bijli connection","free electricity connection"],
        "category": "Housing & Infrastructure",
        "benefit": "Free electricity connection for BPL households. Rs. 500 subsidized connection (10 installments) for APL.",
        "eligibility": "Unelectrified households, especially BPL families.",
        "documents": ["Aadhaar Card","Ration Card","Address Proof"],
        "apply": "Contact DISCOM or saubhagya.gov.in.",
        "website": "https://saubhagya.gov.in",
        "start_date": "September 28, 2017",
        "end_date": "Target achieved; new connections ongoing",
        "helpline": "Contact State DISCOM"
    },
    {
        "name": "National Infrastructure Pipeline",
        "keywords": ["national infrastructure pipeline","nip","infrastructure investment","gati shakti"],
        "category": "Housing & Infrastructure",
        "benefit": "Rs. 111 lakh crore infrastructure investment over 2020-25. Roads, railways, power, digital, social infrastructure.",
        "eligibility": "All citizens benefit from improved national infrastructure.",
        "documents": ["N/A"],
        "apply": "No citizen application required.",
        "website": "https://indiainvestmentgrid.gov.in/nip",
        "start_date": "December 31, 2019",
        "end_date": "Ongoing (2020-25)",
        "helpline": "N/A"
    },
    {
        "name": "UDAN Regional Connectivity Scheme",
        "keywords": ["udan scheme","regional flight","cheap air ticket","tier 2 city flight","ude desh ka aam naagrik"],
        "category": "Housing & Infrastructure",
        "benefit": "Affordable air travel at Rs. 2,500 per hour of flying. Connecting tier 2 and tier 3 cities and remote areas.",
        "eligibility": "All air travelers on UDAN routes.",
        "documents": ["Any ID for boarding"],
        "apply": "Book UDAN flights through airlines or booking portals.",
        "website": "https://civilaviation.gov.in/udan",
        "start_date": "April 27, 2017",
        "end_date": "Ongoing",
        "helpline": "Civil Aviation Ministry: 011-24610354"
    },
    {
        "name": "PM Gati Shakti Mission",
        "keywords": ["gati shakti","pm gati shakti","multi modal connectivity","infrastructure planning"],
        "category": "Housing & Infrastructure",
        "benefit": "Integrated planning of 16 ministries for infrastructure. Faster project execution and multi-modal connectivity.",
        "eligibility": "All citizens benefit from improved integrated infrastructure.",
        "documents": ["N/A"],
        "apply": "No citizen application required.",
        "website": "https://pmgatishakti.gov.in",
        "start_date": "October 13, 2021",
        "end_date": "Ongoing",
        "helpline": "N/A"
    },

    # ── ENVIRONMENT & ENERGY ──────────────────────────────────────────────
    {
        "name": "Swachh Bharat Mission",
        "keywords": ["swachh bharat","clean india","toilet scheme","sbm","swachh mission","sanitation","sauchalay"],
        "category": "Environment & Energy",
        "benefit": "Free toilet construction for BPL families (Rs. 12,000 incentive). Solid/liquid waste management. ODF villages.",
        "eligibility": "BPL households without toilet (get incentive). All citizens for awareness.",
        "documents": ["Aadhaar Card","Bank Account","BPL Certificate"],
        "apply": "Apply at Gram Panchayat or sbm.gov.in.",
        "website": "https://sbm.gov.in",
        "start_date": "October 2, 2014",
        "end_date": "Ongoing (SBM Phase II - 2020-25)",
        "helpline": "1969 (Toll Free)"
    },
    {
        "name": "Namami Gange Programme",
        "keywords": ["namami gange","ganga cleaning","ganga rejuvenation","ganga river"],
        "category": "Environment & Energy",
        "benefit": "Sewage treatment, river front development, biodiversity conservation, Ganga basin monitoring.",
        "eligibility": "Ganga basin residents benefit. Conservation projects for farmers/fishermen.",
        "documents": ["Depends on specific project"],
        "apply": "Contact State Ganga Authority or nmcg.nic.in.",
        "website": "https://nmcg.nic.in",
        "start_date": "June 13, 2014",
        "end_date": "Ongoing (extended to 2026)",
        "helpline": "1800-120-3151"
    },
    {
        "name": "National Clean Air Programme",
        "keywords": ["clean air programme","ncap","air pollution","air quality","ncap cities"],
        "category": "Environment & Energy",
        "benefit": "Reduction of PM2.5 and PM10 concentrations by 40% by 2026 in 131 cities. Clean air action plans.",
        "eligibility": "Residents of 131 non-attainment cities benefit.",
        "documents": ["N/A"],
        "apply": "Citizens benefit automatically from improved air quality measures.",
        "website": "https://moef.gov.in",
        "start_date": "January 10, 2019",
        "end_date": "Ongoing (target 2026)",
        "helpline": "Contact State Pollution Control Board"
    },
    {
        "name": "UJALA LED Scheme",
        "keywords": ["ujala","led bulb","energy saving bulb","led scheme","zero subsidy led"],
        "category": "Environment & Energy",
        "benefit": "Energy-efficient LED bulbs, tube lights, fans at subsidized prices. Average household savings Rs. 500/year.",
        "eligibility": "All domestic electricity consumers with active metered connection.",
        "documents": ["Electricity Consumer Account Number","Aadhaar Card"],
        "apply": "Buy from EESL distribution centers or eeslindia.org.",
        "website": "https://www.ujala.gov.in",
        "start_date": "January 5, 2015",
        "end_date": "Ongoing",
        "helpline": "1800-180-3580"
    },
    {
        "name": "National Solar Mission",
        "keywords": ["national solar mission","solar power","nsm","rooftop solar","solar energy scheme"],
        "category": "Environment & Energy",
        "benefit": "100 GW solar power target. Incentives for solar parks, rooftop installations, off-grid solar.",
        "eligibility": "All stakeholders in solar power sector. Households, institutions, industries.",
        "documents": ["Aadhaar Card","Electricity Bill","Land Documents"],
        "apply": "Contact MNRE, SECI, or State Nodal Agency for solar projects.",
        "website": "https://mnre.gov.in",
        "start_date": "January 11, 2010",
        "end_date": "Ongoing",
        "helpline": "1800-180-3333"
    },
    {
        "name": "Green India Mission",
        "keywords": ["green india mission","afforestation","forest mission","ped lagao"],
        "category": "Environment & Energy",
        "benefit": "Increase forest/tree cover by 5 million hectares. Improve quality of existing forests. Employment through eco-services.",
        "eligibility": "Communities, SHGs, panchayats in and around forests benefit.",
        "documents": ["Depends on specific project"],
        "apply": "Contact State Forest Department.",
        "website": "https://moef.gov.in",
        "start_date": "2014",
        "end_date": "Ongoing",
        "helpline": "Contact State Forest Department"
    },
    {
        "name": "National Afforestation Programme",
        "keywords": ["national afforestation","nap","forest development","plantation program"],
        "category": "Environment & Energy",
        "benefit": "Forest development through participatory approach. Employment and income to forest fringe communities.",
        "eligibility": "Forest fringe communities, tribal populations.",
        "documents": ["Depends on specific project"],
        "apply": "Contact Joint Forest Management Committee or State Forest Department.",
        "website": "https://moef.gov.in",
        "start_date": "2000-01",
        "end_date": "Ongoing",
        "helpline": "Contact State Forest Department"
    },
    {
        "name": "National Bio-Energy Mission",
        "keywords": ["bio energy","biomass energy","biogas","bioenergy mission"],
        "category": "Environment & Energy",
        "benefit": "Support for biomass power projects, biogas plants, and bio-compressed natural gas installations.",
        "eligibility": "Industries, municipalities, agricultural waste generators, households.",
        "documents": ["Project Report","Land Documents","Bank Account"],
        "apply": "Apply through MNRE or State Nodal Agency.",
        "website": "https://mnre.gov.in",
        "start_date": "2022",
        "end_date": "Ongoing",
        "helpline": "1800-180-3333"
    },
    {
        "name": "FAME India Scheme",
        "keywords": ["fame india","electric vehicle","ev scheme","electric bike subsidy","ev subsidy"],
        "category": "Environment & Energy",
        "benefit": "Demand incentive for EVs. Up to Rs. 15,000/kWh for two-wheelers. Incentives for buses and three-wheelers.",
        "eligibility": "Buyers of eligible electric vehicles and commercial EV fleets.",
        "documents": ["Aadhaar Card","Vehicle Purchase Invoice"],
        "apply": "Subsidy applied automatically by dealer at point of sale.",
        "website": "https://fame2.heavyindustry.gov.in",
        "start_date": "April 2015 (FAME I), April 2019 (FAME II)",
        "end_date": "FAME III 2024-2028",
        "helpline": "1800-117-1987"
    },
    {
        "name": "PM Surya Ghar Muft Bijli Yojana",
        "keywords": ["surya ghar","free electricity rooftop","solar rooftop","muft bijli","300 unit free"],
        "category": "Environment & Energy",
        "benefit": "Up to 300 units free electricity/month. Subsidy up to Rs. 78,000 for 3 kW rooftop solar installation.",
        "eligibility": "All residential households in India.",
        "documents": ["Aadhaar Card","Electricity Bill","Bank Account","House Ownership Proof"],
        "apply": "Apply at pmsuryaghar.gov.in. Select DISCOM, apply for subsidy.",
        "website": "https://pmsuryaghar.gov.in",
        "start_date": "February 15, 2024",
        "end_date": "Ongoing",
        "helpline": "1800-180-3333"
    },

    # ── FOOD SECURITY & SOCIAL WELFARE ───────────────────────────────────
    {
        "name": "Pradhan Mantri Garib Kalyan Anna Yojana",
        "keywords": ["pmgkay","free ration","anna yojana","food security","garib kalyan anna","free foodgrain"],
        "category": "Food Security & Social Welfare",
        "benefit": "5 kg free foodgrains (rice/wheat) per person/month for NFSA beneficiaries.",
        "eligibility": "All NFSA beneficiaries (AAY and Priority Household ration card holders).",
        "documents": ["Ration Card"],
        "apply": "Collect from designated Fair Price Shop (ration shop) using ration card and Aadhaar.",
        "website": "https://dfpd.gov.in",
        "start_date": "January 1, 2024 (Permanent)",
        "end_date": "Ongoing",
        "helpline": "1967 (PDS Helpline)"
    },
    {
        "name": "National Food Security Act",
        "keywords": ["national food security act","nfsa","ration card subsidized","food act","subsidized grain"],
        "category": "Food Security & Social Welfare",
        "benefit": "Subsidized foodgrains: rice at Rs. 3/kg, wheat at Rs. 2/kg, coarse grains at Re. 1/kg for entitled households.",
        "eligibility": "75% of rural and 50% of urban population. Based on state government identification.",
        "documents": ["Ration Card","Aadhaar Card"],
        "apply": "Get ration card from Food and Civil Supplies Department. Collect from Fair Price Shop.",
        "website": "https://dfpd.gov.in",
        "start_date": "July 10, 2013",
        "end_date": "Ongoing (merged with PMGKAY for free grain)",
        "helpline": "1967"
    },
    {
        "name": "Antyodaya Anna Yojana",
        "keywords": ["antyodaya anna","aay","yellow ration card","poorest of poor ration"],
        "category": "Food Security & Social Welfare",
        "benefit": "35 kg foodgrains/family/month at highly subsidized prices for the poorest households.",
        "eligibility": "Poorest of the poor families: landless agricultural labourers, marginal farmers, rural artisans with below Rs. 15,000 annual income.",
        "documents": ["Yellow/AAY Ration Card","Aadhaar Card"],
        "apply": "Apply for AAY ration card at District Food and Civil Supplies Office.",
        "website": "https://dfpd.gov.in",
        "start_date": "December 25, 2000",
        "end_date": "Ongoing",
        "helpline": "1967"
    },
    {
        "name": "One Nation One Ration Card",
        "keywords": ["one nation one ration card","onorc","ration card portability","ration anywhere"],
        "category": "Food Security & Social Welfare",
        "benefit": "Ration card portability across India. Migrant workers access entitled foodgrains from any fair price shop.",
        "eligibility": "All NFSA ration card holders.",
        "documents": ["Ration Card","Aadhaar Card"],
        "apply": "Link Aadhaar with ration card at ration shop or food department office.",
        "website": "https://impds.nic.in",
        "start_date": "August 9, 2019",
        "end_date": "Ongoing",
        "helpline": "1967"
    },
    {
        "name": "National Social Assistance Programme",
        "keywords": ["nsap","social assistance","old age pension","widow pension","disability pension","ignoaps"],
        "category": "Food Security & Social Welfare",
        "benefit": "IGNOAPS: Rs. 200-500/month (elderly). IGNWPS: Rs. 300/month (widows). IGNDPS: Rs. 300/month (disabled). NFBS: Rs. 20,000 on breadwinner death.",
        "eligibility": "BPL elderly (60+), widows (40-79), severely disabled (18-79), BPL families of deceased breadwinners.",
        "documents": ["Aadhaar Card","Bank Account","BPL Certificate","Age/Widow/Disability Certificate"],
        "apply": "Apply at Gram Panchayat or Block Development Office.",
        "website": "https://nsap.nic.in",
        "start_date": "August 15, 1995",
        "end_date": "Ongoing",
        "helpline": "Contact District Social Welfare Office"
    },
    {
        "name": "Rashtriya Vayoshri Yojana",
        "keywords": ["rashtriya vayoshri","senior citizen aids","vriddha yojana","elderly aids free"],
        "category": "Food Security & Social Welfare",
        "benefit": "Free assistive devices (walking sticks, wheelchairs, hearing aids, spectacles) for BPL senior citizens.",
        "eligibility": "Senior citizens aged 60+ from BPL families with age-related disabilities.",
        "documents": ["Aadhaar Card","BPL Certificate","Age Proof","Disability Certificate"],
        "apply": "Apply through District Social Welfare Office. Device distribution camps organized.",
        "website": "https://socialjustice.gov.in",
        "start_date": "2017-18",
        "end_date": "Ongoing",
        "helpline": "Contact District Social Welfare Office"
    },
    {
        "name": "PM Adarsh Gram Yojana",
        "keywords": ["pm adarsh gram","dalit village development","sc village scheme","model village"],
        "category": "Food Security & Social Welfare",
        "benefit": "Integrated development of villages with SC population above 50%. Infrastructure, sanitation, education, health.",
        "eligibility": "Villages with SC population above 50%. SC residents of selected villages benefit.",
        "documents": ["N/A (Village-level scheme)"],
        "apply": "Village selected by State Government. Residents benefit automatically.",
        "website": "https://pmagy.gov.in",
        "start_date": "2009-10",
        "end_date": "Ongoing",
        "helpline": "Contact District Collector Office"
    },
    {
        "name": "NAMASTE Scheme",
        "keywords": ["namaste scheme","sanitation workers","sewer workers","safai karamchari","drain cleaning worker"],
        "category": "Food Security & Social Welfare",
        "benefit": "Health insurance, PPE kits, skill training, mechanization for urban sanitation workers.",
        "eligibility": "Sanitation workers in urban areas, especially sewer and septic tank workers.",
        "documents": ["Aadhaar Card","Employment Certificate","Bank Account"],
        "apply": "Through employer (Urban Local Body) or State Urban Development Department.",
        "website": "https://mohua.gov.in",
        "start_date": "2022-23",
        "end_date": "Ongoing",
        "helpline": "Contact City ULB"
    },
    {
        "name": "SMILE Scheme",
        "keywords": ["smile scheme","transgender welfare","beggar rehabilitation","street people scheme"],
        "category": "Food Security & Social Welfare",
        "benefit": "Rehabilitation and welfare for transgender persons and persons engaged in begging. Shelter, skill training, education, healthcare.",
        "eligibility": "Transgender persons. Persons engaged in begging.",
        "documents": ["Aadhaar Card / Transgender Certificate","Any available ID"],
        "apply": "Contact nearest Garima Greh shelter or District Social Welfare office.",
        "website": "https://socialjustice.gov.in",
        "start_date": "2021-22",
        "end_date": "Ongoing",
        "helpline": "Transgender Helpline: 14422"
    },
    {
        "name": "PM-AJAY Scheme",
        "keywords": ["pm ajay","sc obc welfare","pradhan mantri adarsh gram","sc village scheme"],
        "category": "Food Security & Social Welfare",
        "benefit": "Integrated scheme for SC communities. Scholarships, skill development, infrastructure, self-employment support.",
        "eligibility": "SC community members. BPL SC families get priority.",
        "documents": ["Aadhaar Card","Caste Certificate","BPL Certificate","Bank Account"],
        "apply": "Contact District Social Welfare or Collector Office.",
        "website": "https://socialjustice.gov.in",
        "start_date": "2022 (Merger of 3 schemes)",
        "end_date": "Ongoing",
        "helpline": "Contact District Social Welfare Office"
    }
]

# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def find_scheme(question):
    """Find best matching scheme using keyword matching."""
    q = question.lower()
    best_match = None
    best_score = 0

    for scheme in SCHEMES:
        score = 0
        for keyword in scheme["keywords"]:
            if keyword in q:
                score += len(keyword.split())  # longer keyword = higher weight
        if score > best_score:
            best_score = score
            best_match = scheme

    return best_match if best_score > 0 else None


def detect_intent(question):
    """Detect user intent from multilingual question."""
    q = question.lower()

    intent_map = [
        ("documents", DOCUMENTS_KEYWORDS),
        ("apply", HOW_TO_APPLY_KEYWORDS),
        ("eligibility", ELIGIBILITY_KEYWORDS),
        ("deadline", DEADLINE_KEYWORDS),
        ("benefit", BENEFIT_KEYWORDS),
        ("status", STATUS_KEYWORDS),
        ("complaint", COMPLAINT_KEYWORDS),
        ("renewal", RENEWAL_KEYWORDS),
        ("compare", COMPARE_KEYWORDS),
    ]

    for intent, keywords in intent_map:
        for kw in keywords:
            if kw in q:
                return intent

    return "general"


def format_documents(doc_list):
    """Format documents list as readable string."""
    if isinstance(doc_list, list):
        return "\n  • " + "\n  • ".join(doc_list)
    return str(doc_list)


def build_response(scheme, intent, lang="english"):
    """Build user-friendly response based on intent."""
    name = scheme["name"]

    if intent == "documents":
        docs = format_documents(scheme["documents"])
        return f"📄 Required documents for *{name}*:{docs}"

    elif intent == "apply":
        return (
            f"📝 How to apply for *{name}*:\n"
            f"{scheme['apply']}\n"
            f"🌐 Official Website: {scheme['website']}"
        )

    elif intent == "eligibility":
        return f"✅ Eligibility for *{name}*:\n{scheme['eligibility']}"

    elif intent == "deadline":
        return (
            f"📅 Dates for *{name}*:\n"
            f"Start Date: {scheme['start_date']}\n"
            f"Status/End Date: {scheme['end_date']}"
        )

    elif intent == "benefit":
        return f"💰 Benefits of *{name}*:\n{scheme['benefit']}"

    elif intent == "complaint":
        return (
            f"📞 Helpline / Contact for *{name}*:\n"
            f"{scheme.get('helpline', 'Contact respective government department.')}\n"
            f"🌐 Official Website: {scheme['website']}"
        )

    elif intent == "renewal":
        return (
            f"🔄 To update or renew *{name}*:\n"
            f"Visit: {scheme['website']}\n"
            f"Or contact the helpline: {scheme.get('helpline', 'Contact respective department.')}"
        )

    else:
        # General / full info
        docs = format_documents(scheme["documents"])
        return (
            f"ℹ️ *{name}*\n"
            f"📂 Category: {scheme['category']}\n\n"
            f"💰 Benefit: {scheme['benefit']}\n\n"
            f"✅ Eligibility: {scheme['eligibility']}\n\n"
            f"📄 Documents Needed:{docs}\n\n"
            f"📝 How to Apply: {scheme['apply']}\n\n"
            f"🌐 Official Website: {scheme['website']}\n"
            f"📅 Start Date: {scheme['start_date']}\n"
            f"📅 End Date/Status: {scheme['end_date']}\n"
            f"📞 Helpline: {scheme.get('helpline', 'N/A')}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# AI FALLBACK (HuggingFace)
# ─────────────────────────────────────────────────────────────────────────────

def ask_huggingface(question):
    """Fallback to HuggingFace model when no scheme is matched."""
    data = json.dumps({"inputs": question}).encode("utf-8")
    req = urllib.request.Request(
        HF_MODEL_URL,
        data=data,
        headers={
            "Authorization": f"Bearer {HF_TOKEN}",
            "Content-Type": "application/json"
        }
    )
    try:
        response = urllib.request.urlopen(req, timeout=10)
        result = json.loads(response.read().decode())
        if isinstance(result, list):
            return result[0].get("generated_text", "Sorry, I could not find an answer.")
        return str(result)
    except Exception:
        return (
            "मुझे इस प्रश्न का उत्तर नहीं मिला। कृपया अधिक जानकारी के लिए "
            "सरकारी पोर्टल india.gov.in पर जाएं या 1800-345-6789 पर कॉल करें।\n\n"
            "I couldn't find a match. Please visit india.gov.in or call 1800-345-6789."
        )


# ─────────────────────────────────────────────────────────────────────────────
# MAIN HANDLER
# ─────────────────────────────────────────────────────────────────────────────

def generate_answer(question):
    """Main function to generate answer for a user question."""
    lang = detect_language(question)
    scheme = find_scheme(question)

    if scheme:
        intent = detect_intent(question)
        return build_response(scheme, intent, lang)
    else:
        # Try AI fallback
        ai_response = ask_huggingface(question)
        return (
            "🔍 No exact scheme match found. Here's what I found:\n\n"
            + ai_response
            + "\n\n💡 Tip: Try asking about a specific scheme like "
              "'PM Kisan benefits' or 'Ayushman Bharat eligibility'"
        )


def lambda_handler(event, context):
    """AWS Lambda entry point."""

    # ── CORS headers added to every response ──
    CORS_HEADERS = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization",
        "Access-Control-Allow-Methods": "POST,OPTIONS"
    }

    # ── Handle browser preflight OPTIONS request ──
    if event.get("httpMethod") == "OPTIONS" or event.get("requestContext", {}).get("http", {}).get("method") == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps({"message": "CORS preflight OK"})
        }

    try:
        body = event.get("body", "{}")
        if isinstance(body, str):
            body = json.loads(body)

        question = body.get("question", "").strip()

        if not question:
            return {
                "statusCode": 400,
                "headers": CORS_HEADERS,
                "body": json.dumps({"error": "Question is required."})
            }

        answer = generate_answer(question)

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps({
                "question": question,
                "answer": answer,
                "language_detected": detect_language(question)
            }, ensure_ascii=False)
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": str(e)})
        }


# ─────────────────────────────────────────────────────────────────────────────
# LOCAL TEST
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    test_questions = [
        "PM Kisan ke liye kaise apply kare?",
        "Ayushman Bharat eligibility kya hai?",
        "PMGKAY ke documents kya chahiye?",
        "Sukanya Samriddhi Yojana mein kitna milega?",
        "mudra loan ki last date kya hai?",
        "PMJJBY helpline number kya hai?",
        "ela apply cheyali PM Kisan ki?",
        "What is MGNREGA?",
    ]
    for q in test_questions:
        print(f"\n❓ Q: {q}")
        print(f"💬 A: {generate_answer(q)}")
        print("-" * 60)