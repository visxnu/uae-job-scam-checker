"""Find warning signs in a job message with plain, explainable rules.

Each rule is a sign from official UAE advice or common safety advice. A sign
means "check this first". It never proves that a message is a scam.
"""
import re
import unicodedata

from app.links import find_link_signs

MOHRE = "mohre"      # Ministry of Human Resources and Emiratisation warnings
GOVERNMENT = "u.ae"  # Official UAE government portal
GENERAL = "general"  # Common safety advice, not an official UAE rule

# id: (level, where the advice comes from)
SIGNS = {
    "pay_fee": ("high", MOHRE),
    "bank_details": ("high", MOHRE),
    "open_account": ("high", MOHRE),
    "move_money": ("high", MOHRE),
    "secret_code": ("high", GENERAL),
    "visit_visa_work": ("high", GOVERNMENT),
    "link_disguised": ("high", GENERAL),
    "chat_only": ("medium", MOHRE),
    "instant_job": ("medium", MOHRE),
    "easy_money": ("medium", MOHRE),
    "identity_papers": ("medium", MOHRE),
    "link_short": ("medium", GENERAL),
    "free_email": ("low", GENERAL),
    "pressure": ("low", GENERAL),
}
LEVELS = ["low", "medium", "high"]
MAX_QUOTES = 3

MONEY = r"(?:aed|dhs?|dirhams?|rs|inr|usd|[$₹])\.?"
AMOUNT = rf"(?:{MONEY}\s*\d[\d,]*|\d[\d,]*\s*{MONEY})"
NOT_SALARY = r"(?!.{0,30}\b(?:month|monthly|salary|annum|year|hour|basic)\b)"
ASK = r"\b(?:send|share|give|provide|submit|confirm|forward|tell|need|require|reply with|upload|e-?mail|whatsapp)\b"
FEE_KIND = (
    r"(?:registration|processing|visa|medical|training|security|application|documentation|document|"
    r"admin|offer letter|file|typing|insurance|interview|joining|uniform|refundable|service)"
)

