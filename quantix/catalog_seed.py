from dataclasses import dataclass, replace

UNSPLASH = "https://images.unsplash.com/photo-{}?auto=format&fit=crop&w={}&q=80"


def photo(photo_id: str, width: int = 900) -> str:
    return UNSPLASH.format(photo_id, width)


@dataclass(frozen=True)
class SeedProduct:
    sku: str
    brand: str
    name: str
    category: str
    price: float
    compare_at: float
    stock: int
    low: int
    high: int
    image: str
    description: str
    gallery: tuple[str, ...] = ()


LG = "https://resource.logitech.com/w_544,h_466,ar_7:6,c_pad,q_auto,f_auto,dpr_1.0/d_transparent.gif/content/dam/gaming/en/products/"
KC = "https://keychron.ph/cdn/shop/products/"
RD = "https://redragonshop.com/cdn/shop/files/"
JB = "https://jblstore.com.ph/cdn/shop/files/"

PRODUCTS = (
    SeedProduct(
        "MS-LG02",
        "Logitech G",
        "Logitech G PRO X SUPERLIGHT 2 Wireless Gaming Mouse",
        "Gaming Mice",
        7995,
        8995,
        14,
        8,
        50,
        LG
        + "pro-x-superlight-2/new-gallery-assets-2025/pro-x-superlight-2-mice-top-angle-white-gallery-1.png",
        "Esports-grade wireless gaming mouse built at an ultra-light 60 g.\n"
        "• LIGHTFORCE hybrid optical-mechanical switches rated for 70 million clicks\n"
        "• HERO 2 sensor with up to 44K DPI\n"
        "• LIGHTSPEED wireless with up to 8 kHz polling\n"
        "• Zero-additive PTFE feet for a smooth glide\n"
        "• Up to 95 hours of battery life",
    ),
    SeedProduct(
        "MS-LG20",
        "Logitech G",
        "Logitech G502 X PLUS LIGHTSPEED Wireless RGB Gaming Mouse",
        "Gaming Mice",
        7495,
        0,
        18,
        6,
        40,
        LG + "g502x-plus/2026-update/gallery/g502-x-plus-top-angle-black-gallery-1.png",
        "The iconic G502 shape, now wireless with per-key RGB lighting.\n"
        "• LIGHTFORCE hybrid switches for fast, durable clicks\n"
        "• HERO 44K sensor\n"
        "• LIGHTSPEED wireless connection\n"
        "• LIGHTSYNC RGB with 8 LEDs\n"
        "• 13 programmable controls",
    ),
    SeedProduct(
        "MS-RK01",
        "ASUS ROG",
        "ASUS ROG Harpe II Ace Wireless Gaming Mouse",
        "Gaming Mice",
        7990,
        0,
        22,
        8,
        50,
        "https://dlcdnwebimgs.asus.com/gain/B067879B-6EDC-489E-BB31-9DA251D1D733",
        "A featherweight esports mouse from Republic of Gamers at just 48 g.\n"
        "• 42,000 dpi AimPoint Pro sensor\n"
        "• 8K SpeedNova wireless technology\n"
        "• 100-million-click optical micro switches\n"
        "• Tri-mode connection\n"
        "• Up to 101 hours of battery life\n"
        "• Bio-based nylon shell",
    ),
    SeedProduct(
        "MS-GL22",
        "Glorious",
        "Glorious Model O 2 Wireless Gaming Mouse",
        "Gaming Mice",
        4995,
        0,
        26,
        8,
        50,
        "https://cdn.shopify.com/s/files/1/0549/2681/files/GLO-MS-OWV2-MW_Web_Gallery_Front_09edbd89-d8e0-4dc9-88f5-f1ef766c106c.webp?v=1720630368",
        "A lightweight honeycomb-shell wireless mouse built for precise aim.\n"
        "• BAMF 2.0 optical sensor, up to 26,000 DPI\n"
        "• Glorious switches rated for 80 million clicks\n"
        "• Up to 110 hours on 2.4 GHz wireless\n"
        "• Up to 210 hours on Bluetooth 5.2 LE",
    ),
    SeedProduct(
        "MS-RD23",
        "Redragon",
        "Redragon Impact M908 RGB MMO Laser Wired Gaming Mouse",
        "Gaming Mice",
        1899,
        0,
        38,
        10,
        70,
        RD
        + "RedragonImpactM908RGBMMOLaserWiredGamingMouse_1.png?v=1762457069&width=533",
        "A wired MMO gaming mouse with a laser sensor and RGB lighting.\n"
        "• Laser sensor for fast, accurate tracking\n"
        "• Programmable MMO buttons\n"
        "• RGB backlighting\n"
        "• Wired USB connection with no battery to worry about",
    ),
    SeedProduct(
        "KB-KC25",
        "Keychron",
        "Keychron Q1 Custom Mechanical Keyboard (QMK, Gateron G Pro Red)",
        "Keyboards",
        7490,
        8200,
        12,
        5,
        40,
        KC
        + "Keychron-Q1-Custom-Mechanical-Keyboard-QMK-OSA-PBT-Keycap-Knob-Black-Gateron-G-Pro-Red_25a6f21b-c176-4a73-8278-7d3330ab0b23.jpg?v=1655462905&width=700",
        "A fully customisable 75% mechanical keyboard with a rotary knob.\n"
        "• QMK / VIA programmable\n"
        "• Hot-swappable Gateron G Pro Red switches\n"
        "• OSA profile PBT keycaps\n"
        "• Rotary knob and screw-in stabilizers",
    ),
    SeedProduct(
        "KB-KC06",
        "Keychron",
        "Keychron K8 Pro QMK/VIA Wireless Mechanical Keyboard",
        "Keyboards",
        4350,
        0,
        20,
        6,
        40,
        KC
        + "Keychron-K8-Pro-QMK-VIA-Wireless-Mechanical-Keyboard-for-Mac-Windows-OSA-profile-PBT-keycaps-PCB-screw-in-stabilizer-with-hot-swappable-Gateron-G-Pro-mechanical-red-switch-compatible.jpg?v=1655462853&width=700",
        "A tenkeyless wireless keyboard that works with both Mac and Windows.\n"
        "• QMK / VIA support\n"
        "• Hot-swappable Gateron G Pro switches\n"
        "• OSA profile PBT keycaps\n"
        "• PCB screw-in stabilizers",
    ),
    SeedProduct(
        "KB-KC27",
        "Keychron",
        "Keychron K2 Hot-swappable Wireless Mechanical Keyboard",
        "Keyboards",
        4390,
        0,
        24,
        6,
        40,
        KC
        + "Keychron-K2-hot-swappable-wireless-mechanical-keyboard-for-Mac-Windows-Gateron-switch-red-with-type-C-RGB-white-backlight_aa55cdb9-fc2c-47d9-9aa7-4062a386ab0f.jpg?v=1655462851&width=700",
        "A compact 75% wireless keyboard for Mac and Windows.\n"
        "• Hot-swappable Gateron mechanical switches\n"
        "• Bluetooth wireless or USB Type-C wired\n"
        "• RGB white backlight",
    ),
    SeedProduct(
        "KB-KC28",
        "Keychron",
        "Keychron K3 Ultra-slim Wireless Mechanical Keyboard (75%)",
        "Keyboards",
        4070,
        0,
        16,
        6,
        40,
        KC
        + "Keychron-K3-ultra_slim-Hot_swappable-wireless-mechanical-keyboard-Mac-Windows-iOS-Android-75percent-layout-White-backlight-aluminum-frame-low-profile-Gateron-mechanical-switch-red.jpg?v=1655462853&width=700",
        "An ultra-slim 75% keyboard with an aluminium frame.\n"
        "• Low-profile Gateron mechanical switches\n"
        "• Hot-swappable design\n"
        "• Works with Mac, Windows, iOS and Android\n"
        "• White backlight",
    ),
    SeedProduct(
        "KB-KC29",
        "Keychron",
        "Keychron K6 Compact 65% Wireless Mechanical Keyboard",
        "Keyboards",
        3800,
        0,
        28,
        8,
        50,
        KC
        + "Keychron-K6-hot-swappable-compact-65-percent-wireless-mechanical-keyboard-for-Mac-Windows-iOS-Gateron-switch-red-with-type-C-RGB-white-backlight_7f5684b8-e1be-4a8c-a0b7-3d0d8c22535b.jpg?v=1655462863&width=700",
        "A space-saving 65% wireless keyboard that keeps the arrow keys.\n"
        "• Hot-swappable Gateron switches\n"
        "• Bluetooth wireless or USB Type-C wired\n"
        "• RGB white backlight",
    ),
    SeedProduct(
        "KB-RD24",
        "Redragon",
        "Redragon Wyvern K761 PRO Wireless Full-Size Mechanical Keyboard",
        "Keyboards",
        4350,
        0,
        15,
        6,
        40,
        RD
        + "RedragonWYVERNK761PROWirelessFullSizeMechanicalKeyboard_1_c61ca0ab-0019-45f4-91f2-56922edf7b89.png?v=1765445470&width=700",
        "A full-size wireless mechanical keyboard with a number pad.\n"
        "• Mechanical switches for a tactile typing feel\n"
        "• Wireless connection for a tidy desk\n"
        "• Full-size layout with dedicated number pad",
    ),
    SeedProduct(
        "AU-SN09",
        "Sony",
        "Sony WH-1000XM5 Wireless Noise Cancelling Headphones",
        "Audio",
        20999,
        0,
        10,
        5,
        35,
        "https://www.sony.com.ph/image/6145c1d32e6ac8e63a46c912dc33c5bb?fmt=png-alpha&wid=640",
        "Industry-leading noise cancelling with a lightweight, comfortable fit.\n"
        "• Integrated Processor V1 and QN1 with 8 microphones\n"
        "• 30 mm driver unit and LDAC high-resolution audio\n"
        "• Up to 30 hours of battery life\n"
        "• 3 minutes of charging gives about 3 hours of playback\n"
        "• Multipoint Bluetooth 5.2 connection, 250 g",
    ),
    SeedProduct(
        "AU-SN30",
        "Sony",
        "Sony WH-CH720N Wireless Noise Cancelling Headphones",
        "Audio",
        6999,
        0,
        20,
        6,
        40,
        "https://sony.scene7.com/is/image/sonyglobalsolutions/wh-ch720_Primary_image?$S7Product$&fmt=png-alpha",
        "Lightweight wireless noise cancelling headphones with long battery life.\n"
        "• Dual Noise Sensor technology with Integrated Processor V1\n"
        "• Up to 35 hours of battery life\n"
        "• Beamforming microphone with Precise Voice Pickup for clear calls",
    ),
    SeedProduct(
        "AU-BS29",
        "Bose",
        "Bose QuietComfort Ultra Headphones (2nd Gen)",
        "Audio",
        24990,
        0,
        8,
        4,
        30,
        "https://assets.bosecreative.com/transform/739c40d2-12f4-41bb-932e-4c47a39eaeb4/FY27_QCUHIILE27-OlvGrn_CREA-1174_PDP_EcomGal1_Silo_1500x1120?format=avif&quality=95&io=width:816,height:667,transform:fit",
        "Premium over-ear headphones with world-class noise cancellation.\n"
        "• Quiet and Aware modes with ActiveSense\n"
        "• Spatialised Bose Immersive Audio with Cinema Mode\n"
        "• Up to 30 hours of battery life (23 with Immersive Audio)\n"
        "• Bluetooth 5.4 and wired lossless audio over USB-C",
    ),
    SeedProduct(
        "AU-SS34",
        "SteelSeries",
        "SteelSeries Arctis Nova 7 Wireless Gen 2 Gaming Headset",
        "Audio",
        8990,
        0,
        14,
        5,
        35,
        "https://images.ctfassets.net/hmm5mo4qf4mf/2yt5bxGCEbi0Wym2AHqWAQ/c5603bd4ed02257fc86036e15271da62/arctis_nova_7_wl_gen_2_black_pdp_img_buy_01.png?w=1200&h=600&fit=fill&fm=jpg&q=85",
        "A wireless gaming headset that connects to your PC and phone at the same time.\n"
        "• 2.4 GHz USB-C dongle with simultaneous Bluetooth\n"
        "• 50+ hours of battery life, 15 minutes of charging gives about 6 hours\n"
        "• Neodymium magnetic drivers with 360° spatial audio\n"
        "• Noise-rejecting microphone",
    ),
    SeedProduct(
        "AU-JB11",
        "JBL",
        "JBL Charge 6 Portable Waterproof Bluetooth Speaker",
        "Audio",
        7149,
        10999,
        18,
        6,
        40,
        JB
        + "Charge6_Black_4_2146e801-cad2-4bfd-9937-fd1b58ea72d6_2000x.png?v=1774943653",
        "A rugged portable speaker with big sound and a built-in power bank.\n"
        "• IP68 waterproof and dustproof\n"
        "• Up to 28 hours of playtime (24 hours plus 4 hours with Playtime Boost)\n"
        "• 30 W woofer and 15 W tweeter with AI Sound Boost\n"
        "• Auracast, Bluetooth 5.4 and USB-C lossless audio\n"
        "• Built-in power bank to charge your phone",
    ),
    SeedProduct(
        "AU-JB46",
        "JBL",
        "JBL PartyBox Ultimate 2 Party Speaker",
        "Audio",
        89999,
        0,
        3,
        2,
        12,
        JB
        + "JBL_PARTYBOX_ULTIMATE_2_FRONT_20028_x3_5f8015bf-7400-4dcc-a17e-2aa3fda87139_2000x.png?v=1791589597",
        "The flagship JBL party speaker, made for big rooms and bigger nights.\n"
        "• Powerful JBL Pro Sound for large gatherings\n"
        "• Built-in light show\n"
        "• Wireless Bluetooth streaming",
    ),
    SeedProduct(
        "WT-GM17",
        "Garmin",
        "Garmin Forerunner 265 GPS Running Smartwatch",
        "Wearables",
        28990,
        0,
        9,
        4,
        25,
        "https://res.garmin.com/en_PH/products/010-02810-62/v/cf-lg.jpg",
        "A GPS running smartwatch with a bright touchscreen AMOLED display.\n"
        "• Up to 13 days of battery life in smartwatch mode\n"
        "• Training metrics built for runners\n"
        "• Phone-free music",
    ),
    SeedProduct(
        "MS-LG04",
        "Logitech",
        "Logitech MX Master 3S Wireless Performance Mouse",
        "Gaming Mice",
        5795,
        0,
        18,
        6,
        40,
        "https://resource.logitech.com/w_544,h_466,ar_7:6,c_pad,q_auto,f_auto,dpr_1.0/d_transparent.gif/content/dam/logitech/en/products/mice/mx-master-3s/2025-update/mx-master-3s-bluetooth-edition-top-view-graphite-new-1.png",
        "A premium productivity mouse for work and creative apps.\n• 8,000 DPI optical sensor that tracks on glass (4 mm minimum thickness)\n• MagSpeed electromagnetic scroll wheel, fast enough for 1,000 lines per second\n• Quiet Clicks with 90% less click noise than the MX Master 3",
    ),
    SeedProduct(
        "MS-SS21",
        "SteelSeries",
        "SteelSeries Aerox 5 Wireless Gaming Mouse",
        "Gaming Mice",
        6990,
        0,
        16,
        6,
        40,
        "https://images.ctfassets.net/hmm5mo4qf4mf/Y5b4NuEOsLlGhzxCjj9Vf/697e03b1c784f66cb82b3a529964666f/aerox_5_wl_black_img_buy_01.png__1920x1080_crop-fit_optimize_subsampling-2-900.png?w=1200&h=600&fit=fill&fm=jpg&q=85",
        "A lightweight multi-genre wireless mouse with extra side buttons.\n• 66 g body\n• 18,000 CPI sensor co-developed with PixArt\n• Up to 180 hours of battery life, 15 minutes of charging gives over 40 hours of play\n• IP54 AquaBarrier protects against dust and debris\n• 2.4GHz wireless and Bluetooth 5.0, 3 RGB zones",
    ),
    SeedProduct(
        "MS-GL30",
        "Glorious",
        "Glorious Model D 2 Wireless Gaming Mouse",
        "Gaming Mice",
        4495,
        0,
        20,
        6,
        40,
        "https://cdn.shopify.com/s/files/1/0549/2681/files/GLO-MS-DWV2-MB_Web_Gallery_Front_b0323b14-b1a2-4d42-b148-2b5f5f29a450.webp?v=1716394240",
        "An ergonomic wireless gaming mouse for palm and claw grips.\n• 66 g weight\n• BAMF 2.0 optical sensor, up to 26,000 DPI, 650 IPS and 50G acceleration\n• Up to 110 hours on 2.4 GHz and 210 hours on Bluetooth 5.2 LE\n• Switches rated for 80 million clicks, 6 programmable buttons",
    ),
    SeedProduct(
        "MS-RD31",
        "Redragon",
        "Redragon M612 Predator RGB Gaming Wired Mouse",
        "Gaming Mice",
        1159,
        0,
        45,
        10,
        70,
        "https://redragonshop.com/cdn/shop/products/8000DPIWiredOpticalGamerMouse_2.png?v=1762457673",
        "A budget-friendly wired gaming mouse with a Pixart optical sensor.\n• Up to 8,000 DPI with five adjustable levels\n• 11 programmable buttons including a rapid-fire button\n• 5 backlit RGB modes\n• 1.8 m braided cable, main buttons rated for 20 million clicks",
    ),
    SeedProduct(
        "KB-LG32",
        "Logitech G",
        "Logitech G915 X LIGHTSPEED TKL Wireless Gaming Keyboard",
        "Keyboards",
        9495,
        0,
        10,
        4,
        35,
        "https://resource.logitechg.com/w_544,h_466,ar_7:6,c_pad,q_auto,f_auto,dpr_1.0/d_transparent.gif/content/dam/gaming/en/products/g915-x-lightspeed-tkl/gallery/g915-x-tkl-wireless-keyboard-gallery-1-us.png",
        "A low-profile tenkeyless gaming keyboard with three connection modes.\n• Low-profile GL mechanical switches with a 1.3 mm actuation point\n• KEYCONTROL gives up to 15 functions per key\n• 2.4 GHz LIGHTSPEED, Bluetooth or wired\n• 22.6 mm height, double-shot PBT keycaps and a brushed aluminium top plate",
    ),
    SeedProduct(
        "KB-RK05",
        "ASUS ROG",
        "ASUS ROG Strix Scope II 96 Wireless Gaming Keyboard",
        "Keyboards",
        9995,
        0,
        12,
        4,
        35,
        "https://dlcdnwebimgs.asus.com/gain/9E1FA5D0-65AB-4188-84DE-A80058422939",
        "A 96% wireless keyboard that keeps the function row and number pad.\n• Bluetooth for up to 3 devices, 2.4 GHz RF or wired USB\n• ROG NX Snow switches, 1.8 mm actuation point\n• Up to 1,500+ hours of battery life on 2.4 GHz with RGB and OLED off\n• Onboard memory for up to six profiles, N-key rollover",
    ),
    SeedProduct(
        "KB-GL33",
        "Glorious",
        "Glorious GMMK PRO 75% Barebones Mechanical Keyboard",
        "Keyboards",
        10990,
        0,
        8,
        3,
        30,
        "https://cdn.shopify.com/s/files/1/0549/2681/files/GLO-GMMK-P75-RGB-B_Web_Gallery_Top_3cfb8033-12fb-4cdc-9322-08600edb9d46.webp?v=1714642156",
        "A barebones 75% board for building your own custom keyboard. Switches and keycaps are sold separately.\n• 82 keys plus a pressable rotary encoder\n• CNC aluminium case, 1.51 kg\n• Up to 1,000 Hz polling and 3 onboard profiles\n• 2 m removable braided cable, 2-year warranty",
    ),
    SeedProduct(
        "KB-SS34",
        "SteelSeries",
        "SteelSeries Apex Pro Mini Gaming Keyboard",
        "Keyboards",
        11995,
        0,
        9,
        3,
        30,
        "https://images.ctfassets.net/hmm5mo4qf4mf/2jGyXpgwHFrgkyHHxGpT0F/8ce43829ef6cbcca8a857a7c81380857/apex_pro_mini_img_buy_02.png__1920x1080_crop-fit_optimize_subsampling-2-2022.png?w=1200&h=600&fit=fill&fm=jpg&q=85",
        "A compact 60% wired keyboard with adjustable switches.\n• Actuation tunable from 0.1 mm to 4.0 mm in 0.1 mm steps\n• 20x faster actuation and 11x faster response than conventional mechanical keyboards\n• 2x more durable than conventional mechanical keyboards",
    ),
    SeedProduct(
        "AU-JB10",
        "JBL",
        "JBL Flip 7 Portable Waterproof Bluetooth Speaker",
        "Audio",
        5359,
        7999,
        22,
        8,
        45,
        "https://jblstore.com.ph/cdn/shop/files/JBLFlip7_Blck-orange_3_600x.png?v=1791426226",
        "A tough everyday speaker with room-filling sound.\n• Up to 16 hours of playtime (14 hours plus 2 with Playtime Boost)\n• IP68 waterproof and dustproof, drop-proof from 1 m\n• 25 W woofer and 10 W tweeter, 60 Hz to 20 kHz\n• Bluetooth 5.4 with Auracast, 0.56 kg",
    ),
    SeedProduct(
        "AU-JB47",
        "JBL",
        "JBL Go 5 Ultra Portable Waterproof Speaker",
        "Audio",
        2174,
        2899,
        40,
        10,
        70,
        "https://jblstore.com.ph/cdn/shop/files/GO5_BLK_B_600x.png?v=1773643493",
        "A pocket-sized speaker that goes everywhere.\n• Up to 10 hours of playtime (8 hours plus 2 with Playtime Boost)\n• IP68 waterproof and dustproof, drop-proof\n• 4.8 W RMS with a 45 mm driver\n• Bluetooth 6.0, Auracast and AirTouch stereo pairing, USB-C charging",
    ),
    SeedProduct(
        "AU-JB48",
        "JBL",
        "JBL Clip 5 Ultra-portable Waterproof Speaker",
        "Audio",
        2545,
        3799,
        35,
        10,
        60,
        "https://jblstore.com.ph/cdn/shop/files/JBL_Clip_5_Main_Camo_600x.png?v=1791425388",
        "A clip-on speaker that hooks to your bag.\n• Up to 12 hours of playtime, plus 3 with Playtime Boost\n• IP67 water and dust resistant\n• 7 W RMS with a 45 mm driver and passive radiator\n• Bluetooth 5.3 with Auracast, 0.285 kg",
    ),
    SeedProduct(
        "AU-JB49",
        "JBL",
        "JBL Xtreme 5 Portable Waterproof Bluetooth Speaker",
        "Audio",
        18104,
        21299,
        6,
        3,
        25,
        "https://jblstore.com.ph/cdn/shop/files/Xtreme5_Blue_B_600x.png?v=1776127826",
        "A big-sound portable speaker for outdoor parties.\n• 24 hours of playtime plus 4 with Playtime Boost, 10 minutes of charging adds about 2 hours\n• IP68 waterproof and dustproof, drop-resistant\n• 90 W RMS woofer and 2 × 20 W RMS tweeters on AC power\n• 40 Hz to 20 kHz, Bluetooth 6.0",
    ),
    SeedProduct(
        "AU-BS35",
        "Bose",
        "Bose SoundLink Flex Bluetooth Speaker (2nd Gen)",
        "Audio",
        8995,
        0,
        13,
        5,
        40,
        "https://assets.bosecreative.com/transform/c76def85-3e3e-4c54-8065-e9bbc4452c4f/FY27_SLFLXIILE27-BluDskPld_PDP_EcomGal1_Silo_1500x1120?format=avif&quality=95&io=width:816,height:667,transform:fit",
        "A rugged portable speaker with clear, balanced sound.\n• Up to 12 hours of battery life, 4 hours to charge\n• IP67 water and dust resistant\n• Link two compatible speakers for stereo or bigger party sound\n• Bluetooth with multipoint for two devices at once",
    ),
    SeedProduct(
        "AU-AP36",
        "Apple",
        "Apple AirPods Pro 3",
        "Audio",
        14990,
        0,
        15,
        5,
        40,
        "https://www.apple.com/v/airpods-pro/t/images/meta/og__c0ceegchesom_overview.png?202609110310",
        "Apple's wireless earbuds with active noise cancellation.\n• Up to 2x more Active Noise Cancellation than AirPods Pro 2\n• Up to 8 hours of listening with ANC on one charge\n• Heart rate sensing across up to 50 workout types\n• IP57 dust, sweat and water resistance",
    ),
    SeedProduct(
        "WT-GM37",
        "Garmin",
        "Garmin Venu 3 GPS Smartwatch",
        "Wearables",
        27990,
        0,
        7,
        3,
        25,
        "https://res.garmin.com/en_PH/products/010-02784-51/v/cf-lg.jpg",
        "A GPS smartwatch for health and fitness insights.\n• Up to 14 days of battery life\n• Built-in GPS\n• Send texts and make or take calls from your wrist",
    ),
    SeedProduct(
        "KB-RD38",
        "Redragon",
        "Redragon K552 Kumara RGB Mechanical Gaming Keyboard",
        "Keyboards",
        2299,
        2799,
        20,
        8,
        50,
        "https://redragonshop.com/cdn/shop/products/redragonk552.png?v=1762457824",
        "A compact tenkeyless mechanical keyboard for gaming and everyday typing.\n"
        "• 87-key layout that frees up desk space\n"
        "• Outemu Red linear switches\n"
        "• RGB backlight with 19 lighting effects\n"
        "• Wired USB with a 1.8 m cable",
    ),
    SeedProduct(
        "MS-RD39",
        "Redragon",
        "Redragon Cobra M711 RGB Wired Gaming Mouse",
        "Gaming Mice",
        1399,
        1799,
        24,
        8,
        60,
        "https://redragonshop.com/cdn/shop/files/M711wiredgamingmouse.png?v=1776931337",
        "A wired optical gaming mouse with a comfortable shape and RGB lighting.\n"
        "• Up to 10,000 DPI, adjustable\n"
        "• 7 programmable buttons\n"
        "• Pixart PMW3325 optical sensor\n"
        "• 1.8 m braided USB cable",
    ),
    SeedProduct(
        "MS-RD40",
        "Redragon",
        "Redragon Storm M808 Lightweight RGB Gaming Mouse",
        "Gaming Mice",
        2099,
        2999,
        16,
        6,
        45,
        "https://redragonshop.com/cdn/shop/products/REDRAGONM808MOUSE_1.png?v=1762457657",
        "An 87 g wired gaming mouse with a honeycomb shell and RGB lighting.\n"
        "• Up to 12,400 DPI, adjustable\n"
        "• Pixart 3327 optical sensor\n"
        "• 7 programmable buttons\n"
        "• 1.8 m weave cable, switches rated for 20 million clicks",
    ),
)

