from dataclasses import dataclass


@dataclass(frozen=True)
class SeedReviewer:
    username: str
    full_name: str
    city: str
    province: str
    address: str = ""


@dataclass(frozen=True)
class SeedReview:
    sku: str
    username: str
    rating: int
    body: str
    days_ago: int
    photo_ids: tuple[str, ...] = ()
    liked_by: tuple[str, ...] = ()
    reply: str = ""


CUSTOMER_PASSWORD = "customer123"

REVIEWERS = (
    SeedReviewer(
        "geo.geneblaza",
        "Geo Geneblaza",
        "Bacolod City",
        "Negros Occidental",
        "Mansilingan",
    ),
    SeedReviewer(
        "christian.ingan",
        "Christian Joseph Ingan",
        "Bacolod City",
        "Negros Occidental",
        "Mansilingan",
    ),
    SeedReviewer(
        "joel.apostol", "Joel Hans Apostol", "Manapla", "Negros Occidental", "Manapla"
    ),
    SeedReviewer(
        "kim.lacson", "Kim Lacson", "Sagay City", "Negros Occidental", "Sagay City"
    ),
    SeedReviewer(
        "martus.david", "Martus David", "Bacolod City", "Negros Occidental", "Alijis"
    ),
    SeedReviewer(
        "patrick.leuterio",
        "Patrick Leuterio",
        "Bacolod City",
        "Negros Occidental",
        "Taculing",
    ),
    SeedReviewer(
        "resty.aguado",
        "Resty Aguado",
        "Bacolod City",
        "Negros Occidental",
        "Brgy. Banago",
    ),
    SeedReviewer(
        "angelo.dizon",
        "Angelo Dizon",
        "Bacolod City",
        "Negros Occidental",
        "Brgy. Villamonte",
    ),
    SeedReviewer(
        "mika.santillan",
        "Mika Santillan",
        "Talisay City",
        "Negros Occidental",
        "Brgy. Zone 12",
    ),
    SeedReviewer(
        "dennis.tupas",
        "Dennis Tupas",
        "Silay City",
        "Negros Occidental",
        "Brgy. Guinhalaran",
    ),
    SeedReviewer(
        "jessa.villanueva",
        "Jessa Villanueva",
        "Bacolod City",
        "Negros Occidental",
        "Brgy. Mandalagan",
    ),
    SeedReviewer(
        "mark.gatchalian",
        "Mark Gatchalian",
        "Bago City",
        "Negros Occidental",
        "Brgy. Poblacion",
    ),
    SeedReviewer(
        "alexander.hamilton",
        "Alexander Hamilton",
        "New York",
        "New York",
        "Grange Estate, Harlem Heights",
    ),
    SeedReviewer(
        "aaron.burr",
        "Aaron Burr",
        "New York",
        "New York",
        "Richmond Hill House, Manhattan",
    ),
    SeedReviewer(
        "eliza.schuyler",
        "Eliza Schuyler Hamilton",
        "Albany",
        "New York",
        "Schuyler Mansion, Clinton Street",
    ),
    SeedReviewer(
        "angelica.schuyler",
        "Angelica Schuyler Church",
        "Albany",
        "New York",
        "Schuyler Mansion, Clinton Street",
    ),
    SeedReviewer(
        "peggy.schuyler",
        "Peggy Schuyler",
        "Albany",
        "New York",
        "Schuyler Mansion, Clinton Street",
    ),
    SeedReviewer(
        "george.washington",
        "George Washington",
        "Fairfax County",
        "Virginia",
        "Mount Vernon Estate",
    ),
    SeedReviewer(
        "marquis.lafayette", "Marquis de Lafayette", "Paris", "France", "Rue de Bourbon"
    ),
    SeedReviewer(
        "hercules.mulligan",
        "Hercules Mulligan",
        "New York",
        "New York",
        "Tailor Shop, Water Street",
    ),
    SeedReviewer(
        "john.laurens",
        "John Laurens",
        "Charleston",
        "South Carolina",
        "Ashley River Plantation",
    ),
    SeedReviewer(
        "thomas.jefferson",
        "Thomas Jefferson",
        "Charlottesville",
        "Virginia",
        "Monticello, Little Mountain",
    ),
    SeedReviewer(
        "odysseus",
        "Odysseus of Ithaca",
        "Ithaca",
        "Ionian Islands",
        "Palace of Ithaca, Hill Road",
    ),
    SeedReviewer(
        "penelope",
        "Penelope of Ithaca",
        "Ithaca",
        "Ionian Islands",
        "Palace of Ithaca, Weaver's Lane",
    ),
    SeedReviewer(
        "telemachus",
        "Telemachus",
        "Ithaca",
        "Ionian Islands",
        "Palace of Ithaca, Hill Road",
    ),
    SeedReviewer("athena", "Athena", "Athens", "Attica", "Parthenon Heights"),
    SeedReviewer(
        "polites", "Polites", "Ithaca", "Ionian Islands", "Harbor Row, Ship Quarter"
    ),
    SeedReviewer(
        "eurylochus",
        "Eurylochus",
        "Ithaca",
        "Ionian Islands",
        "Harbor Row, Ship Quarter",
    ),
    SeedReviewer(
        "circe", "Circe", "Aiaia", "Aegean Sea", "Aiaia Island, Enchanted Grove"
    ),
    SeedReviewer(
        "calypso", "Calypso", "Ogygia", "Aegean Sea", "Ogygia Island, Seaside Cave"
    ),
    SeedReviewer(
        "hermes",
        "Hermes",
        "Mount Olympus",
        "Thessaly",
        "Winged Sandals Express, Olympus Rd",
    ),
    SeedReviewer(
        "poseidon", "Poseidon", "Pylos", "Peloponnese", "Trident Tower, Sea Floor"
    ),
)

