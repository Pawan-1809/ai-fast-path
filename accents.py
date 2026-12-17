"""Editorial accents: the hero line for each day, and the spans worth marking.

Every string below is copied verbatim out of that day's own lesson text. Nothing
here is new writing: the build checks that each span still exists and fails
loudly if a lesson edit drops one, so a highlight can never quietly land on the
wrong words.

tones:  teal  = the technical point
        amber = the warning, or the thing people get wrong
"""

HERO = {
    1: "LLM API koi jaadu nahi, ek function hai: andar text daalo, bahar text aata hai.",
    2: "System prompt hi product ka asli behaviour hai. Ek hi model, do system prompts, do bilkul alag products.",
    3: "Isliye schema-constrained output use karte hain: tum ek schema dete ho, API output ko usi shape me generate karta hai.",
    4: "Raat 11 baje code crash hona do tarah ka hota hai: tumhari galti, aur duniya ki galti. Farq karo.",
    5: "Isliye chunk karte hain: page ka text, ~800 characters ke tukdon me, 200 character overlap ke saath, aur har chunk me uska page number.",
    6: "Yahi difference hai \"model ne kuch bol diya\" aur \"model ne document se jawab diya\" me.",
    7: "Project tab khatam nahi hota jab tumhare laptop pe chalta hai. Tab hota hai jab koi ajnabi clone karke chala le.",
}

MARKS = {
    1: [
        ("model ko tumhara naam yaad nahi rehta", "teal"),
        ("Input tokens aur output tokens alag rate pe gine jate hain", "amber"),
        ("inhi do baaton se nikalta hai", "teal"),
        ("`.gitignore` me `.env` sabse pehli line", "amber"),
    ],
    2: [
        ("`system_instruction` = model ko shuru me diya gaya brief", "teal"),
        ("Gemini 4 ise ignore karta hai", "amber"),
        ("thinking level seedha paise aur latency se juda hai", "teal"),
    ],
    3: [
        ("schema-constrained output use karte hain", "teal"),
        ("kabhi field ka naam badal deta hai", "amber"),
        ("Ek bhi extra bracket poora feature tod deta hai", "amber"),
        ("missing field pe `None`", "teal"),
    ],
    4: [
        ("Retry mat karo, message padho", "amber"),
        ("Inhi pe retry karo, badhte wait ke saath", "teal"),
        ("besan khatam hai to line me khade rehna bewakoofi hai", "amber"),
        ("traceback dikhta hai ya", "teal"),
    ],
    5: [
        ("PDF text file nahi hai. Wo layout hai: text boxes, positions, fonts.", "teal"),
        ("bhejna sasta nahi", "amber"),
        ("sentence page ke kinare pe na kat jaye", "teal"),
    ],
    6: [
        ("pehle sasta filter, phir model", "teal"),
        ("sirf inme se jawab do, aur jis page se liya wo batao", "teal"),
        ("Citation ke bina answer interview me bhi kamzor lagta hai, product me bhi", "amber"),
    ],
    7: [
        ("Tab hota hai jab koi ajnabi clone karke chala le", "teal"),
        ("README hi tumhara pehla interview hai", "amber"),
        ("Nahi chala to README galat hai, code nahi", "teal"),
    ],
}


def marks_for(day, text):
    """Marks that actually appear in this day's text, checked for verbatim match."""
    found = []
    for span, tone in MARKS.get(day, []):
        if span in text:
            found.append((span, tone))
    return found


def missing(day, text):
    """Spans configured for this day that no longer appear in its text."""
    return [s for s, _ in MARKS.get(day, []) if s not in text]
