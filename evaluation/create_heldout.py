import json
import random
from pathlib import Path

conditions = {
    "D001": {
        "en": [
            "Small rounded coffee coloured marks have appeared on my paddy",
            "There are oval dark patches with lighter middles on the foliage"
        ],
        "hi": [
            "मेरे धान पर छोटे गोल भूरे निशान आ रहे हैं",
            "पत्तियों पर बीच से हल्के अंडाकार भूरे धब्बे हैं"
        ],
        "mr": [
            "माझ्या भाताच्या पानांवर छोटे गोल तपकिरी ठिपके आले आहेत",
            "पानांवरील अंडाकृती डागांचा मधला भाग फिकट आहे"
        ],
        "ta": [
            "என் நெல் இலைகளில் சிறிய வட்டமான பழுப்பு புள்ளிகள் உள்ளன",
            "இலைகளில் நடுப்பகுதி வெளிர்ந்த நீள்வட்ட பழுப்பு புள்ளிகள் உள்ளன"
        ]
    },
    "D002": {
        "en": [
            "Paddy foliage has long diamond like marks with pointed ends",
            "Ash coloured patches taper at both ends on the rice leaves"
        ],
        "hi": [
            "धान के पत्तों पर हीरे जैसे लंबे नुकीले निशान हैं",
            "पत्तियों पर राख जैसे धब्बे हैं जिनके दोनों सिरे नुकीले हैं"
        ],
        "mr": [
            "भाताच्या पानांवर दोन्ही बाजूंनी टोकदार लांब डाग आहेत",
            "पानांवर राखाडी रंगाचे निमुळते डाग दिसतात"
        ],
        "ta": [
            "நெல் இலைகளில் இரு முனைகளும் கூரான நீண்ட புள்ளிகள் உள்ளன",
            "இலைகளில் சாம்பல் நிற வைர வடிவ புள்ளிகள் தெரிகின்றன"
        ]
    },
    "D003": {
        "en": [
            "The ends of my paddy leaves are turning yellow and dying",
            "Drying begins at the outer edges of rice foliage"
        ],
        "hi": [
            "धान की पत्तियों के सिरे पीले होकर मर रहे हैं",
            "पत्तियों के बाहरी किनारों से सूखना शुरू हुआ है"
        ],
        "mr": [
            "भाताच्या पानांची टोके पिवळी पडून वाळत आहेत",
            "पानांच्या बाहेरील कडांपासून वाळण्यास सुरुवात झाली आहे"
        ],
        "ta": [
            "நெல் இலை நுனிகள் மஞ்சளாகி உலர்கின்றன",
            "இலைகளின் வெளிப்புற ஓரங்களிலிருந்து உலரத் தொடங்குகிறது"
        ]
    },
    "D004": {
        "en": [
            "My rice plants remain short and their foliage looks orange",
            "Paddy has fewer tillers and yellow orange discolouration"
        ],
        "hi": [
            "धान के पौधे छोटे रह गए हैं और पत्ते नारंगी हैं",
            "धान में कल्ले कम हैं और पत्तियां पीली नारंगी हो गई हैं"
        ],
        "mr": [
            "भाताची रोपे खुजी राहिली असून पाने नारिंगी झाली आहेत",
            "भाताला फुटवे कमी आले असून पाने पिवळी नारिंगी आहेत"
        ],
        "ta": [
            "நெல் செடிகள் குட்டையாகவும் இலைகள் ஆரஞ்சு நிறமாகவும் உள்ளன",
            "நெல் தூர்கள் குறைந்து இலைகள் மஞ்சள் ஆரஞ்சு நிறமாகின்றன"
        ]
    },
    "D005": {
        "en": [
            "The middle shoot of the paddy is dead while outer leaves remain green",
            "Something is damaging the inside of the rice stalk and the centre dries"
        ],
        "hi": [
            "धान का बीच वाला अंकुर मर गया है लेकिन बाहर के पत्ते हरे हैं",
            "धान के तने के अंदर नुकसान हो रहा है और बीच का भाग सूख रहा है"
        ],
        "mr": [
            "भाताचा मधला कोंब वाळला आहे पण बाहेरची पाने हिरवी आहेत",
            "भाताच्या खोडाच्या आत नुकसान असून मधला भाग वाळतो आहे"
        ],
        "ta": [
            "நெல் செடியின் நடுக்குருத்து காய்ந்துவிட்டது ஆனால் வெளி இலைகள் பச்சையாக உள்ளன",
            "நெல் தண்டின் உள்ளே சேதம் ஏற்பட்டு நடுப்பகுதி உலர்கிறது"
        ]
    },
    "D006": {
        "en": [
            "Green powdery lumps are growing instead of rice kernels",
            "Some paddy grains have turned into large orange fungal balls"
        ],
        "hi": [
            "धान के दानों की जगह हरे चूर्ण जैसे गोले बन रहे हैं",
            "बालियों के कुछ दाने बड़े नारंगी कवक के गोले बन गए हैं"
        ],
        "mr": [
            "भाताच्या दाण्यांच्या जागी हिरवट भुकटीचे गोळे तयार झाले आहेत",
            "लोंबीतील काही दाण्यांच्या जागी नारिंगी बुरशीचे गोळे आहेत"
        ],
        "ta": [
            "நெல் மணிகளுக்குப் பதிலாக பச்சை தூள் போன்ற உருண்டைகள் உருவாகின்றன",
            "சில நெல் மணிகள் பெரிய ஆரஞ்சு பூஞ்சை உருண்டைகளாக மாறியுள்ளன"
        ]
    },
    "D007": {
        "en": [
            "Thin wet looking lines are forming between veins of paddy leaves",
            "Rice foliage has narrow transparent streaks becoming brown"
        ],
        "hi": [
            "धान की पत्तियों की नसों के बीच पतली गीली धारियां हैं",
            "पत्तियों पर पारदर्शी संकरी लकीरें भूरी हो रही हैं"
        ],
        "mr": [
            "भाताच्या पानांच्या शिरांमध्ये ओलसर बारीक रेषा आहेत",
            "पानांवरील अरुंद पारदर्शक पट्टे तपकिरी होत आहेत"
        ],
        "ta": [
            "நெல் இலை நரம்புகளுக்கு இடையில் ஈரமான மெல்லிய கோடுகள் உள்ளன",
            "ஒளி ஊடுருவும் குறுகிய இலைக் கோடுகள் பழுப்பு நிறமாகின்றன"
        ]
    },
    "D008": {
        "en": [
            "Rice heads have brownish kernels that are not filling properly",
            "Many grains on the paddy panicle are discoloured and empty"
        ],
        "hi": [
            "धान की बालियों में भूरे दाने हैं जो ठीक से भर नहीं रहे",
            "बालियों के कई दाने बदरंग और खाली हैं"
        ],
        "mr": [
            "भाताच्या लोंब्यांतील तपकिरी दाणे नीट भरत नाहीत",
            "लोंबीतील अनेक दाणे रंग बदललेले आणि रिकामे आहेत"
        ],
        "ta": [
            "நெல் கதிர்களில் பழுப்பு நிற மணிகள் சரியாக நிரம்பவில்லை",
            "நெல் கதிரில் பல மணிகள் நிறம் மாறி காலியாக உள்ளன"
        ]
    },
    "D009": {
        "en": [
            "Rice leaves are pale and growing in an abnormal twisted shape",
            "Paddy has light yellow streaks and unusually malformed foliage"
        ],
        "hi": [
            "धान के पत्ते फीके हैं और असामान्य मुड़े हुए आकार में बढ़ रहे हैं",
            "धान पर हल्की पीली धारियां और विकृत पत्तियां दिखाई देती हैं"
        ],
        "mr": [
            "भाताची पाने फिकट असून विचित्र वाकड्या आकारात वाढत आहेत",
            "पानांवर फिकट पिवळे पट्टे असून पानांचा आकार बिघडला आहे"
        ],
        "ta": [
            "நெல் இலைகள் வெளிறி அசாதாரணமாக சுருண்டு வளர்கின்றன",
            "நெல் இலைகளில் வெளிர் மஞ்சள் கோடுகளும் வடிவ மாற்றமும் உள்ளன"
        ]
    },
    "D010": {
        "en": [
            "Something has scraped the paddy leaves leaving white lines",
            "Rice foliage has parallel whitish feeding marks"
        ],
        "hi": [
            "धान के पत्तों को किसी कीट ने खुरच दिया है और सफेद रेखाएं हैं",
            "पत्तियों पर खाने से बनी सफेद समानांतर धारियां हैं"
        ],
        "mr": [
            "किडीने भाताची पाने खरवडली असून पांढऱ्या रेषा दिसतात",
            "पानांवर किडीने खाल्ल्यामुळे पांढरे समांतर पट्टे आहेत"
        ],
        "ta": [
            "பூச்சி நெல் இலைகளைச் சுரண்டியதால் வெள்ளை கோடுகள் உள்ளன",
            "இலைகளில் இணையான வெள்ளை உணவுச் சேதக் கோடுகள் உள்ளன"
        ]
    },
    "D011": {
        "en": [
            "My paddy is growing normally with clean green foliage",
            "Rice plants look vigorous without marks or visible damage"
        ],
        "hi": [
            "मेरा धान सामान्य रूप से बढ़ रहा है और पत्ते साफ हरे हैं",
            "धान के पौधे अच्छे दिख रहे हैं कोई धब्बा या नुकसान नहीं है"
        ],
        "mr": [
            "माझे भात पीक व्यवस्थित वाढत असून पाने स्वच्छ हिरवी आहेत",
            "भाताची रोपे जोमदार असून कोणतेही डाग किंवा नुकसान दिसत नाही"
        ],
        "ta": [
            "என் நெல் பயிர் இயல்பாக வளர்ந்து இலைகள் பச்சையாக உள்ளன",
            "நெல் செடிகள் நன்றாக வளர்கின்றன புள்ளிகளோ சேதமோ இல்லை"
        ]
    }
}

