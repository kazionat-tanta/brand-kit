#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحة مستودع الستايلات و specs.json من مصدر واحد."""
import json, html, pathlib

OUT = pathlib.Path(__file__).parent
UPDATED = "2026-12-27"

BADGE = "logo-ahmed-salama.png"

GLOBAL = {
    "watermark": [
        "شركة الفواكه وسكينة/الأذكار: من غير لوجو أحمد سلامه خالص.",
        "إشارات السكة الحديد: لوجو Eng Rokia بس، وممنوع اسم أحمد سلامه.",
        "باقي السلاسل: اللوجو الدائري «د. أحمد سلامه» أعلى يمين طول الفيديو + كبير في الكارت الأخير.",
        "الفيديوهات التجارية (عروض الخدمات، خطابات المدارس، إعلانات الشركات): بالبراند مش بالاسم، من غير «أحمد سلامه».",
    ],
    "voice": "الصوت مصري دايمًا. أي صوت مش مصري مرفوض (اترفض أكتر من مرة: «الصوت مش مصري خالص»).",
    "caption": "الكابشن = عنوان + أكتر هاشتاج منتشر. مفيش إيموجي في الأول، ومفيش كابشن طويل.",
    "picture": "9:16 و1080×1920 هو الافتراضي. المحتوى المعلوماتي والتعليمي بصور حقيقية، وأمة العظماء استثناء معتمد بصور AI مرسومة.",
    "faith": "ممنوع تجسيد الأنبياء والعشرة المبشرين بالجنة. الصحابة: مفيش وش (ضهر، ظل، إيد، لقطة واسعة).",
    "publish": "كل فيديو يترفع على صفحة سلسلته. اللي بيدوس نشر هو أحمد، إلا لو قال «انشر».",
    "tiktok": "علامة المحتوى المولّد بالـAI تتفعّل وقت الرفع (تيك توك مش بتسمح بتفعيلها بعد النشر).",
}

FIRST_RULE = "قبل أي فيديو أو صوت أو تصميم: افتح مستودع الستايلات ده وراجع التعليمات الأول — specs.json وصفحة النوع، وتعليمات الصوت لو الشغل فيه صوت — وبعدين نفّذ."
FIRST_RULE_LABEL = "أول خطوة في أي أمر جديد"

LOGOS = {
    "ahmed-salama": {
        "file": BADGE,
        "name": "اللوجو الدائري — د. أحمد سلامه",
        "note": "1072×1072 بخلفية شفافة. أعلى يمين طول الفيديو + كبير في الكارت الأخير. مالوش وجود في شركة الفواكه ولا سكينة/الأذكار ولا الإشارات ولا الشغل التجاري.",
    },
    "fruit-company": {
        "file": "logo-fruit-company.jpg",
        "name": "شركة الفواكه",
        "note": "اللوجو الوحيد المسموح لشركة الفواكه. أسفل يمين، ظاهر طول الفيديو، من غير قص ومن غير تعديل، والكلام اللي جواه يفضل زي ما هو.",
    },
    "alsalama-edu": {
        "file": "logo-alsalama-edu.png",
        "name": "السلامة لإنتاج المواد التعليمية",
        "note": "1536×1024 — لوجو البراند التعليمي اللي على الدروس.",
    },
    "pixel-alam": {
        "file": "logo-pixel-alam.png",
        "name": "عالم بكسِل",
        "note": "800×800 — لوجو السلسلة.",
    },
    "kazionat": {
        "file": "logo-kazionat.png",
        "name": "كازيونات",
        "note": "512×512 — أيقونة البراند المستخدمة على المنصة والتطبيق.",
    },
    "eng-rokia": {
        "file": "logo-eng-rokia.svg",
        "name": "Eng Rokia",
        "note": "SVG المستخدم على صفحة eng-rokia: مربع غامق بحرف R ونقطة خضرا.",
    },
}

THUMBS = {
    "logo-ahmed-salama.png": "thumb-ahmed-salama.webp",
    "logo-fruit-company.jpg": "thumb-fruit-company.webp",
    "logo-alsalama-edu.png": "thumb-alsalama-edu.webp",
    "logo-pixel-alam.png": "thumb-pixel-alam.webp",
    "logo-kazionat.png": "thumb-kazionat.webp",
    "logo-eng-rokia.svg": "thumb-eng-rokia.svg",
}


def thumb(path):
    return THUMBS.get(path, path)


