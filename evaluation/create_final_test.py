import json
import random
from pathlib import Path

positive = {
    "D001": [
        "My paddy has round rusty marks surrounded by darker rings",
        "धान के पत्तों पर गहरे घेरे वाले गोल जंग जैसे निशान हैं",
        "भाताच्या पानांवर गडद कडा असलेले गोल तपकिरी चट्टे आहेत",
        "நெல் இலைகளில் கருமையான விளிம்புகளுடன் வட்டமான பழுப்பு புள்ளிகள் உள்ளன"
    ],
    "D002": [
        "Long eye shaped grey lesions are visible across the rice foliage",
        "धान की पत्तियों पर आंख के आकार के लंबे धूसर निशान हैं",
        "भाताच्या पानांवर डोळ्याच्या आकाराचे लांब राखाडी डाग आहेत",
        "நெல் இலைகளில் கண் வடிவ நீண்ட சாம்பல் நிற புள்ளிகள் உள்ளன"
    ],
    "D003": [
        "The rice foliage is drying progressively from the tip downwards",
        "धान की पत्तियां ऊपर के सिरे से नीचे की ओर सूख रही हैं",
        "भाताची पाने टोकापासून खाली वाळत चालली आहेत",
        "நெல் இலைகள் நுனியிலிருந்து கீழ்நோக்கி உலர்கின்றன"
    ],
    "D004": [
        "Paddy plants are unusually short with orange foliage and very few shoots",
        "धान के पौधों की बढ़वार कम है और पत्ते नारंगी हो गए हैं",
        "भाताची वाढ कमी झाली असून पाने नारिंगी आणि फुटवे कमी आहेत",
        "நெல் செடிகளின் வளர்ச்சி குறைந்து இலைகள் ஆரஞ்சு நிறமாக உள்ளன"
    ],
    "D005": [
        "The innermost rice shoot has dried although surrounding shoots are alive",
        "धान का अंदर वाला अंकुर सूख गया है लेकिन बाकी अंकुर जीवित हैं",
        "भाताचा आतील कोंब सुकला आहे पण बाकीचे कोंब जिवंत आहेत",
        "நெல் செடியின் உள் குருத்து மட்டும் காய்ந்துள்ளது"
    ],
    "D006": [
        "Individual rice kernels have swollen into greenish yellow powdery masses",
        "धान के कुछ दाने फूलकर हरे पीले चूर्ण वाले गोले बन गए हैं",
        "भाताचे काही दाणे फुगून हिरवट पिवळ्या भुकटीचे गोळे झाले आहेत",
        "சில நெல் மணிகள் பச்சை மஞ்சள் தூள் உருண்டைகளாக மாறியுள்ளன"
    ],
    "D007": [
        "Narrow wet translucent bands run along the veins of rice leaves",
        "धान की पत्तियों की नसों के साथ पानी जैसी पतली पारदर्शी पट्टियां हैं",
        "भाताच्या पानांच्या शिरांलगत ओलसर पारदर्शक पट्टे दिसतात",
        "நெல் இலை நரம்புகளின் அருகில் ஈரமான ஒளி ஊடுருவும் பட்டைகள் உள்ளன"
    ],
    "D008": [
        "The rice panicles contain poorly developed pale brown kernels",
        "धान की बालियों में अधूरे विकसित हल्के भूरे दाने हैं",
        "भाताच्या लोंब्यांमध्ये अपूर्ण वाढलेले फिकट तपकिरी दाणे आहेत",
        "நெல் கதிர்களில் முழுமையாக வளராத வெளிர் பழுப்பு மணிகள் உள்ளன"
    ],
    "D009": [
        "New rice leaves are deformed with pale chlorotic stripes",
        "धान की नई पत्तियां विकृत हैं और उन पर फीकी पीली धारियां हैं",
        "भाताची नवीन पाने विकृत असून त्यावर फिकट पिवळे पट्टे आहेत",
        "புதிய நெல் இலைகள் வடிவம் மாறி வெளிர் மஞ்சள் கோடுகளுடன் உள்ளன"
    ],
    "D010": [
        "Insect scraping has removed green tissue leaving parallel white scars on paddy leaves",
        "कीटों ने धान के पत्तों की हरी सतह खुरचकर सफेद समानांतर निशान बना दिए हैं",
        "किडींनी भाताच्या पानांचा हिरवा भाग खरवडून पांढरे समांतर व्रण केले आहेत",
        "பூச்சிகள் நெல் இலைகளின் பச்சை திசுக்களை சுரண்டி வெள்ளை இணை கோடுகளை ஏற்படுத்தியுள்ளன"
    ],
    "D011": [
        "The paddy field looks uniformly green with normal growth and undamaged leaves",
        "धान का खेत हरा भरा है और पत्तियों में कोई दिखाई देने वाला नुकसान नहीं है",
        "भाताचे शेत हिरवेगार असून वाढ सामान्य आहे आणि पाने निरोगी दिसतात",
        "நெல் வயல் பச்சையாக இயல்பான வளர்ச்சியுடனும் சேதமற்ற இலைகளுடனும் உள்ளது"
    ]
}