FEATURED = ("AU-SN09", "MS-LG02", "KB-KC25", "AU-JB11")

SUPPLIERS = (
    (
        "Cebu Digital Wholesale Corp.",
        "procurement@cebudigitalwholesale.ph",
        5,
        "Keyboards",
    ),
    (
        "Pacific Rim Tech Distribution Inc.",
        "sales@pacrimtechdist.com.ph",
        10,
        "Gaming Mice",
    ),
    ("Visayas Gadget Hub Trading", "orders@visayasgadgethub.ph", 7, "Audio,Wearables"),
    (
        "Manila Peripherals Supply Co.",
        "accounts@manilaperipherals.ph",
        14,
        "Gaming Mice,Keyboards",
    ),
    (
        "Orient Audio & Mobile Imports",
        "b2b@orientaudiomobile.ph",
        12,
        "Audio,Wearables",
    ),
)


def _asus(*ids: str) -> tuple[str, ...]:
    return tuple(f"https://dlcdnwebimgs.asus.com/gain/{i}/w1000/h732" for i in ids)


_LGG = "https://resource.logitechg.com/w_544,h_466,ar_7:6,c_pad,q_auto,f_auto,dpr_1.0/d_transparent.gif/content/dam/gaming/en/products/pro-x-superlight-2/new-gallery-assets-2025/"
_BOSE = "https://assets.bosecreative.com/transform/{}/FY27_QCUHIILE27-OlvGrn_CREA-1174_PDP_EcomGal{}_Silo_1500x1120?format=avif&quality=95&io=width:816,height:667,transform:fit"
_APPLE = "https://www.apple.com/v/airpods-pro/t/images/overview/"
_CT = "https://images.ctfassets.net/hmm5mo4qf4mf/"
_SONY = "https://www.sony.com.ph/image/{}?fmt=png-alpha&wid=720"
_JBL = "https://jblstore.com.ph/cdn/shop/files/"
_RDG = "https://redragonshop.com/cdn/shop/files/RedragonImpactM908RGBMMOLaserWiredGamingMouse_{}.jpg?v=1758102874&width=1946"

