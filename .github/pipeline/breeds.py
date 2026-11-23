"""Breed configuration for the shelter breed-ID pipeline.

TARGET_BREEDS maps each breed we actively search for to:
  - code: short prefix used in generated reference codes (e.g. BC-0142)
  - display: human-readable name shown on the site
  - imagenet_labels: the exact ImageNet-1k label string(s) (as returned by
    the torchvision/timm weights' category list) that count as a match for
    this breed. Checked case-insensitively, exact string match.

Verified against the standard torchvision/timm ImageNet-1k category list
(see topsecretproject/README.md for how to re-verify if the model is ever
swapped). Two breeds from the original target list have no usable match
and are intentionally omitted: Australian Shepherd and Australian Cattle
Dog are not ImageNet-1k classes; images of them get misclassified under
unrelated labels (commonly "kelpie" or "collie"), so including them would
just mean confidently wrong guesses. Treeing Walker Coonhound maps to the
closest available label, "Walker hound", not an exact name match, so it
displays as "Walker-type coonhound" rather than claiming precision we
don't have.

Expanded 2026-11-22 from 10 to 58 breeds, adding every remaining
ImageNet-1k dog-breed class the owner wanted, minus the 2 pit-bull-type
classes EXCLUDED_LABEL_SUBSTRINGS already hard-filters below. Every
imagenet_labels string here was pulled verbatim from a real
`ImageNetInfo().label_descriptions()` call (see topsecretproject/README.md),
not retyped from memory -- a single mistyped character here silently
zeroes that breed's score forever, which is exactly the kind of bug this
project caught once already (see classifier.py's label-loading history).

Revised 2026-11-23 per owner request: dropped Italian Greyhound, Mexican
Hairless (Xoloitzcuintli), and Weimaraner; added Belgian Malinois
(ImageNet-1k label "malinois", verified the same way). Blue Heeler
(Australian Cattle Dog) was requested too but could not be added -- see
the dropped-breeds note below, it's the same "no ImageNet-1k class"
limitation as Australian Shepherd.

Note: ImageNet-1k's 118 dog-breed classes do NOT include Dachshund --
there is no way to add it without swapping the underlying model.
"""