TYPES = [
    {
        "id": "fruit-company",
        "name": "شركة الفواكه",
        "tag": "محتوى ترفيهي تعليمي في علوم الإدارة",
        "page": "https://kazionat-tanta.github.io/fruit-company/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": "logo-fruit-company.jpg", "position": "أسفل يمين، ظاهر طول الفيديو",
                 "size": "يظهر واضح في الركن من غير قص",
                 "rules": ["اللوجو ده هو الوحيد المسموح. أي لوجو فواكه تاني مرفوض.",
                           "من غير شعار «أحمد سلامه».",
                           "الكلام اللي جوه اللوجو يفضل زي ما هو، ممنوع تقصيه أو تشيله."]},
        "style": "كاست الفواكه الفوتوريالستيك والمكتب من «مشاكل الشركات»، بنفس الصور المرجعية المعتمدة. المشهد = صورة معتمدة + حركة كاميرا هادية (زوم/بان بسيط)، والشخصيات بتتحرك حركة صغيرة طبيعية بس (تنفس، رمش، ميل خفيف). على فلو: 9:16، مقطع ٨ ثواني، Veo 3.1 Lite، 720×1280 وبعدها 1080×1920.",
        "voice": "مصري بالكامل. مفيش أي صوت إنجليزي في أي نسخة: كل مقاطع فلو بتدخل من غير صوت (-an)، والتعليق المصري هو الصوت الوحيد. المكساج بمحدد صوت عند 0.95.",
        "length": {"typical": "٦٠–٩٠ ثانية", "notes": "الحلقة الحالية ٩١ ثانية طبيعي و٧٣ مسرّعة ×1.25."},
        "structure": ["هوك نصي في أول ثانية", "مشاهد الحوار (٨ ثواني للمشهد + تكملة بنفس الصورة بزوم هادي)", "كارت النهاية بلوجو الشركة"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع أي كتابة أو حروف على الصور المولّدة.",
                          "ممنوع صوت من مقاطع فلو.",
                          "ممنوع أي لوجو غير لوجو شركة الفواكه.",
                          "ممنوع تصريف كريدت على صورة مش متأكد منها."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "/memory/knowledge/preferences/video-content.md", "أحمد ٢٧ ديسمبر ٢٠٢٦ (لوجو الشركة الجديد)"],
    },
    {
        "id": "omma-azamaa",
        "name": "أمة العظماء",
        "tag": "سيرة شخصيات وأيام من تاريخ الأمة",
        "page": "https://kazionat-tanta.github.io/mawaqif-series/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": BADGE, "position": "أعلى يمين صغير + كبير في الكارت الأخير", "size": "صغير ومش مغطي على الوشوش",
                 "rules": ["شعار «أحمد سلامه» مطلوب هنا (مش من السلاسل المستثناة)."]},
        "style": "لوك «أهل الفضل»: صور AI مرسومة، زوم/بان هادي، كابشن كاريوكي، وكارت نهاية. «امشي علي دا» — أحمد اعتمده.",
        "voice": "تعليق عربي. اللهجة المصرية هي الافتراضي في كل شغلنا (مستنتجة، مش موثّقة نصًا للسلسلة دي).",
        "length": {"typical": "١:٠٨–١:٢٦", "notes": "٨ حلقات منشورة، من 1:08 لـ1:26."},
        "structure": ["كارت افتتاح", "صور مرسومة بحركة هادية + كابشن كاريوكي", "كارت نهاية باللوجو الكبير"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع تجسيد الأنبياء والعشرة المبشرين بالجنة.",
                          "ممنوع يبان وش أي صحابي: ضهر، ظل، إيد، أو لقطة واسعة."],
        "status": "الحلقات متوقفة؟ أحمد قال ٢٣ ديسمبر «كنسل الفيوهات الدينيه» ومحدش أكد إذا كانت السلسلة دي ضمنهم. اسأله قبل ما تنتج حلقة جديدة.",
        "sources": ["/memory/workstreams/active/ai-video-content.md", "/memory/knowledge/preferences/video-content.md"],
    },
    {
        "id": "khareetat-elhekaya",
        "name": "خريطة الحكاية",
        "tag": "خرائط وحكايات من مصر والمنطقة",
        "page": "https://kazionat-tanta.github.io/khareetat-elhekaya/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": BADGE, "position": "أعلى يمين + كبير في الكارت الأخير", "size": "صغير",
                 "rules": ["السقف ٩٠ ثانية للحلقة (وكيل، ١٧ ديسمبر)."]},
        "style": "الحلقة مبنية على خريطة: الخريطة هي البطل، حركة كاميرا على الخريطة، وحكاية المكان (سقارة، دهشور، دندرة، أبو سمبل، أبيدوس…).",
        "voice": "مصري.",
        "length": {"typical": "١:١٨–١:٣٦", "notes": "١٢ حلقة منشورة، أطولها 1:36."},
        "structure": ["خريطة + عنوان المكان", "حركة على الخريطة مع الحكاية", "كارت نهاية"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع تعدّي ٩٠ ثانية."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "/memory/knowledge/preferences/video-content.md"],
    },
    {
        "id": "doros-4",
        "name": "دروس رابعة ابتدائي",
        "tag": "علوم ودراسات اجتماعية — منهج الوزارة",
        "page": "https://kazionat-tanta.github.io/doros-4/",
        "accounts": ["صفحة doros-4", "منصة السلامة alsalama-edu.surge.sh"],
        "logo": {"file": "logo-alsalama-edu.png", "position": "لوجو السلامة على كل درس + الشعار الدائري أعلى يمين", "size": "واضح من غير ما يغطي المحتوى",
                 "rules": ["لوجو السلامة لإنتاج المواد التعليمية على كل درس (مسجّل في curriculum-lessons)."]},
        "style": "ستايل «ورق ودفتر» اللي أحمد اختاره من تلاتة. صور حقيقية من مصادر مفتوحة، والرسومات بس لما تشرح مفهوم. كل مصطلح مشروح، ومخططات توضيحية.",
        "voice": "صوت مدرّس مصري بالعامية المصرية (معتمد ١٦ ديسمبر). للأطفال: كلام بسيط من غير مصطلحات معقدة.",
        "length": {"typical": "١:٣٩–٢:١٠", "notes": "درس مركّز حوالي دقيقتين."},
        "structure": ["عنوان الدرس + الوحدة", "شرح بالصور الحقيقية", "ملخص/مخطط في الآخر"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع رسومات مكان الصور الحقيقية (أحمد طلب تعديل كل الفيديوهات لصور حقيقية، ١٦ و١٧ ديسمبر).",
                          "ممنوع مصطلحات معقدة للأطفال."],
        "sources": ["/memory/workstreams/active/curriculum-lessons.md", "/memory/knowledge/preferences/video-content.md", "صفحة doros-4"],
    },
    {
        "id": "doros-1",
        "name": "دروس أولى إعدادي",
        "tag": "دراسات اجتماعية — الترم الأول",
        "page": "https://kazionat-tanta.github.io/doros-1/",
        "accounts": ["صفحة doros-1"],
        "logo": {"file": "logo-alsalama-edu.png", "position": "لوجو السلامة على كل درس + الشعار الدائري أعلى يمين", "size": "واضح من غير ما يغطي المحتوى",
                 "rules": ["نفس قواعد رابعة بالظبط."]},
        "style": "نفس ستايل «ورق ودفتر» بتاع رابعة: صور حقيقية، رسومات للشرح بس، كل مصطلح مشروح.",
        "voice": "مصري مدرّس، نفس نبرة رابعة.",
        "length": {"typical": "٢:٥٢–٧:٤٩", "notes": "دروس أولى إعدادي أطول من رابعة — لحد 7:49 في المنشور."},
        "structure": ["عنوان الدرس + الوحدة", "شرح بالصور الحقيقية", "ملخص/مخطط"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع رسومات مكان الصور الحقيقية.", "ممنوع مصطلحات معقدة."],
        "sources": ["/memory/workstreams/active/curriculum-lessons.md", "صفحة doros-1"],
    },
    {
        "id": "malomat-el-naharda",
        "name": "معلومة النهاردة",
        "tag": "سلسلة يومية مرقّمة — التنمية البشرية",
        "page": "https://kazionat-tanta.github.io/tanmiya/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": BADGE, "position": "أعلى يمين + كبير في الكارت الأخير", "size": "صغير",
                 "rules": ["شعار أحمد سلامه مطلوب (مش من السلاسل المستثناة)."]},
        "style": "فيديو كلام هادي: خلفية واحدة، كابشن في الآخر، إيقاع مريح. الحلقة مرقّمة وبتنزل كل يوم الصبح.",
        "voice": "مصري هادي.",
        "length": {"typical": "١:١٤–٢:٠٥", "notes": "أقصر حلقة منشورة 0:22."},
        "structure": ["رقم الحلقة + المعلومة", "شرح قصير", "كارت نهاية"],
        "caption": "عنوان + أكتر هاشتاج منتشر. الوكيل بيبعت الكابشن مع الفيديو في الأب كل صبح.",
        "prohibitions": ["ممنوع رقم حلقة مكرر أو ترتيب مقلوب."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "صفحة tanmiya"],
    },
    {
        "id": "nasi7a-edareya",
        "name": "نصيحة إدارية",
        "tag": "نصيحة إدارة قصيرة بشخصية كارتون",
        "page": "https://kazionat-tanta.github.io/tanmiya/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": BADGE, "position": "أسفل يسار (ستايل ١٣ ديسمبر) — والقاعدة العامة بتقول أعلى يمين", "size": "صغير",
                 "rules": ["تعارض مفتوح: الستايل المعتمد بيحط اللوجو أسفل يسار، وقاعدة المستودع العامة بتقول أعلى يمين. محتاج قرار من أحمد."]},
        "style": "الشخصية في المكتب، كابشن عربي تحت، اللوجو أسفل يسار. التركيب: كارت هوك → الشخصية بتتكلم مع كابشن → كارت نهاية.",
        "voice": "مصري.",
        "length": {"typical": "١:١٦–٢:٠٥", "notes": "٢٣ حلقة اتعملوا."},
        "structure": ["كارت هوك", "الشخصية بتتكلم + كابشن", "كارت نهاية"],
        "caption": "عنوان + أكتر هاشتاج منتشر. أحمد طلب يشيل 💼 من أول الكابشن ويضيف هاشتاجين ترند.",
        "prohibitions": ["ممنوع إيموجي في أول الكابشن."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "/memory/knowledge/preferences/video-content.md"],
    },
    {
        "id": "railway-signals",
        "name": "إشارات السكة الحديد (Eng Rokia)",
        "tag": "علوم هندسية — إشارات السكة الحديد المصرية",
        "page": "https://eng-rokia.surge.sh/",
        "accounts": ["صفحة eng-rokia.surge.sh", "تبويب «علوم هندسية» في الصفحة الرئيسية"],
        "logo": {"file": "logo-eng-rokia.svg", "position": "لوجو Eng Rokia", "size": "واضح",
                 "rules": ["لوجو Eng Rokia بس.",
                           "ممنوع اسم «أحمد سلامه» في أي حلقة (أمر صريح، ١٦ ديسمبر)."]},
        "style": "شرح هندسي تقني: رسومات/صور للسكة والإشارات، لقطات من الميدان، تبسيط بدون تهويل. الحلقات الأساسية ٨ حلقات، والكورس المتقدم ٨ حلقات أعمق.",
        "voice": "مصري تقني واضح.",
        "length": {"typical": "١:٤٧–٢:٠٤ أساسي · ٣:٣٠–٣:٤٦ متقدم", "notes": "١٦ حلقة منشورة على الصفحة."},
        "structure": ["عنوان الحلقة + رقمها (أ١…)", "شرح بالرسم/الصورة", "ملخص"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع اسم أحمد سلامه.", "ممنوع أي لوجو تاني غير Eng Rokia."],
        "sources": ["/memory/knowledge/preferences/video-content.md", "/memory/workstreams/active/ai-video-content.md", "صفحة eng-rokia"],
    },
    {
        "id": "sakina-adhkar",
        "name": "سكينة / الأذكار",
        "tag": "دعاء وذكر — نص على الشاشة",
        "page": "https://kazionat-tanta.github.io/adhkar-series/",
        "accounts": ["تيك توك @5riyada — سكينة ٠٦:٠٠ و٢٣:٠٠", "الأذكار: متوقف"],
        "logo": {"file": None, "position": "من غير لوجو", "size": "—",
                 "rules": ["من غير شعار أحمد سلامه (الأذكار من السلاسل المستثناة)."]},
        "style": "مقطع دعاء: خلفية هادية واحدة، نص الدعاء على الشاشة، ملء الشاشة. مأخوذ من ريفرنس تيك توك أحمد بعته. الأذكار من حصن المسلم بسندها ودرجة الحديث.",
        "voice": "صوت هادي، من غير صدى («في صدي صوت وحش» — أحمد رفض الصدى). الموسيقى زي الريفرنس.",
        "length": {"typical": "~٢٥ ثانية لسكينة · ٠:٢٧–١:٢٩ للأذكار", "notes": "أذكار ~25 ثانية بأمر أحمد."},
        "structure": ["خلفية ثابتة", "نص الدعاء", "نهاية هادية"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع صدى في الصوت.", "ممنوع شعار أحمد سلامه."],
        "status": "٢٣ ديسمبر: أحمد قال «كنسل الفيوهات الدينيه»، وطلب نشر سكينة على @5riyada. سلسلة الأذكار وقفت، وسكينة شغالة على حساب ٥ رياضة. الحساب خرج من اللوجين ٢٣ ديسمبر ومحتاج تأكيد دخول من موبايله.",
        "sources": ["/memory/knowledge/preferences/video-content.md", "/memory/workstreams/active/five-riyada.md", "صفحة adhkar-series"],
    },
    {
        "id": "mawaqif",
        "name": "مواقف",
        "tag": "مواقف قصيرة مستقلة",
        "page": "https://kazionat-tanta.github.io/mawqif-series/",
        "accounts": ["تيك توك @user101669267"],
        "logo": {"file": BADGE, "position": "أعلى يمين + كبير في الكارت الأخير", "size": "صغير",
                 "rules": ["شعار أحمد سلامه مطلوب."]},
        "style": "موقف قصير مستقل بتبويب لوحده (رصاصة الفرح — حلقة ٤). كارت هوك في الأول، والمشهد بيكمل الحكاية.",
        "voice": "مصري.",
        "length": {"typical": "قصير — حسب الموقف", "notes": "مفيش طول موثّق للحلقة."},
        "structure": ["كارت هوك نصي", "الموقف", "كارت نهاية"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع ترفع حلقة من غير كارت الهوك (أحمد طلب إضافته وإعادة الرفع قبل كده)."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "/memory/knowledge/preferences/video-content.md"],
    },
    {
        "id": "pixel-alam",
        "name": "عالم بكسِل",
        "tag": "حلقات الكمبيوتر — الصف الرابع الابتدائي",
        "page": "https://kazionat-tanta.github.io/pixel-alam/",
        "accounts": ["صفحة pixel-alam"],
        "logo": {"file": "logo-pixel-alam.png", "position": "لوجو السلسلة + الشعار الدائري أعلى يمين", "size": "واضح",
                 "rules": ["لوجو عالم بكسِل هو لوجو السلسلة، والشعار الدائري أعلى يمين حسب القاعدة العامة."]},
        "style": "شرح كمبيوتر للأطفال بستايل بكسِل: شاشات ومخططات مبسطة، منهج الوزارة للصف الرابع (ICT).",
        "voice": "مصري بسيط للأطفال.",
        "length": {"typical": "١:٣٢–١:٥٢", "notes": "٥ حلقات منشورة."},
        "structure": ["عنوان الحلقة", "شرح بالشاشة/الرسم", "ملخص"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع مصطلحات معقدة للأطفال."],
        "sources": ["/memory/workstreams/active/ai-video-content.md", "صفحة pixel-alam"],
    },
    {
        "id": "kazionat-videos",
        "name": "فيديوهات كازيونات",
        "tag": "عروض وخدمات المنصة",
        "page": "https://kazionat.onrender.com",
        "accounts": ["يوتيوب @kazionat", "تيك توك @user101669267"],
        "logo": {"file": "logo-kazionat.png", "position": "لوجو كازيونات", "size": "واضح",
                 "rules": ["بالبراند مش بالاسم: ممنوع «أحمد سلامه».",
                           "رقم التواصل على المنصة: 01206984448."]},
        "style": "فيديو رأسي قصير لعرض خدمة أو عرض على المنصة: لقطات من المنصة/المنتجات + كارت عرض + دعوة للتاجر أو المشتري.",
        "voice": "مصري.",
        "length": {"typical": "٢٠–٤٠ ثانية", "notes": "نفس قواعد دليل الإعلان القصير."},
        "structure": ["هوك", "العرض", "دعوة (تاجر أو مشتري)"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع اسم أحمد سلامه.", "ممنوع تدّعي وجود تاجر أو مشترك حقيقي — المنصة بيانات تجريبية."],
        "sources": ["/memory/entities/projects/kazionat.md", "/memory/knowledge/preferences/video-content.md"],
    },
    {
        "id": "videodokan",
        "name": "فيديو دكانك",
        "tag": "إعلان منتج جاهز لتاجر",
        "page": "https://videodokan.surge.sh",
        "accounts": ["فورم الطلبات على الموقع", "الطلبات على إيميل أحمد"],
        "logo": {"file": None, "position": "لوجو المحل (بيجي من التاجر) + البراند «فيديو دكانك»", "size": "حسب صورة التاجر",
                 "rules": ["مفيش لوجو «فيديو دكانك» محفوظ كملف — الصفحة بتستخدم الاسم بخط الموقع.",
                           "ممنوع اسم أحمد سلامه."]},
        "style": "فيديو رأسي 1080×1920 بستايل المحل نفسه: ألوان المحل، لوجو المحل، والمنتج في الصورة. السعر بيظهر جوه الفيديو.",
        "voice": "صوت مصري واضح — راجل أو ست حسب الطلب (الصوت الافتراضي «Achird»).",
        "length": {"typical": "٢٠ / ٣٠ / ٤٠ ثانية", "notes": "التاجر بيختار المدة."},
        "structure": ["المنتج + الاسم", "العرض والسعر", "دعوة للتواصل"],
        "caption": "الكابشن بيتكتب مع الفيديو وبيتسلّم للتاجر.",
        "prohibitions": ["ممنوع صوت مش مصري (أحمد رفض نسختين قبل كده لهذا السبب).",
                          "الخدمة لمنتجات المحل بس."],
        "sources": ["/memory/entities/projects/videodokan.md", "صفحة videodokan.surge.sh"],
    },
    {
        "id": "product-ads",
        "name": "إعلانات المنتجات",
        "tag": "إعلان رأسي لشركة منتجات",
        "page": "https://kazionat-tanta.github.io/ads-playbook/",
        "accounts": ["صفحات العميل", "نماذج على kazionat-tanta.github.io/sarty-tab وsherif-tab"],
        "logo": {"file": None, "position": "لوجو العميل", "size": "حسب العميل",
                 "rules": ["لوجو العميل مش لوجو أحمد سلامه.", "البراند بيظهر أول مرة بين ٢٠٪ و٣٠٪ من مدة الفيديو، وبعدين يتكرر في النهاية."]},
        "style": "قواعد دليل الإعلان القصير: هوك في أول ثانيتين، صورة تتغير مع كل جملة، مفيش فريم أسود ومفيش صمت، إعلان واحد = رسالة واحدة = دعوة واحدة، والدعوة في آخر ٣ ثواني.",
        "voice": "تعليق مصري. الصوت فوق الموسيقى بـ6–9 dB. سلّم -14 LUFS وذروة -1 dBTP.",
        "length": {"typical": "٢٠–٤٠ ثانية · 1080×1920", "notes": "هيكل ٣٠ ثانية: هوك 0–3، مشكلة 3–8، إثبات، اعتراض، دعوة."},
        "structure": ["هوك (0–3ث)", "المشكلة", "الإثبات/العرض", "الاعتراض", "الدعوة (آخر ٣ث)"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع اسم أحمد سلامه.", "ممنوع صمت أو فريم أسود.", "ممنوع أكتر من دعوة واحدة."],
        "sources": ["/memory/workstreams/active/product-ad-outreach.md", "دليل الإعلان القصير kazionat-tanta.github.io/ads-playbook"],
    },
    {
        "id": "real-estate",
        "name": "العقارات",
        "tag": "إعلانات وحدات عقارية",
        "page": None,
        "accounts": ["تيك توك @waseetbelaomola — «وسيط بلا عمولة»", "قناة يوتيوب: مش موجودة (محتاجة توثيق هوية)"],
        "logo": {"file": None, "position": "لوجو «وسيط بلا عمولة»", "size": "—",
                 "rules": ["مفيش ملف لوجو محفوظ للحساب — مطلوب من أحمد.",
                           "ممنوع اسم أحمد سلامه."]},
        "style": "فيديو رأسي قصير للوحدة: صور حقيقية للوحدة أو المشروع، السعر والمساحة، ودعوة للتواصل. قواعد دليل الإعلان القصير للشورتس.",
        "voice": "مصري.",
        "length": {"typical": "٢٠–٤٠ ثانية", "notes": "نموذج اتعمل ٣٤ ثانية."},
        "structure": ["هوك بالوحدة/السعر", "تفاصيل الوحدة", "دعوة للتواصل"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع اختراع وحدة أو سعر: أحمد طلب وحدة حقيقية في الغربية والوكيل مالاقاش، فعمل نموذج من المنصورة ومسجّلش إنه اتنشر.",
                          "ممنوع اسم أحمد سلامه."],
        "sources": ["/memory/workstreams/active/real-estate-brokerage.md", "/memory/knowledge/facts/tiktok-publishing.md"],
    },
]

MISSING = [
    ("لوجو ٥ رياضة (@5riyada)", "مفيش ملف محفوظ في أي مستودع — بيتحط كصورة حساب على تيك توك."),
    ("لوجو «وسيط بلا عمولة» (@waseetbelaomola)", "مفيش ملف محفوظ — نفس الحكاية."),
    ("لوجو «فيديو دكانك»", "الصفحة بتستخدم الاسم بخط الموقع، مفيش ملف لوجو."),
    ("لوجوهات العملاء (سارتي، الشريف، بونيتي…)", "كل عميل بيبعت لوجوه، بتتحفظ مع مشروع العميل مش هنا."),
]

def esc(s):
    return html.escape(str(s), quote=True)

def card(t):
    logo_html = ""
    if t["logo"].get("file"):
        logo_html = f'<div class="logoTile"><img src="{esc(thumb(t["logo"]["file"]))}" alt="{esc(t["name"])}" loading="lazy"></div>'
    else:
        logo_html = '<div class="logoTile none"><span>من غير لوجو</span></div>'
    prohib = "".join(f"<li>{esc(p)}</li>" for p in t["prohibitions"])
    struct = "".join(f"<li>{esc(s)}</li>" for s in t["structure"])
    rules = "".join(f"<li>{esc(r)}</li>" for r in t["logo"]["rules"])
    page = f'<a class="pagelink" href="{esc(t["page"])}" target="_blank" rel="noopener">صفحة السلسلة ↗</a>' if t.get("page") else '<span class="pagelink dim">مفيش صفحة</span>'
    status = f'<div class="status"><b>الحالة:</b> {esc(t["status"])}</div>' if t.get("status") else ""
    accounts = " · ".join(esc(a) for a in t["accounts"])
    return f'''
<section class="card" id="{esc(t["id"])}">
  <div class="cardTop">
    {logo_html}
    <div class="cardHead">
      <h2>{esc(t["name"])}</h2>
      <p class="tag">{esc(t["tag"])}</p>
      <p class="acc">{accounts}</p>
    </div>
  </div>
  <dl>
    <div><dt>اللوجو</dt><dd>{esc(t["logo"]["position"])} — {esc(t["logo"]["size"])}<ul class="tight">{rules}</ul></dd></div>
    <div><dt>الستايل</dt><dd>{esc(t["style"])}</dd></div>
    <div><dt>الصوت</dt><dd>{esc(t["voice"])}</dd></div>
    <div><dt>الطول</dt><dd><b>{esc(t["length"]["typical"])}</b> — {esc(t["length"]["notes"])}</dd></div>
    <div><dt>التركيب</dt><dd><ul class="tight">{struct}</ul></dd></div>
    <div><dt>الكابشن</dt><dd>{esc(t["caption"])}</dd></div>
    <div><dt>ممنوعات</dt><dd><ul class="tight no">{prohib}</ul></dd></div>
  </dl>
  {status}
  <div class="cardFoot">{page}<span class="dim small">مرجع: {esc(" · ".join(t["sources"]))}</span></div>
</section>'''

def build_html():
    nav = "".join(f'<a class="chip" href="#{esc(t["id"])}">{esc(t["name"])}</a>' for t in TYPES)
    cards = "".join(card(t) for t in TYPES)
    g = GLOBAL
    gl = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    logos = "".join(
        f'<div class="lg"><img src="{esc(thumb(l["file"]))}" alt="{esc(l["name"])}"><div><b>{esc(l["name"])}</b><p>{esc(l["note"])}</p><code>{esc(l["file"])}</code></div></div>'
        for l in LOGOS.values())
    missing = "".join(f"<li><b>{esc(a)}</b> — {esc(b)}</li>" for a, b in MISSING)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مستودع الستايلات — أحمد سلامه</title>
<meta name="description" content="مرجع واحد لكل نوع فيديو: اللوجو الصح، الستايل، الصوت، الطول، الكابشن، والممنوعات.">
<style>
:root{{--bg:#0e0f11;--panel:#15171a;--panel-2:#191c20;--line:rgba(255,255,255,.085);--line-2:rgba(255,255,255,.05);--txt:#ece9e3;--muted:#97968f;--dim:#6d6c66;--gold:#c9a75a;--green:#16a34a}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{background:radial-gradient(120% 45% at 50% -10%,rgba(255,255,255,.06),transparent 60%),var(--bg);color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Kufi Arabic","Noto Sans Arabic",Tahoma,Arial,sans-serif;line-height:1.75;padding:0 0 48px}}
.wrap{{max-width:760px;margin:0 auto;padding:0 16px}}
nav{{position:sticky;top:0;z-index:5;background:rgba(14,15,17,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--line-2);padding:10px 0}}
.chips{{display:flex;gap:6px;overflow-x:auto;padding:0 16px;scrollbar-width:none}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;font-size:12px;color:#b9b7b0;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:5px 10px;background:rgba(255,255,255,.02);white-space:nowrap}}
.chip:active{{transform:scale(.97)}}
header{{padding:34px 0 10px;text-align:center}}
h1{{margin:0;font-size:clamp(26px,7vw,32px);font-weight:700}}
.lede{{margin:8px 0 0;font-size:13.5px;color:var(--muted)}}
.stamp{{margin-top:10px;font-size:11.5px;color:var(--dim)}}
.rule{{width:52px;height:2px;background:var(--gold);margin:16px auto 0;border-radius:2px;opacity:.8}}
h2.sect{{font-size:15px;margin:30px 0 10px;color:var(--gold);font-weight:700}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px 16px}}
.panel ul{{margin:6px 0 0;padding-inline-start:18px;font-size:13.5px;color:#cfccc4}}
.panel ul li{{margin:4px 0}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:16px;margin:14px 0;scroll-margin-top:64px}}
.cardTop{{display:flex;gap:12px;align-items:flex-start}}
.logoTile{{flex:0 0 84px;width:84px;height:84px;border-radius:14px;background:#fff;display:flex;align-items:center;justify-content:center;overflow:hidden;border:1px solid var(--line)}}
.logoTile img{{width:100%;height:100%;object-fit:contain}}
.logoTile.none{{background:var(--panel-2);color:var(--dim);font-size:10.5px;text-align:center;padding:6px}}
.cardHead h2{{margin:0;font-size:17px}}
.tag{{margin:2px 0 0;font-size:12.5px;color:var(--muted)}}
.acc{{margin:4px 0 0;font-size:11.5px;color:var(--dim)}}
dl{{margin:12px 0 0}}
dl>div{{border-top:1px solid var(--line-2);padding:9px 0}}
dt{{font-size:11.5px;color:var(--gold);font-weight:700;margin-bottom:2px}}
dd{{margin:0;font-size:13.5px;color:#dcd9d2}}
ul.tight{{margin:4px 0 0;padding-inline-start:16px;font-size:13px}}
ul.tight li{{margin:2px 0}}
ul.no li::marker{{color:#e06c5a}}
.status{{margin-top:10px;background:rgba(224,108,90,.08);border:1px solid rgba(224,108,90,.25);border-radius:12px;padding:9px 12px;font-size:12.5px;color:#f0cdc7}}
.cardFoot{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;justify-content:space-between;margin-top:12px}}
.pagelink{{font-size:12.5px;color:#9fd0ff;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:4px 10px}}
.pagelink.dim{{color:var(--dim)}}
.small{{font-size:10.5px;max-width:62%}}
.lg{{display:flex;gap:12px;align-items:center;background:var(--panel-2);border:1px solid var(--line-2);border-radius:14px;padding:10px;margin:8px 0}}
.lg img{{width:64px;height:64px;object-fit:contain;background:#fff;border-radius:10px;flex:0 0 64px}}
.lg b{{font-size:13px}}
.lg p{{margin:2px 0;font-size:12px;color:var(--muted)}}
.lg code{{font-size:10.5px;color:var(--dim);direction:ltr;display:block}}
footer{{text-align:center;color:var(--dim);font-size:11.5px;margin-top:26px}}
</style>
</head>
<body>
<nav><div class="chips">{nav}</div></nav>
<div class="wrap">
<header>
  <h1>مستودع الستايلات</h1>
  <p class="lede">كل نوع فيديو في مكان واحد: اللوجو الصح، الستايل، الصوت، الطول، الكابشن، والممنوعات. أي وكيل يقرأ من هنا قبل ما ينتج.</p>
  <div class="rule"></div>
  <p class="stamp">آخر تحديث: ٢٧ ديسمبر ٢٠٢٦ · <a href="specs.json" style="color:#9fd0ff">specs.json</a></p>
</header>

<div class="panel" style="border-color:rgba(201,167,90,.45);background:rgba(201,167,90,.06);margin-top:6px">
  <b style="font-size:12px;color:var(--gold);display:block">أول خطوة في أي أمر جديد</b>
  <div style="font-size:13.5px;color:#efe7d6;margin-top:4px">{esc(FIRST_RULE)}</div>
</div>

<h2 class="sect">قواعد بتتكرر في كل الأنواع</h2>
<div class="panel">
  <b style="font-size:13px">اللوجو والعلامة</b>
  <ul>{gl(g["watermark"])}</ul>
  <b style="font-size:13px;display:block;margin-top:10px">الصوت</b>
  <ul><li>{esc(g["voice"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">الكابشن</b>
  <ul><li>{esc(g["caption"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">الصورة</b>
  <ul><li>{esc(g["picture"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">المحظور الشرعي</b>
  <ul><li>{esc(g["faith"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">النشر</b>
  <ul><li>{esc(g["publish"])}</li><li>{esc(g["tiktok"])}</li></ul>
</div>

<h2 class="sect">الأنواع (١٥)</h2>
{cards}

<h2 class="sect">اللوجوهات المحفوظة</h2>
<div class="panel">{logos}</div>

<h2 class="sect">لوجوهات ناقصة</h2>
<div class="panel"><ul>{missing}</ul></div>

<footer>مستودع ستايلات أحمد سلامه · specs.json هو المرجع اللي الوكلاء بتقراه</footer>
</div>
</body>
</html>
'''

def build_specs():
    return {
        "first_rule": FIRST_RULE,
        "version": 1,
        "updated": UPDATED,
        "owner": "أحمد سلامه",
        "global_rules": GLOBAL,
        "logos": LOGOS,
        "types": [
            {
                "id": t["id"],
                "name": t["name"],
                "tag": t["tag"],
                "page": t["page"],
                "accounts": t["accounts"],
                "logo": t["logo"],
                "visual_style": t["style"],
                "voice": t["voice"],
                "length": t["length"],
                "structure": t["structure"],
                "caption_rules": t["caption"],
                "prohibitions": t["prohibitions"],
                "status": t.get("status"),
                "sources": t["sources"],
            } for t in TYPES
        ],
        "missing_logos": [{"item": a, "note": b} for a, b in MISSING],
    }

if __name__ == "__main__":
    (OUT / "index.html").write_text(build_html(), encoding="utf-8")
    (OUT / "specs.json").write_text(json.dumps(build_specs(), ensure_ascii=False, indent=2), encoding="utf-8")
    print("ok", (OUT / "index.html").stat().st_size, (OUT / "specs.json").stat().st_size)