REVIEWS = (
    SeedReview(
        "MS-LG02",
        "geo.geneblaza",
        5,
        "Super light and the sensor is crazy accurate. Worth every peso, my flick shots finally feel consistent.",
        12,
        (),
        ("christian.ingan", "joel.apostol", "kim.lacson"),
        "Thanks for the great review, Geo! Enjoy the games.",
    ),
    SeedReview(
        "MS-LG02",
        "joel.apostol",
        4,
        "Great mouse and very fast delivery. The shape takes a few days to get used to, but tracking is excellent.",
        7,
        (),
        ("kim.lacson",),
        "",
    ),
    SeedReview(
        "AU-SN09",
        "kim.lacson",
        5,
        "The noise cancelling is unreal on jeepney rides. Sound is warm and the battery lasts all week.",
        20,
        ("1546435770-a3e426bf472b",),
        ("geo.geneblaza", "christian.ingan"),
        "Thank you, Kim! Happy listening.",
    ),
    SeedReview(
        "AU-SN09",
        "geo.geneblaza",
        4,
        "Very comfortable for long sessions. I wish the case were a bit smaller, but the sound is top tier.",
        11,
        (),
        ("kim.lacson",),
        "",
    ),
    SeedReview(
        "KB-KC06",
        "joel.apostol",
        4,
        "Solid build and great switches for the price. Keycaps could be thicker, but nothing a swap won't fix.",
        18,
        (),
        ("christian.ingan",),
        "Thanks, Joel! The hot-swappable switches make it easy to tweak the feel.",
    ),
    SeedReview(
        "KB-KC25",
        "christian.ingan",
        5,
        "Typing feel is smooth and the knob is a nice touch. Feels like a premium board for the price.",
        6,
        (),
        ("geo.geneblaza", "joel.apostol"),
        "Love it, Christian! Thanks for the review.",
    ),
    SeedReview(
        "AU-JB11",
        "geo.geneblaza",
        5,
        "Bass is deep, and it even charges my phone. Easily the best party speaker I have owned.",
        10,
        (),
        ("joel.apostol", "kim.lacson"),
        "Thanks, Geo! The Charge series is a favourite here too.",
    ),
    SeedReview(
        "AU-JB11",
        "kim.lacson",
        5,
        "Loud, clear and waterproof. Took it to the beach in Sagay and it was perfect.",
        14,
        (),
        ("geo.geneblaza",),
        "",
    ),
    SeedReview(
        "MS-RK01",
        "christian.ingan",
        4,
        "Almost feels like nothing in my hand. Battery lasts forever and the sensor never misses.",
        9,
        (),
        ("geo.geneblaza",),
        "",
    ),
    SeedReview(
        "WT-GM17",
        "kim.lacson",
        5,
        "Accurate run tracking and the AMOLED display is bright outdoors. Setup took only minutes.",
        16,
        (),
        ("christian.ingan",),
        "",
    ),
)

