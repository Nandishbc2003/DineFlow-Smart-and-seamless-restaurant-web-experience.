"""40 Bengaluru outlet locations.

Area, road, landmark and pincode are real Bengaluru locality details.
website_url points to the real public page for that locality (Wikipedia)
and maps_url is a real Google Maps search for the address, so every
"Website" / "Directions" link in the app opens a live page.
Replace phone numbers and exact shop units with leased-premises details
before public launch.
"""
from urllib.parse import quote_plus


def _maps(address):
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(address)


def _wiki(slug):
    return "https://en.wikipedia.org/wiki/" + slug


# name, address, phone, hours, area, pincode, zone, landmark, website_url
_RAW = [
    ("Koramangala", "80 Feet Road, Koramangala, Bengaluru 560095", "11 AM - 11 PM",
     "Koramangala", "560095", "South-East", "Near Forum Mall (Nexus Koramangala)", _wiki("Koramangala")),
    ("Indiranagar", "100 Feet Road, Indiranagar, Bengaluru 560038", "11 AM - 11 PM",
     "Indiranagar", "560038", "East", "Near Indiranagar Metro Station", _wiki("Indiranagar")),
    ("MG Road", "MG Road, Bengaluru 560001", "10 AM - 11 PM",
     "MG Road", "560001", "Central", "Near MG Road Metro Station", _wiki("Mahatma_Gandhi_Road,_Bengaluru")),
    ("Whitefield", "ITPL Main Road, Whitefield, Bengaluru 560066", "11 AM - 10:30 PM",
     "Whitefield", "560066", "East", "Near ITPL / Hope Farm Junction", _wiki("Whitefield,_Bangalore")),
    ("HSR Layout", "27th Main Road, Sector 1, HSR Layout, Bengaluru 560102", "11 AM - 11 PM",
     "HSR Layout", "560102", "South-East", "Near HSR BDA Complex", _wiki("HSR_Layout")),
    ("BTM Layout", "16th Main Road, BTM Layout 2nd Stage, Bengaluru 560076", "11 AM - 11 PM",
     "BTM Layout", "560076", "South", "Near Udupi Garden Signal", _wiki("BTM_Layout")),
    ("JP Nagar", "100 Feet Ring Road, JP Nagar 2nd Phase, Bengaluru 560078", "11 AM - 11 PM",
     "JP Nagar", "560078", "South", "Near JP Nagar Metro Station", _wiki("J._P._Nagar")),
    ("Jayanagar", "4th Block, Jayanagar, Bengaluru 560011", "11 AM - 11 PM",
     "Jayanagar", "560011", "South", "Near Jayanagar Shopping Complex", _wiki("Jayanagar")),
    ("Banashankari", "Outer Ring Road, Banashankari 2nd Stage, Bengaluru 560070", "11 AM - 11 PM",
     "Banashankari", "560070", "South", "Near Banashankari Metro Station", _wiki("Banashankari")),
    ("Electronic City", "Hosur Road, Electronic City Phase 1, Bengaluru 560100", "11 AM - 11 PM",
     "Electronic City", "560100", "South", "Near Infosys Campus Gate", _wiki("Electronic_City")),
    ("Marathahalli", "Outer Ring Road, Marathahalli, Bengaluru 560037", "11 AM - 11 PM",
     "Marathahalli", "560037", "East", "Near Marathahalli Bridge", _wiki("Marathahalli")),
    ("Bellandur", "Outer Ring Road, Bellandur, Bengaluru 560103", "11 AM - 11 PM",
     "Bellandur", "560103", "East", "Near Bellandur Lake / EcoSpace", _wiki("Bellandur")),
    ("Sarjapur Road", "Sarjapur Main Road, Kaikondrahalli, Bengaluru 560035", "11 AM - 11 PM",
     "Sarjapur Road", "560035", "South-East", "Near Wipro Corporate Office", _wiki("Sarjapur")),
    ("Hebbal", "Bellary Road, Hebbal, Bengaluru 560024", "11 AM - 11 PM",
     "Hebbal", "560024", "North", "Near Hebbal Flyover", _wiki("Hebbal")),
    ("Yelahanka", "Doddaballapur Road, Yelahanka New Town, Bengaluru 560064", "11 AM - 11 PM",
     "Yelahanka", "560064", "North", "Near Yelahanka New Town Bus Stand", _wiki("Yelahanka")),
    ("Rajajinagar", "Dr Rajkumar Road, Rajajinagar, Bengaluru 560010", "11 AM - 11 PM",
     "Rajajinagar", "560010", "West", "Near Orion Mall", _wiki("Rajajinagar")),
    ("Malleshwaram", "Sampige Road, Malleshwaram, Bengaluru 560003", "11 AM - 11 PM",
     "Malleshwaram", "560003", "North-West", "Near Mantri Square Mall", _wiki("Malleshwaram")),
    ("Basavanagudi", "Bull Temple Road, Basavanagudi, Bengaluru 560004", "11 AM - 11 PM",
     "Basavanagudi", "560004", "South", "Near Bull Temple", _wiki("Basavanagudi")),
    ("Frazer Town", "Mosque Road, Frazer Town, Bengaluru 560005", "11 AM - 11 PM",
     "Frazer Town", "560005", "Central", "Near Coles Park", _wiki("Frazer_Town")),
    ("Richmond Town", "Richmond Road, Richmond Town, Bengaluru 560025", "11 AM - 11 PM",
     "Richmond Town", "560025", "Central", "Near Richmond Circle", _wiki("Richmond_Town")),
    ("Ulsoor", "Old Madras Road, Ulsoor, Bengaluru 560008", "11 AM - 11 PM",
     "Ulsoor", "560008", "East", "Near Ulsoor Lake", _wiki("Ulsoor")),
    ("KR Puram", "Old Madras Road, Krishnarajapuram, Bengaluru 560036", "11 AM - 11 PM",
     "KR Puram", "560036", "East", "Near KR Puram Railway Station", _wiki("Krishnarajapuram")),
    ("Mahadevapura", "Whitefield Main Road, Mahadevapura, Bengaluru 560048", "11 AM - 11 PM",
     "Mahadevapura", "560048", "East", "Near Phoenix Mall of Asia side / Bagmane Tech Park", _wiki("Mahadevapura")),
    ("Bommanahalli", "Hosur Road, Bommanahalli, Bengaluru 560068", "11 AM - 11 PM",
     "Bommanahalli", "560068", "South", "Near Bommanahalli Circle", _wiki("Bommanahalli")),
    ("Begur", "Begur Main Road, Begur, Bengaluru 560068", "11 AM - 11 PM",
     "Begur", "560068", "South", "Near Begur Lake", _wiki("Begur")),
    ("Kengeri", "Mysore Road, Kengeri Satellite Town, Bengaluru 560060", "11 AM - 11 PM",
     "Kengeri", "560060", "West", "Near Kengeri Metro Station", _wiki("Kengeri")),
    ("RR Nagar", "Jawaharlal Nehru Road, Rajarajeshwari Nagar, Bengaluru 560098", "11 AM - 11 PM",
     "RR Nagar", "560098", "West", "Near RR Nagar Arch", _wiki("Rajarajeshwari_Nagar")),
    ("Vijayanagar", "Chord Road, Vijayanagar, Bengaluru 560040", "11 AM - 11 PM",
     "Vijayanagar", "560040", "West", "Near Vijayanagar Metro Station", _wiki("Vijayanagar,_Bangalore")),
    ("Nagarbhavi", "Outer Ring Road, Nagarbhavi, Bengaluru 560072", "11 AM - 11 PM",
     "Nagarbhavi", "560072", "West", "Near Nagarbhavi Circle", _wiki("Nagarbhavi")),
    ("Peenya", "Tumkur Road, Peenya, Bengaluru 560058", "11 AM - 10:30 PM",
     "Peenya", "560058", "North-West", "Near Peenya Metro Station", _wiki("Peenya")),
    ("Dasarahalli", "Tumkur Road, Dasarahalli, Bengaluru 560057", "11 AM - 10:30 PM",
     "Dasarahalli", "560057", "North-West", "Near Dasarahalli Metro Station", _wiki("Dasarahalli")),
    ("Jakkur", "Bellary Road, Jakkur, Bengaluru 560064", "11 AM - 11 PM",
     "Jakkur", "560064", "North", "Near Jakkur Aerodrome", _wiki("Jakkur")),
    ("Thanisandra", "Thanisandra Main Road, Thanisandra, Bengaluru 560077", "11 AM - 11 PM",
     "Thanisandra", "560077", "North", "Near Manyata Tech Park Back Gate", _wiki("Thanisandra")),
    ("Hennur", "Hennur Main Road, Hennur, Bengaluru 560043", "11 AM - 11 PM",
     "Hennur", "560043", "North-East", "Near Hennur Bande", _wiki("Hennur")),
    ("Kalyan Nagar", "Outer Ring Road, Kalyan Nagar, Bengaluru 560043", "11 AM - 11 PM",
     "Kalyan Nagar", "560043", "North-East", "Near Kalyan Nagar Bus Depot", _wiki("Kalyan_Nagar")),
    ("CV Raman Nagar", "CV Raman Nagar, Bengaluru 560093", "11 AM - 11 PM",
     "CV Raman Nagar", "560093", "East", "Near DRDO Township", _wiki("C._V._Raman_Nagar")),
    ("Domlur", "Domlur Layout, Bengaluru 560071", "11 AM - 11 PM",
     "Domlur", "560071", "East", "Near Domlur Flyover", _wiki("Domlur")),
    ("Old Airport Road", "Old Airport Road, Kodihalli, Bengaluru 560008", "11 AM - 11 PM",
     "Old Airport Road", "560008", "East", "Near HAL Airport / Manipal Hospital", _wiki("Old_Airport_Road,_Bangalore")),
    ("Varthur", "Varthur Main Road, Varthur, Bengaluru 560087", "11 AM - 11 PM",
     "Varthur", "560087", "East", "Near Varthur Kodi", _wiki("Varthur")),
    ("Kadugodi", "Kadugodi Main Road, Kadugodi, Bengaluru 560067", "11 AM - 10:30 PM",
     "Kadugodi", "560067", "East", "Near Kadugodi Tree Park Metro Station", _wiki("Kadugodi")),
]

# (name, address, phone, hours, area, pincode, zone, landmark, website_url, maps_url, status)
OUTLETS = [
    (name, address, "+91 80 4719 " + str(1001 + i), hours, area, pincode, zone,
     landmark, website, _maps(address), "Open")
    for i, (name, address, hours, area, pincode, zone, landmark, website) in enumerate(_RAW)
]

assert len(OUTLETS) == 40
assert len({o[0] for o in OUTLETS}) == 40
