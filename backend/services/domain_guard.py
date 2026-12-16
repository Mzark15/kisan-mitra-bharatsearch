import re
import unicodedata

OTHER_CROPS = {
    "en": [
        "wheat", "tomato", "potato", "cotton",
        "soybean", "sugarcane", "banana",
        "maize", "corn", "onion", "groundnut",
        "chickpea", "mustard", "mango"
    ],
    "hi": [
        "गेहूं", "गेहूँ", "टमाटर", "आलू",
        "कपास", "सोयाबीन", "गन्ना", "केला",
        "मक्का", "प्याज", "चना", "सरसों"
    ],
    "mr": [
        "गहू", "टोमॅटो", "बटाटा", "कापूस",
        "सोयाबीन", "ऊस", "केळी", "मका",
        "कांदा", "हरभरा", "भुईमूग"
    ],
    "ta": [
        "கோதுமை", "தக்காளி", "உருளைக்கிழங்கு",
        "பருத்தி", "சோயா", "கரும்பு",
        "வாழை", "மக்காச்சோளம்", "வெங்காயம்"
    ]
}

RICE_TERMS = {
    "en": ["rice", "paddy"],
    "hi": ["धान", "चावल"],
    "mr": ["भात", "तांदूळ"],
    "ta": ["நெல்", "அரிசி"]
}

UNSUPPORTED_TOPICS = {
    "en": [
        "market price", "selling price",
        "procurement", "registration",
        "harvester rental", "electricity",
        "weed control", "root gall",
        "root galls", "nematode", "nematodes"
    ],
    "hi": [
        "बाजार भाव", "मंडी भाव",
        "सरकारी खरीद", "पंजीकरण",
        "खरपतवार", "बिजली", "सूत्रकृमि"
    ],
    "mr": [
        "बाजारभाव", "बाजार भाव",
        "नोंदणी", "वीज", "तण नियंत्रण",
        "मुळांवर गाठी", "मुळांच्या गाठी",
        "सूत्रकृमी"
    ],
    "ta": [
        "சந்தை விலை", "கொள்முதல்",
        "பதிவு", "வாடகை", "மின்சாரம்",
        "களைகள்", "களை கட்டுப்பாடு",
        "நூற்புழு"
    ]
}


def normalize(text):
    return unicodedata.normalize(
        "NFC", text
    ).casefold().strip()


def contains(text, term):

    term = normalize(term)

    if term.isascii():
        return bool(re.search(
            r"\b" + re.escape(term) + r"\b",
            text
        ))

    return term in text


def find_matches(text, dictionary):

    matches = []

    for terms in dictionary.values():

        for term in terms:

            if contains(text, term):
                matches.append(term)

    return sorted(set(matches))


def validate_domain(query):

    text = normalize(query)

    crops = find_matches(
        text, OTHER_CROPS
    )

    rice = find_matches(
        text, RICE_TERMS
    )

    topics = find_matches(
        text, UNSUPPORTED_TOPICS
    )

    if crops and rice:

        return {
            "allowed": False,
            "reason": "mixed_crop_query",
            "matched_terms": crops + rice,
            "message": (
                "Please describe symptoms "
                "of rice plants only."
            )
        }

    if crops:

        return {
            "allowed": False,
            "reason": "unsupported_crop",
            "matched_terms": crops,
            "message": (
                "BharatSearch currently supports "
                "rice crop conditions only."
            )
        }

    if topics:

        return {
            "allowed": False,
            "reason": "unsupported_topic",
            "matched_terms": topics,
            "message": (
                "This topic is outside the current "
                "rice symptom knowledge base."
            )
        }

    return {
        "allowed": True,
        "reason": "continue_to_semantic_search",
        "matched_terms": rice,
        "message": ""
    }