DEMO_PURCHASES = ("AU-JB11", "MS-LG20")


_MORE = (
    (
        "MS-RK01",
        "martus.david",
        5,
        "Ten hours of Valorant and my wrist still feels fine. Light enough that I stopped noticing it.",
        9,
    ),
    (
        "MS-RK01",
        "patrick.leuterio",
        4,
        "Clicks are crisp and the dongle never dropped. Wish the side buttons were a bit firmer.",
        5,
    ),
    (
        "MS-LG02",
        "resty.aguado",
        5,
        "Switched from a heavy office mouse and the difference is huge. Arrived in two days to Banago.",
        11,
    ),
    (
        "AU-SN09",
        "angelo.dizon",
        5,
        "Best ANC I have tried under this price. Commuting is finally quiet.",
        14,
    ),
    (
        "AU-SN09",
        "mika.santillan",
        4,
        "Comfortable for long calls. The case is a little bulky but sound is great.",
        8,
    ),
    (
        "AU-BS29",
        "dennis.tupas",
        5,
        "Bass is deep without being muddy. Takes the whole barkada's playlist at the beach.",
        16,
    ),
    (
        "AU-JB10",
        "jessa.villanueva",
        4,
        "Loud enough for the whole room and survived a rainy picnic. Battery goes on and on.",
        6,
    ),
    (
        "AU-JB11",
        "mark.gatchalian",
        5,
        "Tiny but punchy. I clip it on my bag and it never leaves.",
        10,
    ),
    (
        "AU-AP36",
        "geo.geneblaza",
        5,
        "Connects the second I open the case. Fit is secure when I run.",
        4,
    ),
    (
        "AU-AP36",
        "kim.lacson",
        4,
        "Great sound and mic. Battery is fine for a full workday.",
        13,
    ),
    (
        "KB-KC06",
        "christian.ingan",
        5,
        "Hot-swap made it easy to try new switches. Typing feels premium for the price.",
        18,
    ),
    (
        "KB-KC28",
        "joel.apostol",
        4,
        "Compact and tidy on my desk. Took a day to adjust to the 65% layout.",
        9,
    ),
    (
        "KB-LG32",
        "martus.david",
        5,
        "Solid build, quiet enough for late-night sessions, and the wireless is rock steady.",
        7,
    ),
    (
        "KB-RD24",
        "resty.aguado",
        4,
        "Cheap, sturdy and RGB looks great. Perfect first mechanical keyboard.",
        15,
    ),
    (
        "MS-RD23",
        "patrick.leuterio",
        4,
        "Good tracking for the price and lots of programmable buttons.",
        12,
    ),
    (
        "MS-LG04",
        "angelo.dizon",
        5,
        "Scroll wheel is addictive. Great for editing and for gaming.",
        3,
    ),
    (
        "MS-SS21",
        "mika.santillan",
        5,
        "Featherweight and fast. My aim got better in a week.",
        6,
    ),
    (
        "KB-GL33",
        "dennis.tupas",
        5,
        "The sound test is deep and satisfying. Feels like a custom board out of the box.",
        20,
    ),
)
EXTRA_REVIEWS = tuple(
    SeedReview(sku, user, rating, body, days) for sku, user, rating, body, days in _MORE
)