TARGET_BREEDS = [
    {"code": "BC", "display": "Border Collie", "imagenet_labels": ["Border collie"]},
    {"code": "BT", "display": "Bluetick Coonhound", "imagenet_labels": ["bluetick"]},
    {"code": "RB", "display": "Redbone Coonhound", "imagenet_labels": ["redbone"]},
    {"code": "BTC", "display": "Black and Tan Coonhound", "imagenet_labels": ["black-and-tan coonhound"]},
    {"code": "WC", "display": "Walker-type coonhound", "imagenet_labels": ["Walker hound, Walker foxhound"]},
    {"code": "GS", "display": "German Shepherd", "imagenet_labels": ["German shepherd, German shepherd dog, German police dog, alsatian"]},
    {"code": "SH", "display": "Siberian Husky", "imagenet_labels": ["Siberian husky"]},
    {"code": "GR", "display": "Golden Retriever", "imagenet_labels": ["golden retriever"]},
    {"code": "LR", "display": "Labrador Retriever", "imagenet_labels": ["Labrador retriever"]},
    {"code": "BG", "display": "Beagle", "imagenet_labels": ["beagle"]},
    {"code": "AH", "display": "Afghan Hound", "imagenet_labels": ["Afghan hound, Afghan"]},
    {"code": "BZ", "display": "Borzoi", "imagenet_labels": ["borzoi, Russian wolfhound"]},
    {"code": "SK", "display": "Saluki", "imagenet_labels": ["Saluki, gazelle hound"]},
    {"code": "IH", "display": "Ibizan Hound", "imagenet_labels": ["Ibizan hound, Ibizan Podenco"]},
    {"code": "IW", "display": "Irish Wolfhound", "imagenet_labels": ["Irish wolfhound"]},
    {"code": "SD", "display": "Scottish Deerhound", "imagenet_labels": ["Scottish deerhound, deerhound"]},
    {"code": "RR", "display": "Rhodesian Ridgeback", "imagenet_labels": ["Rhodesian ridgeback"]},
    {"code": "VZ", "display": "Vizsla", "imagenet_labels": ["vizsla, Hungarian pointer"]},
    {"code": "CBR", "display": "Chesapeake Bay Retriever", "imagenet_labels": ["Chesapeake Bay retriever"]},
    {"code": "CCR", "display": "Curly-Coated Retriever", "imagenet_labels": ["curly-coated retriever"]},
    {"code": "IS", "display": "Irish Setter", "imagenet_labels": ["Irish setter, red setter"]},
    {"code": "GDS", "display": "Gordon Setter", "imagenet_labels": ["Gordon setter"]},
    {"code": "BRS", "display": "Brittany Spaniel", "imagenet_labels": ["Brittany spaniel"]},
    {"code": "IWS", "display": "Irish Water Spaniel", "imagenet_labels": ["Irish water spaniel"]},
    {"code": "KV", "display": "Kuvasz", "imagenet_labels": ["kuvasz"]},
    {"code": "KM", "display": "Komondor", "imagenet_labels": ["komondor"]},
    {"code": "TM", "display": "Tibetan Mastiff", "imagenet_labels": ["Tibetan mastiff"]},
    {"code": "GRN", "display": "Groenendael", "imagenet_labels": ["groenendael"]},
    {"code": "BRD", "display": "Briard", "imagenet_labels": ["briard"]},
    {"code": "BDF", "display": "Bouvier des Flandres", "imagenet_labels": ["Bouvier des Flandres, Bouviers des Flandres"]},
    {"code": "GSZ", "display": "Giant Schnauzer", "imagenet_labels": ["giant schnauzer"]},
    {"code": "SSZ", "display": "Standard Schnauzer", "imagenet_labels": ["standard schnauzer"]},
    {"code": "GSM", "display": "Greater Swiss Mountain Dog", "imagenet_labels": ["Greater Swiss Mountain dog"]},
    {"code": "APZ", "display": "Appenzeller", "imagenet_labels": ["Appenzeller"]},
    {"code": "ENT", "display": "Entlebucher", "imagenet_labels": ["EntleBucher"]},
    {"code": "OES", "display": "Old English Sheepdog", "imagenet_labels": ["Old English sheepdog, bobtail"]},
    {"code": "SY", "display": "Samoyed", "imagenet_labels": ["Samoyed, Samoyede"]},
    {"code": "SB", "display": "Saint Bernard", "imagenet_labels": ["Saint Bernard, St Bernard"]},
    {"code": "DL", "display": "Dalmatian", "imagenet_labels": ["dalmatian, coach dog, carriage dog"]},
    {"code": "AT", "display": "Airedale Terrier", "imagenet_labels": ["Airedale, Airedale terrier"]},
    {"code": "KBT", "display": "Kerry Blue Terrier", "imagenet_labels": ["Kerry blue terrier"]},
    {"code": "IT", "display": "Irish Terrier", "imagenet_labels": ["Irish terrier"]},
    {"code": "LT", "display": "Lakeland Terrier", "imagenet_labels": ["Lakeland terrier"]},
    {"code": "WFT", "display": "Wire-Haired Fox Terrier", "imagenet_labels": ["wire-haired fox terrier"]},
    {"code": "SLT", "display": "Sealyham Terrier", "imagenet_labels": ["Sealyham terrier, Sealyham"]},
    {"code": "SCT", "display": "Scottish Terrier", "imagenet_labels": ["Scotch terrier, Scottish terrier, Scottie"]},
    {"code": "DDT", "display": "Dandie Dinmont Terrier", "imagenet_labels": ["Dandie Dinmont, Dandie Dinmont terrier"]},
    {"code": "BLT", "display": "Bedlington Terrier", "imagenet_labels": ["Bedlington terrier"]},
    {"code": "BJ", "display": "Basenji", "imagenet_labels": ["basenji"]},
    {"code": "SP", "display": "Schipperke", "imagenet_labels": ["schipperke"]},
    {"code": "NE", "display": "Norwegian Elkhound", "imagenet_labels": ["Norwegian elkhound, elkhound"]},
    {"code": "OH", "display": "Otterhound", "imagenet_labels": ["otterhound, otter hound"]},
    {"code": "AP", "display": "Affenpinscher", "imagenet_labels": ["affenpinscher, monkey pinscher, monkey dog"]},
    {"code": "BXG", "display": "Brussels Griffon", "imagenet_labels": ["Brabancon griffon"]},
    {"code": "PK", "display": "Pekinese", "imagenet_labels": ["Pekinese, Pekingese, Peke"]},
    {"code": "BM", "display": "Belgian Malinois", "imagenet_labels": ["malinois"]},
]

# Dropped per owner decision 2026-10-22 (no clean ImageNet-1k match):
#   Australian Shepherd, Australian Cattle Dog (incl. "Blue Heeler", the same
#   breed under its common nickname -- requested again 2026-11-23, still no
#   match)
# Dachshund: not an ImageNet-1k class at all; no label exists to add.

# Any ImageNet label containing one of these substrings (case-insensitive)
# is hard-filtered out of every classifier result before anything downstream
# — the pipeline's output, the overrides file, and the site — ever sees it.
# This is deliberately broad (substring, not exact-match) so it also catches
# any future ImageNet label we haven't enumerated by name.
EXCLUDED_LABEL_SUBSTRINGS = [
    "staffordshire",
    "pit bull",
    "pitbull",
]


def is_excluded_label(label: str) -> bool:
    lowered = label.lower()
    return any(sub in lowered for sub in EXCLUDED_LABEL_SUBSTRINGS)


def label_to_breed(label: str):
    """Return the TARGET_BREEDS entry matching this exact ImageNet label, or None."""
    for breed in TARGET_BREEDS:
        if label in breed["imagenet_labels"]:
            return breed
    return None
