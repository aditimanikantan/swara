"""20 Carnatic ragas. Scales and songs are data: edit this file to fix or add one.

A song marked with a leading "?" was not confirmed against a web source, so the
app shows it as "please check".
"""


def _raga(name, arohanam, avarohanam, songs, aliases=(), gamaka=False):
    listed = []
    for entry in songs:
        title, composer = entry.lstrip("?").split("|")
        listed.append({"title": title, "composer": composer, "checked": not entry.startswith("?")})
    return {"name": name, "arohanam": arohanam.split(), "avarohanam": avarohanam.split(),
            "songs": listed, "aliases": (name, *aliases), "gamaka": gamaka}


_ALL = [
    _raga("Mayamalavagowla", "S R1 G3 M1 P D1 N3 S'", "S' N3 D1 P M1 G3 R1 S",
          ["Tulasidala|Tyagaraja", "Vidulaku Mrokkeda|Tyagaraja", "Sri Nathadi Guruguho|Muthuswami Dikshitar"],
          aliases=("Mayamalavagaula",)),
    _raga("Shankarabharanam", "S R2 G3 M1 P D2 N3 S'", "S' N3 D2 P M1 G3 R2 S",
          ["Swara Raga Sudha|Tyagaraja", "Enduku Peddala|Tyagaraja", "?Akshaya Linga Vibho|Muthuswami Dikshitar"],
          gamaka=True),
    _raga("Kalyani", "S R2 G3 M2 P D2 N3 S'", "S' N3 D2 P M2 G3 R2 S",
          ["?Nidhi Chala Sukhama|Tyagaraja", "?Kamalambam Bhajare|Muthuswami Dikshitar",
           "?Himadri Suthe|Syama Sastri"]),
    _raga("Kharaharapriya", "S R2 G2 M1 P D2 N2 S'", "S' N2 D2 P M1 G2 R2 S",
          ["Chakkani Raja|Tyagaraja", "Pakkala Nilabadi|Tyagaraja", "Rama Nee Samanamevaru|Tyagaraja"]),
    _raga("Todi", "S R1 G2 M1 P D1 N2 S'", "S' N2 D1 P M1 G2 R1 S",
          ["Thaye Yashoda|Oothukkadu Venkata Kavi", "Era Napai (varnam)|Patnam Subramania Iyer",
           "Sami Ninne (varnam)|Kothavasal Venkatarama Iyer"], aliases=("Hanumatodi",), gamaka=True),
    _raga("Mohanam", "S R2 G3 P D2 S'", "S' D2 P G3 R2 S",
          ["Vara Veena (geetam)|Traditional", "Nannu Palimpa|Tyagaraja", "?Kapali|Papanasam Sivan"]),
    _raga("Hamsadhwani", "S R2 G3 P N3 S'", "S' N3 P G3 R2 S",
          ["Vatapi Ganapatim|Muthuswami Dikshitar", "Raghunayaka|Tyagaraja", "Gajavadana Beduve|Purandara Dasa"],
          aliases=("Hamsadhvani",)),
    _raga("Hindolam", "S G2 M1 D1 N2 S'", "S' N2 D1 M1 G2 S",
          ["Samajavaragamana|Tyagaraja", "Mamavatu Sri Saraswati|Mysore Vasudevachar",
           "Padmanabha Pahi|Swati Tirunal"]),
    _raga("Abhogi", "S R2 G2 M1 D2 S'", "S' D2 M1 G2 R2 S",
          ["Nannu Brova|Tyagaraja", "Evvari Bodhana (varnam)|Patnam Subramania Iyer",
           "Sri Lakshmi Varaham|Muthuswami Dikshitar"]),
    _raga("Madhyamavati", "S R2 M1 P N2 S'", "S' N2 P M1 R2 S",
          ["Rama Katha Sudha|Tyagaraja", "?Vinayakuni|Tyagaraja", "?Palinchu Kamakshi|Syama Sastri"]),
    _raga("Shuddha Saveri", "S R2 M1 P D2 S'", "S' D2 P M1 R2 S",
          ["Darini Telusukonti|Tyagaraja", "Analekara (geetam)|Purandara Dasa",
           "Taye Tripura Sundari|Periyasaami Thooran"]),
    _raga("Shuddha Dhanyasi", "S G2 M1 P N2 S'", "S' N2 P M1 G2 S",
          ["Enta Nerchina|Tyagaraja", "Himagiri Tanaye|Muthiah Bhagavatar",
           "?Subramanyena|Muthuswami Dikshitar"]),
    _raga("Kambhoji", "S R2 G3 M1 P D2 S'", "S' N2 D2 P M1 G3 R2 S",
          ["Kana Kan Kodi|Papanasam Sivan", "?O Rangasayee|Tyagaraja",
           "?Sri Subramanyaya Namaste|Muthuswami Dikshitar"], aliases=("Kambodhi",), gamaka=True),
    _raga("Bhairavi", "S R2 G2 M1 P D2 N2 S'", "S' N2 D1 P M1 G2 R2 S",
          ["Kamakshi (swarajati)|Syama Sastri", "Viriboni (varnam)|Pacchimiriyam Adiyappayya",
           "Upacharamu Jesevaru|Tyagaraja"], gamaka=True),
    _raga("Arabhi", "S R2 M1 P D2 S'", "S' N3 D2 P M1 G3 R2 S",
          ["Sadhinchane|Tyagaraja", "Nada Sudha Rasa|Tyagaraja", "Pahi Parvata Nandini|Swati Tirunal"]),
    _raga("Bilahari", "S R2 G3 P D2 S'", "S' N3 D2 P M1 G3 R2 S",
          ["Dorakuna Ituvanti|Tyagaraja", "Na Jeevadhara|Tyagaraja", "Ra Ra Venu (swarajati)|Traditional"]),
    _raga("Pantuvarali", "S R1 G3 M2 P D1 N3 S'", "S' N3 D1 P M2 G3 R1 S",
          ["Raghuvara Nannu|Tyagaraja", "Shambho Mahadeva|Tyagaraja", "Ramanatham Bhajeham|Muthuswami Dikshitar"],
          aliases=("Kamavardhini",), gamaka=True),
    _raga("Sriranjani", "S R2 G2 M1 D2 N2 S'", "S' N2 D2 M1 G2 R2 S",
          ["Marubalka|Tyagaraja", "Brochevarevare|Tyagaraja", "Sogasuga Mridanga Talamu|Tyagaraja"]),
    _raga("Shanmukhapriya", "S R2 G2 M2 P D1 N2 S'", "S' N2 D1 P M2 G2 R2 S",
          ["Vaddane Vaaru|Tyagaraja", "Marivere Dikkevarayya|Patnam Subramania Iyer",
           "Siddhi Vinayakam|Muthuswami Dikshitar"]),
    _raga("Saveri", "S R1 M1 P D1 S'", "S' N3 D1 P M1 G3 R1 S",
          ["Sankari Sankuru (swarajati)|Syama Sastri", "Sarasuda (varnam)|Kothavasal Venkatarama Iyer",
           "Sri Rajagopala|Muthuswami Dikshitar"], gamaka=True),
]

RAGAS = {r["name"]: r for r in _ALL}


def _sound(text: str) -> str:
    """Forgive spelling and speech-recognition variants: drop h, spaces, doubles."""
    out = ""
    for ch in text.lower():
        if ch.isascii() and ch.isalpha() and ch != "h" and ch != out[-1:]:
            out += ch
    return out


def find_in(text: str):
    """Name of the raga mentioned in the text, preferring the longest match."""
    heard = _sound(text)
    hits = [(len(_sound(a)), r["name"]) for r in _ALL for a in r["aliases"] if _sound(a) in heard]
    return max(hits)[1] if hits else None