PATTERNS = {
    "pay_fee": [
        r"\b(?:pay|paying|send|transfer|deposit|charge)\b.{0,40}?\b(?:fees?|charges|deposit|costs?)\b",
        rf"\b{FEE_KIND}\s+(?:fees?|charges?|deposit|costs?|amount)\b.{{0,30}}?(?:{MONEY}|\d)",
        rf"\bfees?\b.{{0,10}}?(?:\bof\b|\bis\b|:)\s*{MONEY}",
        r"\brefundable\b.{0,20}?\b(?:deposit|amount|fee)\b",
        rf"\b(?:pay|send|transfer|deposit)\s+(?:us\s+|me\s+|only\s+|just\s+|the\s+|an?\s+)*(?:amount of\s+)?"
        rf"{AMOUNT}{NOT_SALARY}",
        r"\b(?:fees?|charges|costs?)\b.{0,20}?\byou (?:have to|need to|must|should|will) (?:bear|pay|cover)\b",
        r"\b(?:reimburse|refund|repay) us\b",
        r"\b(?:commission|agency fee|service charge)\b.{0,60}?\b(?:paid|payable|pay)\b.{0,20}?\b(?:before|first|advance)\b",
        rf"\b(?:buy|purchase)\b.{{0,40}}?\b(?:from us|from our)\b.{{0,20}}?{AMOUNT}",
    ],
    "bank_details": [
        rf"{ASK}.{{0,50}}?\b(?:bank (?:account )?(?:details|information|info|number|statement)|"
        r"account (?:number|details)|iban|(?:(?:debit|credit|atm|bank) )?card (?:number|details)|"
        r"(?:debit|credit|atm) card|cvv)\b",
        r"\bwhat(?:'s| is) your (?:bank )?(?:account number|account details|iban)\b",
    ],
    "open_account": [
        r"\bopen(?:ing)?\b.{0,30}?\b(?:bank|savings|current) account\b",
        r"\bopen(?:ing)?\b.{0,20}?\baccount (?:in|under) your (?:own )?name\b",
    ],
    "move_money": [
        r"\b(?:receive|collect|accept)\b.{0,30}?\b(?:money|funds|payments?|transfers?)\b.{0,60}?"
        r"\b(?:transfer|send|forward|pass|withdraw|deposit)\s+"
        r"(?:it|them|money|funds|cash|the (?:money|rest|balance|amount|funds)|to (?:our|other|another))\b",
        r"\b(?:transfer|send|forward)\s+(?:the |this )?(?:money|funds|cash|it|payments?)\b.{0,20}?"
        r"\bto (?:our|other|another|different)\b",
        r"\b(?:receive|collect|accept)\s+(?!.{0,20}\bsalary\b).{0,40}?\b(?:in|into|to|through|using) "
        r"your (?:own |personal )?(?:bank )?account\b",
        r"\b(?:money|funds|cash|payments?)\b(?!.{0,20}\bsalary\b).{0,30}?\b(?:to|in|into) "
        r"your (?:own |personal )?(?:bank )?account\b",
        r"\b(?:money|funds|cash|payments?) will (?:come|be sent|be credited|arrive) (?:to|in|into) (?:you|your)\b",
        r"\bkeep(?:ing)? (?:a )?\d+ ?(?:%|percent)",
        r"\bwithdraw\s+(?:the |this )?(?:cash|money|funds)\b",
    ],
    "secret_code": [
        rf"{ASK}.{{0,40}}?\b(?:otp|one[- ]time (?:password|code)|pin|password|(?:verification|security|sms) code)\b",
        rf"{ASK}.{{0,40}}?\b(?:code|number) (?:that|which) (?:appears|comes|you (?:get|receive))\b",
        r"\b(?:3|three) digits (?:on|at) the back\b",
    ],
    "visit_visa_work": [
        r"\b(?:work|working|start|join|begin)\b.{0,40}?\b(?:on|with|under)\b.{0,12}?"
        r"\b(?:visit|tourist)\b.{0,10}?\bvisa\b",
        r"\b(?:visit|tourist) visa\b.{0,30}?\b(?:start|begin) (?:work|duty|the job)",
    ],
    "chat_only": [
        r"\b(?:whatsapp|telegram)(?: (?:message|chat|text)s?)? only\b",
        r"\bonly (?:on |via |through |by |use |contact (?:us )?(?:on )?)?(?:whatsapp|telegram)\b",
    ],
    "instant_job": [
        r"\b(?:no|without(?: any| an)?) (?:interviews?|screening)\b",
        r"\b(?:direct|instant) (?:joining|selection|hiring|job)\b",
        r"\b(?:100 ?% |full )?(?:guaranteed? (?:job|visa|placement)|(?:job|visa|placement) guaranteed?)\b",
    ],
    "easy_money": [
        r"\b(?:earn|make|income)\b.{0,25}?\d.{0,12}?\b(?:day|daily|hour|hourly)\b",
        r"\b(?:simple|easy) (?:online |home )?(?:tasks?|work|job)\b.{0,60}?\d",
        r"\b(?:earn|make)\b.{0,20}?\d.{0,25}?\b(?:from|at) home\b",
        r"\b(?:from|at) home\b.{0,30}?\b(?:earn|make)\b.{0,15}?\d",
        rf"{AMOUNT} (?:for|per) (?:each|every|one)? ?(?:review|like|task|video|click|order)\b",
        r"\blike (?:and subscribe|(?:youtube |social media )?(?:videos|posts|pages))\b",
        r"\bhigh (?:salary|pay|income)\b.{0,40}?\b(?:no|without) experience\b",
        r"\b(?:no|without) experience\b.{0,40}?\bhigh (?:salary|pay|income)\b",
    ],
    "identity_papers": [
        rf"{ASK}.{{0,40}}?\b(?:passport|emirates id|eid)\b",
    ],
    "free_email": [
        r"[\w.+-]+@(?:gmail|yahoo|hotmail|outlook|live|rediffmail|protonmail|icloud)\.\w[\w.]*\w",
    ],
    "pressure": [
        r"\b(?:today only|only today|last chance|hurry|limited (?:seats|slots|vacancies|places))\b",
        r"\b(?:pay|send|reply|respond|confirm|act)\b.{0,30}?\bwithin \w+ (?:hours?|minutes?)\b",
        r"\b(?:offer|job|seat|slot|visa) (?:expires|is gone|will be (?:cancelled|canceled|given to))\b",
        r"\b(?:final|last) reminder\b|\blast day to (?:pay|send|confirm)\b",
        r"\bonly \w+ (?:positions?|seats?|slots?|places?|vacanc(?:y|ies)) (?:left|remaining)\b",
        r"\b(?:decide|answer|pay|confirm|reply)\b.{0,20}?\b(?:in|within) (?:one|an|1|2|two) hours?\b",
    ],
}
RULES = {sign: [re.compile(p, re.I | re.S) for p in patterns] for sign, patterns in PATTERNS.items()}

# "We never charge a fee" is the opposite of a warning sign, so a match is
# dropped when one of these comes just before it or inside it.
NEGATION = re.compile(
    r"\b(?:no|not|never|nobody|without|avoid|beware|cannot|\w+n't|dont|(?:any|some)one)\b", re.I)
# "If you do not pay the fee, you lose the job" is still a demand.
THREAT = re.compile(r"\b(?:if you|unless|until)\b", re.I)
CLAUSE_BREAK = re.compile(r"[,;:()]\s|\s[-–—]\s|\b(?:but|and|just|only|then|because)\b", re.I)
WORDS_BEFORE = 5
EMPLOYER_PAYS_BEFORE = re.compile(
    r"\b(?:we|company|employer)(?: will| shall| also| fully)*\s*$"
    r"|\b(?:company|employer) will\b(?!.*\byou\b)[^,]*\band\s*$", re.I)