GALLERIES: dict[str, tuple[str, ...]] = {
    "MS-RK01": _asus(
        "236EA9AE-6718-45A2-931E-70385A919477",
        "2A7D3FC5-97F3-47ED-ADEB-B175FB2A95FE",
        "CBFF1EA1-87FE-4E4E-A5F0-B69829D8C98B",
        "036983E3-D4B9-4DFA-BA01-01CC5821D83B",
        "37287721-E356-464C-AF99-725D10606DD4",
    ),
    "MS-LG02": tuple(
        _LGG + name
        for name in (
            "pro-x-superlight-2-mice-profile-left-angle-white-gallery-4-2-award.png",
            "pro-x-superlight-2-mice-profile-right-angle-white-gallery-5.png",
            "pro-x-superlight-2-mouse-bottom-angle-white-gallery-6.png",
        )
    ),
    "AU-BS29": tuple(
        _BOSE.format(uid, n)
        for uid, n in (
            ("e1538216-e7df-4123-9dcf-9062a383dee5", 3),
            ("2505dbaa-4eab-4ade-80d1-c0cf055dc832", 4),
            ("12bee2ea-6a18-458d-9203-c306df08cd6f", 5),
            ("4e49b8dc-fbe9-41ce-9c7c-0095f206f3a5", 6),
            ("6a93e199-48d4-4418-8832-090a8a1cad83", 8),
        )
    ),
    "AU-AP36": tuple(
        _APPLE + path
        for path in (
            "audio-performance/audio_airpods_pro_pair__v28g95nj97mq_large.png",
            "fitness/fitness_hero_endframe__cbbu1uukdjyq_large.png",
            "audio-performance/design_endframe__gc2e2e5qz7ue_large.png",
            "battery/case__b87ou7jna9de_large.png",
        )
    ),
    "AU-SS34": (
        _CT
        + "4bTGVHskE1Keit4uTUiOMq/ca09c153f8d998db5f2ff18f74c7784c/arctis_nova_7_wl_gen_2_black_pdp_img_buy_02.png",
        _CT
        + "4QZLXpyRXTkfaRbe7oAes0/1a852bd3629971abdf7df82f4d9a8da9/arctis_nova_7_wl_gen_2_black_pdp_img_buy_03.png",
    ),
    "AU-SN09": tuple(
        _SONY.format(i)
        for i in (
            "ef62b9c585b54a05d6de10cbf63d1fae",
            "1faff1a8d2f9b518cb2ef53f2c1d5af3",
            "152da4bce40799946eca83c7fdc0b577",
        )
    ),
    "AU-JB11": (
        _JBL + "Charge6_Black_4_2048x.png?v=1791422474",
        _JBL + "JBLCharge6_Blck-orange_5_2048x.png?v=1791422471",
    ),
    "AU-JB10": (
        _JBL
        + "Flip7_Black_2_f450a28c-cb60-4149-bba2-8a241dfbceb9_2048x.png?v=1791426228",
        _JBL + "Flip7_Black_2_2048x.png?v=1766363370",
    ),
    "MS-RD23": tuple(_RDG.format(n) for n in (2, 3, 4)),
}