negatives = {
    "en": [
        "How do I repair a motorcycle",
        "What is the capital of Japan",
        "Explain Python dictionaries",
        "My laptop battery is not charging",
        "How to book a train ticket"
    ],
    "hi": [
        "मोटरसाइकिल की मरम्मत कैसे करें",
        "जापान की राजधानी क्या है",
        "पायथन डिक्शनरी समझाइए",
        "मेरा लैपटॉप चार्ज नहीं हो रहा",
        "रेल का टिकट कैसे बुक करें"
    ],
    "mr": [
        "मोटरसायकल दुरुस्त कशी करावी",
        "जपानची राजधानी कोणती",
        "पायथन डिक्शनरी समजावून सांगा",
        "माझा लॅपटॉप चार्ज होत नाही",
        "रेल्वेचे तिकीट कसे काढावे"
    ],
    "ta": [
        "மோட்டார் சைக்கிளை எவ்வாறு பழுது பார்ப்பது",
        "ஜப்பானின் தலைநகரம் என்ன",
        "பைத்தான் அகராதியை விளக்கவும்",
        "எனது மடிக்கணினி சார்ஜ் ஆகவில்லை",
        "ரயில் டிக்கெட் முன்பதிவு செய்வது எப்படி"
    ]
}

queries = []

for condition_id, languages in conditions.items():
    for lang, texts in languages.items():
        for text in texts:
            queries.append({
                "query": text,
                "language": lang,
                "expected": condition_id,
                "type": "relevant"
            })

for lang, texts in negatives.items():
    for text in texts:
        queries.append({
            "query": text,
            "language": lang,
            "expected": None,
            "type": "irrelevant"
        })

random.Random(42).shuffle(queries)

for i, query in enumerate(queries, 1):
    query["query_id"] = f"Q{i:03d}"

path = Path("evaluation/heldout_queries.json")

path.write_text(
    json.dumps(queries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Total queries:", len(queries))
print("Relevant:", sum(q["type"] == "relevant" for q in queries))
print("Irrelevant:", sum(q["type"] == "irrelevant" for q in queries))

for lang in ["en", "hi", "mr", "ta"]:
    print(lang, sum(q["language"] == lang for q in queries))

assert len(queries) == 108