_CAST = (
    (
        "alexander.hamilton",
        "KB-LG32",
        5,
        "I drafted four essays, a budget proposal and two very long letters on this keyboard in a single night and it never once slowed me down! Quiet, fast, wireless that does not drop, and I am already planning to buy a second one for the office. Writing is my whole life, and this is a worthy instrument. Sleep can wait.",
        6,
    ),
    (
        "alexander.hamilton",
        "MS-LG04",
        5,
        "The scroll wheel races through my longest documents faster than my thoughts, and that is saying something. I have not stopped working since it arrived. Excellent value, immediate delivery, and I have already told everyone I know to order one.",
        14,
    ),
    (
        "aaron.burr",
        "AU-SN09",
        4,
        "I prefer to observe before I commit, so I tested these for two weeks. The noise cancelling is excellent in a crowded waiting room. The case is bulky, which is the only reason for four stars rather than five. I may revise my opinion in time.",
        9,
    ),
    (
        "aaron.burr",
        "WT-GM37",
        4,
        "Measured, accurate and discreet. The battery lasts nearly a week, which suits a man who dislikes rushing to a charger. I will keep it and say little about it.",
        17,
    ),
    (
        "eliza.schuyler",
        "AU-AP36",
        5,
        "Such a lovely little gift to myself! They connected the moment I opened the case and the fit stays snug on my morning walks with the children. The sound is warm and clear. I have already recommended them to my sisters.",
        5,
    ),
    (
        "eliza.schuyler",
        "WT-GM17",
        5,
        "I do not run fast, but this watch is kind about it and keeps honest track of every step. The display is easy to read in the garden sun. Thank you to the seller for packing it so carefully.",
        12,
    ),
    (
        "angelica.schuyler",
        "AU-BS29",
        5,
        "Finally, a pair of headphones that is as sharp as it is comfortable. The noise cancelling silenced a whole dinner party's worth of gossip, and the sound is rich enough to read poetry to. I have rarely been this satisfied with a purchase, and I am hard to satisfy.",
        8,
    ),
    (
        "peggy.schuyler",
        "AU-JB47",
        4,
        "It is so tiny and so loud, I love it!! It fits in my pocket and my sisters keep borrowing it. I wish the strap was a little longer but it is super cute and works great.",
        4,
    ),
    (
        "george.washington",
        "AU-SN30",
        5,
        "A sound and dependable purchase. The headphones are comfortable through a long day, the battery serves well beyond a week, and they arrived precisely when promised. I am pleased to recommend them to any who value reliability.",
        19,
    ),
    (
        "marquis.lafayette",
        "KB-KC27",
        5,
        "Mon ami, oui oui oui! This keyboard is magnifique! I change the switches myself, and the feeling is like a dream. It arrived faster than a horse at full gallop. Five stars, no, ten stars, I tell all of France about it!",
        7,
    ),
    (
        "hercules.mulligan",
        "MS-SS21",
        4,
        "Light as a spool of thread and quick as a tailor's shears! My aim got sharper and I keep my business to myself, which is how I like it. Side buttons could be a bit firmer. Still the best mouse a spy ever stitched together. Drinks on me.",
        10,
    ),
    (
        "john.laurens",
        "AU-JB48",
        5,
        "I clipped this to my pack and carried it across a river, through the rain and up a very muddy hill, and it plays on like nothing happened! We danced around the campfire until sunrise. Everyone deserves a speaker this good. I believe in it completely!",
        13,
    ),
    (
        "thomas.jefferson",
        "KB-GL33",
        3,
        "Well, well. A fine and handsome frame, and the sound test is rather elegant, I must admit. But it arrives barebones, so one must still bring one's own switches and keycaps, which is hardly what a gentleman expects. Magnificent once finished, tedious until then.",
        15,
    ),
    (
        "odysseus",
        "WT-GM17",
        5,
        "I have navigated by stars, storms and bad advice, and this watch is the first thing to get me home on time. It followed my route across open water, and the battery outlasted my longest voyage. My crew now want one each, which is a problem for my wallet.",
        21,
    ),
    (
        "odysseus",
        "AU-JB49",
        5,
        "I needed a speaker that could be heard across the harbor and survive being thrown in a boat. This one did both. Waterproof as promised, loud when it counts, and I have a plan for the next trip. Do not tell the sea.",
        11,
    ),
    (
        "penelope",
        "KB-KC29",
        5,
        "I do my accounts at the loom, so I wanted a keyboard that would not take up much space. This one is neat and steady, and the compact layout needed only a day of patience, which is the one thing I have plenty of. It has outlasted all of my suitors' gifts.",
        9,
    ),
    (
        "telemachus",
        "MS-GL22",
        4,
        "My father always said a good tool lasts, so I saved up for this mouse. It is light and fast and I improved a lot in one week of practice. I am a little shy about writing reviews, but I think he would approve. Four stars, with room to grow.",
        6,
    ),
    (
        "athena",
        "KB-RK05",
        5,
        "A strategist needs precision, and these keys answer exactly as intended. The wireless link is steady, the backlight is easy on tired eyes, and the build is better than most mortals deserve. I approve of this purchase. Mortals, you may proceed.",
        12,
    ),
    (
        "athena",
        "MS-LG20",
        5,
        "Flawless tracking and a weight system that adapts to any grip. I use it for planning campaigns and for the occasional game against my uncle. The wisest choice in this shop, if I may say so.",
        8,
    ),
    (
        "polites",
        "AU-JB10",
        4,
        "Great sound for the dock, and it survived a splash from the whole crew! A little pricey, but I am sure it will cheer up every voyage. Looking on the bright side, the battery lasts all day. We will get home safe, you will see!",
        16,
    ),
    (
        "eurylochus",
        "KB-RD24",
        3,
        "I did not trust it from the start, and the keys are louder than I was told. But it works, the lighting is nice, and nothing exploded, so I suppose that counts. Fine for a first mechanical keyboard. Do not say I did not warn you about the noise.",
        18,
    ),
    (
        "circe",
        "AU-SS34",
        5,
        "Darling, this headset is almost enchanting. The mic is clear, the cushions are soft, and the base station switches devices without a single spell. I wear it while brewing and nobody bothers me, which is the best magic of all.",
        7,
    ),
    (
        "calypso",
        "AU-BS35",
        4,
        "The sound is soft and warm, like waves at dusk, and the speaker is sturdy. I only wish it were a little louder on the beach, but I am happy to listen alone on my island. It makes the evenings feel less long.",
        14,
    ),
    (
        "hermes",
        "MS-RK01",
        5,
        "Zoom! I deliver things at the speed of light, and this mouse keeps up. The dongle never lost the connection, even mid-sprint, and the shipping was nearly as fast as me. Five stars, would send again, no tip needed!",
        3,
    ),
    (
        "hermes",
        "AU-AP36",
        4,
        "Perfect for the road, I take calls from every corner of the world in these. The mic stays clear in wind and the case fits in my sandal pocket. Four stars because the battery gave up before my last stop. Keep on flying!",
        5,
    ),
    (
        "poseidon",
        "AU-JB46",
        5,
        "FINALLY a speaker that can shake the sea! The bass rumbles like the deep itself, the party lasted all night and the pool splashes did not bother it one bit. Mortals, you have my approval. Odysseus, you do not get one.",
        20,
    ),
    (
        "poseidon",
        "AU-JB11",
        4,
        "Deep bass, waterproof, and sturdy. As it should be, since water is MY domain. It sounds good by the beach, but it is far too small for a god. Four stars and a thundering nod.",
        9,
    ),
)
CAST_REVIEWS = tuple(
    SeedReview(sku, user, rating, body, days) for user, sku, rating, body, days in _CAST
)