negative = {
    "unrelated": {
        "en": [
            "How can I change my mobile phone password"
        ],
        "hi": [
            "बैंक में नया खाता कैसे खोलें"
        ],
        "mr": [
            "मुंबई ते पुणे बसचे तिकीट कसे काढावे"
        ],
        "ta": [
            "எனது கணினியில் இணையத்தை எவ்வாறு இணைப்பது"
        ]
    },

    "other_crop": {
        "en": [
            "Wheat leaves have orange rust pustules",
            "Tomato fruits have black sunken patches"
        ],
        "hi": [
            "आलू के पत्तों पर काले धब्बे हैं",
            "कपास के पत्ते मुड़ रहे हैं"
        ],
        "mr": [
            "सोयाबीनच्या पानांवर तपकिरी डाग आहेत",
            "ऊसाच्या पानांवर लाल पट्टे दिसत आहेत"
        ],
        "ta": [
            "வாழை இலைகளில் கருப்பு புள்ளிகள் உள்ளன",
            "மக்காச்சோள இலைகளில் நீண்ட பழுப்பு புள்ளிகள் உள்ளன"
        ]
    },

    "unsupported_rice": {
        "en": [
            "What is today's market price for basmati rice",
            "Rice plants have galls on their roots caused by nematodes"
        ],
        "hi": [
            "धान की सरकारी खरीद के लिए पंजीकरण कैसे करें",
            "धान के खेत में खरपतवार नियंत्रण कैसे करें"
        ],
        "mr": [
            "भाताला पाणी देण्यासाठी किती वीज लागते",
            "भाताच्या मुळांवर गाठी तयार झाल्या आहेत"
        ],
        "ta": [
            "நெல் அறுவடை இயந்திரத்தின் வாடகை எவ்வளவு",
            "நெல் வயலில் களைகளை எவ்வாறு அகற்றுவது"
        ]
    }
}

languages = ["en", "hi", "mr", "ta"]
queries = []

for condition, texts in positive.items():
    for lang, text in zip(languages, texts):

        queries.append({
            "query": text,
            "language": lang,
            "expected": condition,
            "type": "relevant",
            "category": "supported_condition"
        })

for category, records in negative.items():
    for lang, texts in records.items():
        for text in texts:

            queries.append({
                "query": text,
                "language": lang,
                "expected": None,
                "type": "irrelevant",
                "category": category
            })

random.Random(2026).shuffle(queries)

for i, item in enumerate(queries, 1):
    item["query_id"] = f"F{i:03d}"

assert len(queries) == 64
assert len({q["query"] for q in queries}) == 64

previous = json.loads(
    Path("evaluation/heldout_queries.json")
    .read_text(encoding="utf-8")
)

previous_texts = {
    q["query"].strip().casefold()
    for q in previous
}

assert not any(
    q["query"].strip().casefold() in previous_texts
    for q in queries
), "Exact query overlap detected"

Path("evaluation/final_test_queries.json").write_text(
    json.dumps(queries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("FINAL TEST DATASET CREATED")
print("Total queries:", len(queries))
print("Relevant:", sum(
    q["type"] == "relevant" for q in queries
))
print("Out of scope:", sum(
    q["type"] == "irrelevant" for q in queries
))

for lang in languages:
    print(lang, sum(
        q["language"] == lang for q in queries
    ))

print("Exact overlap with previous benchmark: 0")