EMPLOYER_PAYS_AFTER = re.compile(
    r"\b(?:paid|covered|borne|provided|handled) by (?:the |our )?(?:company|employer|us)\b"
    r"|\bnot (?:required|needed|charged)\b", re.I)
AFTER_JOINING = re.compile(r"\b(?:after|once|when|upon|on) (?:you )?(?:join|joining|joined|start)\b", re.I)

SENTENCE_BREAK = re.compile(r"[.!?]+(?=\s|$)|\n\s*\n|\n(?=\s*[^a-z\s])")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
CHAT_APP = re.compile(r"\b(?:whatsapp|telegram)\b|\bwa\.me/|\bt\.me/", re.I)
WEBSITE = re.compile(r"(?:https?://|www\.)(?!wa\.me|t\.me|chat\.whatsapp)", re.I)
INVISIBLE = {"\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\u00ad"}
SAME = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "\u00a0": " "})


def clean(message):
    """Undo tricks such as invisible letters or 𝗯𝗼𝗹𝗱 text.

    Returns the plain text and, for each character, its place in the original,
    so that the page can highlight the words the person really pasted.
    """
    letters, places = [], []
    for place, letter in enumerate(message):
        if letter in INVISIBLE:
            continue
        plain = unicodedata.normalize("NFKC", letter.translate(SAME))
        if plain == " " and letters and letters[-1] == " ":
            continue
        letters.append(plain if len(plain) == 1 else letter)
        places.append(place)
    return "".join(letters), places


def sentences(text):
    start = 0
    for stop in SENTENCE_BREAK.finditer(text):
        yield start, text[start:stop.start()].replace("\n", " ")
        start = stop.end()
    yield start, text[start:].replace("\n", " ")


def is_harmless(sign, sentence, match):
    """True when the words are there but mean something normal."""
    before = CLAUSE_BREAK.split(sentence[:match.start()])[-1]
    near = " ".join(before.split()[-WORDS_BEFORE:])
    # "No interview" contains "no" on purpose, so only look before that sign.
    words = near if sign in ("instant_job", "easy_money") else f"{near} {match.group()}"
    if NEGATION.search(words) and not THREAT.search(before):
        return True
    if sign == "pay_fee":
        return bool(EMPLOYER_PAYS_BEFORE.search(sentence[:match.start()]) or EMPLOYER_PAYS_AFTER.search(sentence, match.start()))
    if sign == "pressure":
        return bool(re.search(r"\bwe\b", near, re.I))  # "We will reply within 24 hours"
    if sign == "open_account" and re.search(r"\b(?:customers?|clients?)\b", near, re.I):
        return True  # the work of a real bank job
    if sign in ("bank_details", "open_account", "identity_papers"):
        return bool(AFTER_JOINING.search(sentence))
    return False


def make_sign(sign, spans, found_by="rules"):
    level, source = SIGNS[sign]
    return {"id": sign, "level": level, "source": source, "found_by": found_by, "quotes": spans}


def find_signs(message):
    """Return the warning signs in a message, most serious first."""
    text, places = clean(message)
    found = {}

    def add(sign, start, end):
        first, last = places[start], places[end - 1] + 1
        spans = found.setdefault(sign, [])
        overlaps = any(first < s["end"] and s["start"] < last for s in spans)
        if len(spans) < MAX_QUOTES and not overlaps:
            spans.append({"start": first, "end": last, "text": message[first:last]})

    for offset, sentence in sentences(text):
        for sign, rules in RULES.items():
            for rule in rules:
                match = rule.search(sentence)
                while match:
                    if is_harmless(sign, sentence, match):
                        # A later word in the same sentence may still be a demand.
                        match = rule.search(sentence, match.start() + 1)
                    else:
                        add(sign, offset + match.start(), offset + match.end())
                        match = rule.search(sentence, match.end())

    app = CHAT_APP.search(text)
    if app and "chat_only" not in found and not EMAIL.search(text) and not WEBSITE.search(text):
        add("chat_only", app.start(), app.end())
    for sign, start, end in find_link_signs(text):
        add(sign, start, end)

    signs = [make_sign(sign, spans) for sign, spans in found.items()]
    return sort_signs(signs)


def sort_signs(signs):
    return sorted(signs, key=lambda s: -LEVELS.index(s["level"]))


def overall_level(signs):
    """The most serious sign decides. "none" means nothing found, not safe."""
    return max((s["level"] for s in signs), key=LEVELS.index, default="none")


def is_mostly_english_letters(message):
    """The rules only read English, so other scripts need an honest warning."""
    letters = [c for c in clean(message)[0] if c.isalpha()]
    return not letters or sum(c.isascii() for c in letters) / len(letters) >= 0.7