COLORS: dict[str, str] = {
    "MS-LG02": "White",
    "MS-LG20": "Black",
    "MS-RK01": "Black",
    "MS-GL22": "White",
    "MS-RD23": "Black",
    "KB-KC25": "Carbon Black",
    "KB-KC06": "Black",
    "KB-KC27": "Black",
    "KB-KC28": "Black",
    "KB-KC29": "Black",
    "KB-RD24": "Black",
    "AU-SN09": "Black",
    "AU-SN30": "Black",
    "AU-BS29": "Olive Green",
    "AU-SS34": "Black",
    "AU-JB11": "Black",
    "AU-JB46": "Black",
    "WT-GM17": "Black",
    "MS-LG04": "Graphite",
    "MS-SS21": "Black",
    "MS-GL30": "Black",
    "MS-RD31": "Black",
    "KB-LG32": "Black",
    "KB-RK05": "Black",
    "KB-GL33": "Black",
    "KB-SS34": "Black",
    "AU-JB10": "Black and Orange",
    "AU-JB47": "Black",
    "AU-JB48": "Camo",
    "AU-JB49": "Blue",
    "AU-BS35": "Blue Dusk",
    "AU-AP36": "White",
    "WT-GM37": "Black",
    "KB-RD38": "Black",
    "MS-RD39": "Black",
    "MS-RD40": "Black",
}


def _with_color(p: SeedProduct) -> SeedProduct:
    color = COLORS[p.sku]
    return replace(
        p,
        name=f"{p.name} ({color})",
        description=p.description.rstrip() + f"\n• Colour: {color}",
        gallery=GALLERIES.get(p.sku, ()),
    )


PRODUCTS = tuple(_with_color(p) for p in PRODUCTS)
