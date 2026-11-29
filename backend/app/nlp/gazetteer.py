"""A small gazetteer of Indian places with real coordinates.

Only places that are in this list can be placed on the map.  Anything else is
kept as plain text with *no* coordinates (we never invent coordinates).

Coordinates are approximate city / district-HQ centres (or state centroids for
``precision == "state"``) taken from public geographic references.  They are good
enough for a map pin, not for navigation.

Row format: (name, precision, lat, lon, state, [aliases in English / Hindi / Punjabi])
"""
from __future__ import annotations

from dataclasses import dataclass

from .textutils import TermSet, fold


@dataclass(frozen=True)
class Place:
    name: str
    precision: str  # "city" | "state"
    lat: float
    lon: float
    state: str
    aliases: tuple[str, ...]


_ROWS = [
    # ---- Punjab & neighbours
    ("Ludhiana", "city", 30.9010, 75.8573, "Punjab", ["लुधियाना", "ਲੁਧਿਆਣਾ"]),
    ("Amritsar", "city", 31.6340, 74.8723, "Punjab", ["अमृतसर", "ਅੰਮ੍ਰਿਤਸਰ", "ਅੰਮ੍ਰਿਤਸਰ"]),
    ("Jalandhar", "city", 31.3260, 75.5762, "Punjab", ["जालंधर", "ਜਲੰਧਰ"]),
    ("Patiala", "city", 30.3398, 76.3869, "Punjab", ["पटियाला", "ਪਟਿਆਲਾ"]),
    ("Bathinda", "city", 30.2110, 74.9455, "Punjab", ["बठिंडा", "ਬਠਿੰਡਾ"]),
    ("Ferozepur", "city", 30.9331, 74.6225, "Punjab", ["Firozpur", "फिरोजपुर", "फ़िरोज़पुर", "ਫ਼ਿਰੋਜ਼ਪੁਰ", "ਫਿਰੋਜ਼ਪੁਰ"]),
    ("Sangrur", "city", 30.2458, 75.8421, "Punjab", ["संगरूर", "ਸੰਗਰੂਰ"]),
    ("Rupnagar", "city", 30.9660, 76.5331, "Punjab", ["Ropar", "रूपनगर", "रोपड़", "ਰੂਪਨਗਰ", "ਰੋਪੜ"]),
    ("Hoshiarpur", "city", 31.5143, 75.9115, "Punjab", ["होशियारपुर", "ਹੁਸ਼ਿਆਰਪੁਰ"]),
    ("Gurdaspur", "city", 32.0414, 75.4031, "Punjab", ["गुरदासपुर", "ਗੁਰਦਾਸਪੁਰ"]),
    ("Kapurthala", "city", 31.3800, 75.3800, "Punjab", ["कपूरथला", "ਕਪੂਰਥਲਾ"]),
    ("Tarn Taran", "city", 31.4519, 74.9276, "Punjab", ["तरन तारन", "ਤਰਨ ਤਾਰਨ"]),
    ("Mohali", "city", 30.7046, 76.7179, "Punjab", ["SAS Nagar", "मोहाली", "ਮੋਹਾਲੀ"]),
    ("Faridkot", "city", 30.6739, 74.7571, "Punjab", ["फरीदकोट", "ਫ਼ਰੀਦਕੋਟ", "ਫਰੀਦਕੋਟ"]),
    ("Moga", "city", 30.8160, 75.1740, "Punjab", ["मोगा", "ਮੋਗਾ"]),
    ("Fazilka", "city", 30.4036, 74.0285, "Punjab", ["फाजिल्का", "ਫਾਜ਼ਿਲਕਾ"]),
    ("Pathankot", "city", 32.2643, 75.6421, "Punjab", ["पठानकोट", "ਪਠਾਨਕੋਟ"]),
    ("Chandigarh", "city", 30.7333, 76.7794, "Chandigarh", ["चंडीगढ़", "ਚੰਡੀਗੜ੍ਹ"]),
    ("Shimla", "city", 31.1048, 77.1734, "Himachal Pradesh", ["शिमला", "ਸ਼ਿਮਲਾ"]),
    ("Manali", "city", 32.2396, 77.1887, "Himachal Pradesh", ["मनाली", "ਮਨਾਲੀ"]),
    ("Mandi", "city", 31.7087, 76.9320, "Himachal Pradesh", ["मंडी", "ਮੰਡੀ"]),
    ("Kullu", "city", 31.9592, 77.1089, "Himachal Pradesh", ["कुल्लू", "ਕੁੱਲੂ"]),
    ("Dehradun", "city", 30.3165, 78.0322, "Uttarakhand", ["देहरादून", "ਦੇਹਰਾਦੂਨ"]),
    ("Rishikesh", "city", 30.0869, 78.2676, "Uttarakhand", ["ऋषिकेश", "ਰਿਸ਼ੀਕੇਸ਼"]),
    ("Haridwar", "city", 29.9457, 78.1642, "Uttarakhand", ["हरिद्वार", "ਹਰਿਦੁਆਰ"]),
    ("Joshimath", "city", 30.5550, 79.5650, "Uttarakhand", ["जोशीमठ", "ਜੋਸ਼ੀਮੱਠ"]),
    ("Kedarnath", "city", 30.7346, 79.0669, "Uttarakhand", ["केदारनाथ", "ਕੇਦਾਰਨਾਥ"]),
    ("Uttarkashi", "city", 30.7268, 78.4354, "Uttarakhand", ["उत्तरकाशी", "ਉੱਤਰਕਾਸ਼ੀ"]),
    ("Chamoli", "city", 30.4000, 79.3200, "Uttarakhand", ["चमोली", "ਚਮੋਲੀ"]),
    ("Srinagar", "city", 34.0837, 74.7973, "Jammu and Kashmir", ["श्रीनगर", "ਸ਼੍ਰੀਨਗਰ"]),
    ("Jammu", "city", 32.7266, 74.8570, "Jammu and Kashmir", ["जम्मू", "ਜੰਮੂ"]),
    ("Leh", "city", 34.1526, 77.5771, "Ladakh", ["लेह", "ਲੇਹ"]),
    # ---- metros & big cities
    ("Delhi", "city", 28.6139, 77.2090, "Delhi", ["New Delhi", "दिल्ली", "नई दिल्ली", "ਦਿੱਲੀ", "ਨਵੀਂ ਦਿੱਲੀ"]),
    ("Mumbai", "city", 19.0760, 72.8777, "Maharashtra", ["Bombay", "मुंबई", "ਮੁੰਬਈ"]),
    ("Chennai", "city", 13.0827, 80.2707, "Tamil Nadu", ["Madras", "चेन्नई", "ਚੇਨਈ"]),
    ("Kolkata", "city", 22.5726, 88.3639, "West Bengal", ["Calcutta", "कोलकाता", "ਕੋਲਕਾਤਾ"]),
    ("Bengaluru", "city", 12.9716, 77.5946, "Karnataka", ["Bangalore", "बेंगलुरु", "बैंगलोर", "ਬੰਗਲੁਰੂ", "ਬੈਂਗਲੁਰੂ"]),
    ("Hyderabad", "city", 17.3850, 78.4867, "Telangana", ["हैदराबाद", "ਹੈਦਰਾਬਾਦ"]),
    ("Pune", "city", 18.5204, 73.8567, "Maharashtra", ["पुणे", "ਪੁਣੇ"]),
    ("Ahmedabad", "city", 23.0225, 72.5714, "Gujarat", ["अहमदाबाद", "ਅਹਿਮਦਾਬਾਦ"]),
    ("Jaipur", "city", 26.9124, 75.7873, "Rajasthan", ["जयपुर", "ਜੈਪੁਰ"]),
    ("Lucknow", "city", 26.8467, 80.9462, "Uttar Pradesh", ["लखनऊ", "ਲਖਨਊ"]),
    ("Patna", "city", 25.5941, 85.1376, "Bihar", ["पटना", "ਪਟਨਾ"]),
    ("Bhopal", "city", 23.2599, 77.4126, "Madhya Pradesh", ["भोपाल", "ਭੋਪਾਲ"]),
    ("Indore", "city", 22.7196, 75.8577, "Madhya Pradesh", ["इंदौर", "ਇੰਦੌਰ"]),
    ("Surat", "city", 21.1702, 72.8311, "Gujarat", ["सूरत", "ਸੂਰਤ"]),
    ("Vadodara", "city", 22.3072, 73.1812, "Gujarat", ["Baroda", "वडोदरा", "ਵਡੋਦਰਾ"]),
    ("Rajkot", "city", 22.3039, 70.8022, "Gujarat", ["राजकोट", "ਰਾਜਕੋਟ"]),
    ("Bhuj", "city", 23.2420, 69.6669, "Gujarat", ["Kutch", "भुज", "कच्छ", "ਭੁਜ"]),
    ("Nagpur", "city", 21.1458, 79.0882, "Maharashtra", ["नागपुर", "ਨਾਗਪੁਰ"]),
    ("Nashik", "city", 19.9975, 73.7898, "Maharashtra", ["नाशिक", "ਨਾਸ਼ਿਕ"]),
    ("Kolhapur", "city", 16.7050, 74.2433, "Maharashtra", ["कोल्हापुर", "ਕੋਲਹਾਪੁਰ"]),
    ("Sangli", "city", 16.8524, 74.5815, "Maharashtra", ["सांगली", "ਸਾਂਗਲੀ"]),
    ("Ratnagiri", "city", 16.9902, 73.3120, "Maharashtra", ["रत्नागिरी", "ਰਤਨਾਗਿਰੀ"]),
    ("Thane", "city", 19.2183, 72.9781, "Maharashtra", ["ठाणे", "ਠਾਣੇ"]),
    ("Gurugram", "city", 28.4595, 77.0266, "Haryana", ["Gurgaon", "गुरुग्राम", "गुड़गांव", "ਗੁਰੂਗ੍ਰਾਮ", "ਗੁੜਗਾਓਂ"]),
    ("Noida", "city", 28.5355, 77.3910, "Uttar Pradesh", ["नोएडा", "ਨੋਇਡਾ"]),
    ("Faridabad", "city", 28.4089, 77.3178, "Haryana", ["फरीदाबाद", "ਫਰੀਦਾਬਾਦ"]),
    ("Meerut", "city", 28.9845, 77.7064, "Uttar Pradesh", ["मेरठ", "ਮੇਰਠ"]),
    ("Agra", "city", 27.1767, 78.0081, "Uttar Pradesh", ["आगरा", "ਆਗਰਾ"]),
    ("Kanpur", "city", 26.4499, 80.3319, "Uttar Pradesh", ["कानपुर", "ਕਾਨਪੁਰ"]),
    ("Varanasi", "city", 25.3176, 82.9739, "Uttar Pradesh", ["Banaras", "वाराणसी", "बनारस", "ਵਾਰਾਣਸੀ"]),
    ("Prayagraj", "city", 25.4358, 81.8463, "Uttar Pradesh", ["Allahabad", "प्रयागराज", "इलाहाबाद", "ਪ੍ਰਯਾਗਰਾਜ"]),
    ("Gorakhpur", "city", 26.7606, 83.3732, "Uttar Pradesh", ["गोरखपुर", "ਗੋਰਖਪੁਰ"]),
    ("Gaya", "city", 24.7955, 85.0002, "Bihar", ["गया", "ਗਯਾ"]),
    ("Muzaffarpur", "city", 26.1209, 85.3647, "Bihar", ["मुजफ्फरपुर", "ਮੁਜ਼ੱਫਰਪੁਰ"]),
    ("Darbhanga", "city", 26.1542, 85.8918, "Bihar", ["दरभंगा", "ਦਰਭੰਗਾ"]),
    ("Saharsa", "city", 25.8800, 86.5900, "Bihar", ["सहरसा", "ਸਹਰਸਾ"]),
    ("Ranchi", "city", 23.3441, 85.3096, "Jharkhand", ["रांची", "ਰਾਂਚੀ"]),
    ("Raipur", "city", 21.2514, 81.6296, "Chhattisgarh", ["रायपुर", "ਰਾਏਪੁਰ"]),
    ("Bhubaneswar", "city", 20.2961, 85.8245, "Odisha", ["भुवनेश्वर", "ਭੁਵਨੇਸ਼ਵਰ"]),
    ("Puri", "city", 19.8135, 85.8312, "Odisha", ["पुरी", "ਪੁਰੀ"]),
    ("Visakhapatnam", "city", 17.6868, 83.2185, "Andhra Pradesh", ["Vizag", "विशाखापत्तनम", "ਵਿਸ਼ਾਖਾਪਟਨਮ"]),
    ("Vijayawada", "city", 16.5062, 80.6480, "Andhra Pradesh", ["विजयवाड़ा", "ਵਿਜੇਵਾੜਾ"]),
    ("Kochi", "city", 9.9312, 76.2673, "Kerala", ["Cochin", "कोच्चि", "ਕੋਚੀ"]),
    ("Thiruvananthapuram", "city", 8.5241, 76.9366, "Kerala", ["Trivandrum", "तिरुवनंतपुरम", "ਤਿਰੂਵਨੰਤਪੁਰਮ"]),
    ("Kozhikode", "city", 11.2588, 75.7804, "Kerala", ["Calicut", "कोझिकोड", "ਕੋਝੀਕੋਡ"]),
    ("Wayanad", "city", 11.6854, 76.1320, "Kerala", ["वायनाड", "ਵਾਇਨਾਡ"]),
    ("Madurai", "city", 9.9252, 78.1198, "Tamil Nadu", ["मदुरै", "ਮਦੁਰੈ"]),
    ("Coimbatore", "city", 11.0168, 76.9558, "Tamil Nadu", ["कोयंबटूर", "ਕੋਇੰਬਟੂਰ"]),
    ("Cuddalore", "city", 11.7480, 79.7714, "Tamil Nadu", ["कुड्डालोर", "ਕੁੱਡਲੋਰ"]),
    ("Nagapattinam", "city", 10.7672, 79.8449, "Tamil Nadu", ["नागपट्टिनम", "ਨਾਗਾਪੱਟੀਨਮ"]),
    ("Mangaluru", "city", 12.9141, 74.8560, "Karnataka", ["Mangalore", "मंगलुरु", "ਮੰਗਲੁਰੂ"]),
    ("Mysuru", "city", 12.2958, 76.6394, "Karnataka", ["Mysore", "मैसूर", "ਮੈਸੂਰ"]),
    ("Madikeri", "city", 12.4244, 75.7382, "Karnataka", ["Kodagu", "Coorg", "मडिकेरी", "ਮਡੀਕੇਰੀ"]),
    ("Panaji", "city", 15.4909, 73.8278, "Goa", ["Panjim", "पणजी", "ਪਣਜੀ"]),
    ("Guwahati", "city", 26.1445, 91.7362, "Assam", ["गुवाहाटी", "ਗੁਹਾਟੀ"]),
    ("Dibrugarh", "city", 27.4728, 94.9120, "Assam", ["डिब्रूगढ़", "ਡਿਬਰੂਗੜ੍ਹ"]),
    ("Jorhat", "city", 26.7509, 94.2037, "Assam", ["जोरहाट", "ਜੋਰਹਾਟ"]),
    ("Silchar", "city", 24.8333, 92.7789, "Assam", ["सिलचर", "ਸਿਲਚਰ"]),
    ("Dhemaji", "city", 27.4800, 94.5600, "Assam", ["धेमाजी", "ਧੇਮਾਜੀ"]),
    ("Morigaon", "city", 26.2500, 92.3400, "Assam", ["मोरीगांव", "ਮੋਰੀਗਾਂਵ"]),
    ("Imphal", "city", 24.8170, 93.9368, "Manipur", ["इंफाल", "ਇੰਫਾਲ"]),
    ("Shillong", "city", 25.5788, 91.8933, "Meghalaya", ["शिलांग", "ਸ਼ਿਲਾਂਗ"]),
    ("Gangtok", "city", 27.3389, 88.6065, "Sikkim", ["गंगटोक", "ਗੰਗਟੋਕ"]),
    ("Itanagar", "city", 27.0844, 93.6053, "Arunachal Pradesh", ["ईटानगर", "ਈਟਾਨਗਰ"]),
    # ---- state level (centroids: approximate, shown as "state-level" on the map)
    ("Punjab", "state", 31.1471, 75.3412, "Punjab", ["पंजाब", "ਪੰਜਾਬ"]),
    ("Himachal Pradesh", "state", 31.8, 77.2, "Himachal Pradesh", ["Himachal", "हिमाचल प्रदेश", "हिमाचल", "ਹਿਮਾਚਲ ਪ੍ਰਦੇਸ਼", "ਹਿਮਾਚਲ"]),
    ("Uttarakhand", "state", 30.07, 79.02, "Uttarakhand", ["उत्तराखंड", "ਉੱਤਰਾਖੰਡ"]),
    ("Haryana", "state", 29.06, 76.09, "Haryana", ["हरियाणा", "ਹਰਿਆਣਾ"]),
    ("Kerala", "state", 10.85, 76.27, "Kerala", ["केरल", "ਕੇਰਲ", "ਕੇਰਲਾ"]),
    ("Assam", "state", 26.2, 92.9, "Assam", ["असम", "ਅਸਾਮ", "ਆਸਾਮ"]),
    ("Bihar", "state", 25.6, 85.6, "Bihar", ["बिहार", "ਬਿਹਾਰ"]),
    ("Gujarat", "state", 22.3, 71.7, "Gujarat", ["गुजरात", "ਗੁਜਰਾਤ"]),
    ("Maharashtra", "state", 19.7, 75.7, "Maharashtra", ["महाराष्ट्र", "ਮਹਾਰਾਸ਼ਟਰ"]),
    ("Odisha", "state", 20.5, 84.4, "Odisha", ["Orissa", "ओडिशा", "ਓਡੀਸ਼ਾ"]),
    ("Tamil Nadu", "state", 11.1, 78.7, "Tamil Nadu", ["तमिलनाडु", "ਤਾਮਿਲਨਾਡੂ"]),
    ("West Bengal", "state", 23.0, 87.9, "West Bengal", ["पश्चिम बंगाल", "ਪੱਛਮੀ ਬੰਗਾਲ"]),
    ("Karnataka", "state", 15.3, 75.7, "Karnataka", ["कर्नाटक", "ਕਰਨਾਟਕ"]),
    ("Andhra Pradesh", "state", 15.9, 79.7, "Andhra Pradesh", ["आंध्र प्रदेश", "ਆਂਧਰਾ ਪ੍ਰਦੇਸ਼"]),
    ("Telangana", "state", 17.9, 79.6, "Telangana", ["तेलंगाना", "ਤੇਲੰਗਾਨਾ"]),
    ("Rajasthan", "state", 27.0, 74.2, "Rajasthan", ["राजस्थान", "ਰਾਜਸਥਾਨ"]),
    ("Uttar Pradesh", "state", 26.8, 80.9, "Uttar Pradesh", ["उत्तर प्रदेश", "ਉੱਤਰ ਪ੍ਰਦੇਸ਼"]),
    ("Madhya Pradesh", "state", 23.5, 78.6, "Madhya Pradesh", ["मध्य प्रदेश", "ਮੱਧ ਪ੍ਰਦੇਸ਼"]),
    ("Jharkhand", "state", 23.6, 85.3, "Jharkhand", ["झारखंड", "ਝਾਰਖੰਡ"]),
    ("Chhattisgarh", "state", 21.3, 81.8, "Chhattisgarh", ["छत्तीसगढ़", "ਛੱਤੀਸਗੜ੍ਹ"]),
    ("Jammu and Kashmir", "state", 33.5, 75.0, "Jammu and Kashmir", ["Kashmir", "जम्मू कश्मीर", "कश्मीर", "ਜੰਮੂ ਕਸ਼ਮੀਰ", "ਕਸ਼ਮੀਰ"]),
    ("Ladakh", "state", 34.2, 77.6, "Ladakh", ["लद्दाख", "ਲੱਦਾਖ"]),
    ("Goa", "state", 15.3, 74.1, "Goa", ["गोवा", "ਗੋਆ"]),
    ("Sikkim", "state", 27.5, 88.5, "Sikkim", ["सिक्किम", "ਸਿੱਕਮ"]),
    ("Manipur", "state", 24.7, 93.9, "Manipur", ["मणिपुर", "ਮਣੀਪੁਰ"]),
    ("Meghalaya", "state", 25.5, 91.4, "Meghalaya", ["मेघालय", "ਮੇਘਾਲਿਆ"]),
    ("Arunachal Pradesh", "state", 28.2, 94.7, "Arunachal Pradesh", ["अरुणाचल प्रदेश", "ਅਰੁਣਾਚਲ ਪ੍ਰਦੇਸ਼"]),
]

PLACES: list[Place] = [
    Place(n, p, lat, lon, st, tuple([n, *al])) for (n, p, lat, lon, st, al) in _ROWS
]

_BY_NAME = {p.name.lower(): p for p in PLACES}


def get_place(name: str) -> Place | None:
    return _BY_NAME.get(name.lower())


# One compiled matcher per place, and a combined alias -> place lookup.
_ALIAS_TO_PLACE: dict[str, Place] = {}
for _p in PLACES:
    for _a in _p.aliases:
        _ALIAS_TO_PLACE[fold(_a)] = _p

_MATCHER = TermSet(list(_ALIAS_TO_PLACE.keys()))


def find_places(folded_text: str) -> list[tuple[Place, str, int]]:
    """Return (place, matched_alias, position) for every gazetteer hit, in text order."""
    found: list[tuple[Place, str, int]] = []
    seen: set[str] = set()
    for m in _MATCHER.find(folded_text):
        alias = m.group(0)
        place = _ALIAS_TO_PLACE.get(alias)
        if place and place.name not in seen:
            seen.add(place.name)
            found.append((place, alias, m.start()))
    return found
