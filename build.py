#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحة مستودع الستايلات و specs.json من مصدر واحد."""
import json, html, pathlib

OUT = pathlib.Path(__file__).parent
UPDATED = "2027-01-01"

BADGE = "logo-ahmed-salama.png"

MUST_READ = "أي فيديو هيتنفذ، لازم ترجع للمستودع تراجع التعليمات الأول."

VOICES = [
    {"voice": "Algenib", "engine": "Gemini TTS", "dialect": "عامية مصرية",
     "rule": "حلقة بصوت Algenib → السكريبت عامية مصرية."},
    {"voice": "ar-EG-ShakirNeural", "engine": "edge-tts (Shakir)", "dialect": "فصحى",
     "rule": "حلقة بصوت edge-tts / ar-EG-ShakirNeural → السكريبت فصحى دايمًا."},
]

GLOBAL = {
    "watermark": [
        "شركة الفواكه وسكينة/الأذكار: من غير لوجو أحمد سلامه خالص.",
        "إشارات السكة الحديد: لوجو Eng Rokia بس، وممنوع اسم أحمد سلامه.",
        "باقي السلاسل: اللوجو الدائري «د. أحمد سلامه» أعلى يمين طول الفيديو + كبير في الكارت الأخير.",
        "الفيديوهات التجارية (عروض الخدمات، خطابات المدارس، إعلانات الشركات): بالبراند مش بالاسم، من غير «أحمد سلامه».",
    ],
    "voice": "الصوت مصري دايمًا. أي صوت مش مصري مرفوض (اترفض أكتر من مرة: «الصوت مش مصري خالص»).",
    "voice_dialect": "قاعدة أحمد (١ يناير ٢٠٢٧): صوت edge-tts (Shakir) = السكريبت بتاعه فصحى دايمًا. حلقة بـAlgenib = السكريبت عامية مصرية، وحلقة بـedge-tts / ar-EG-ShakirNeural = السكريبت فصحى.",
    "caption": "الكابشن = عنوان + أكتر هاشتاج منتشر. مفيش إيموجي في الأول، ومفيش كابشن طويل.",
    "picture": "9:16 و1080×1920 هو الافتراضي. المحتوى المعلوماتي والتعليمي بصور حقيقية، وأمة العظماء استثناء معتمد بصور AI مرسومة.",
    "faith": "ممنوع تجسيد الأنبياء والعشرة المبشرين بالجنة. الصحابة: مفيش وش (ضهر، ظل، إيد، لقطة واسعة).",
    "publish": "كل فيديو يترفع على صفحة سلسلته. اللي بيدوس نشر هو أحمد، إلا لو قال «انشر».",
    "tiktok": "علامة المحتوى المولّد بالـAI تتفعّل وقت الرفع (تيك توك مش بتسمح بتفعيلها بعد النشر).",
}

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


WORKFLOW = {
    "title_ar": "سير العمل",
    "title_en": "Workflow",
    "rule_ar": "أي طلب فيديو من أحمد يمشي بالترتيب ده، ومفيش خطوة من غير اللي قبلها.",
    "rule_en": "Every video request from Ahmed follows this order; no step happens without the one before it.",
    "steps": [
        {"n": 1,
         "ar": "الفكرة تتاخد لشات جي بي تي (حساب أحمد).",
         "en": "Take the idea to ChatGPT on Ahmed's account."},
        {"n": 2,
         "ar": "شات جي بي تي يكتب السكريبت + البرومبت القوي للفيديو.",
         "en": "ChatGPT writes the script plus the strong prompt for the video."},
        {"n": 3,
         "ar": "يكتب برومبت لكل صورة/مشهد على حدة.",
         "en": "It writes a separate prompt for every image/scene."},
        {"n": 4,
         "ar": "برومبتات الصور تتولد على فلو (صور ثابتة مجانية، الفيديو المتحرك بالرصيد).",
         "en": "The image prompts are generated on Flow (stills are free, animated video uses credits)."},
        {"n": 5,
         "ar": "التركيب (صوت مصري + لوجو + كابشن) والتسليم لأحمد للمراجعة قبل أي نشر.",
         "en": "Assembly (Egyptian voice + logo + caption) and delivery to Ahmed for review before any publishing."},
    ],
    "styles": [
        {"id": "whatif-3d-2d",
         "name_ar": "ستايل «ماذا لو» — بيئة ٣D + شخصية ٢D",
         "name_en": "What If style — 3D cartoon scene with a 2D outlined character",
         "applies_to": ["ماذا لو"],
         "rule_ar": "البيئة ٣D كارتونية نضيفة (شارع/أوضة/مطبخ/مكتب) بإضاءة ناعمة وألوان دافية وتفاصيل حقيقية في الخلفية. الشخصية كارتون ٢D بخط أسود عريض وألوان فلات ووش معبّر، وبتتحط في المشهد بإضاءة وظل وتماس أرضي — مش لاصقة فوق الخلفية. ممنوع صورة على صورة: مفيش قصاصة عايمة فوق خلفية، ومفيش كروت متراكبة، ومفيش صورة جوه صورة. إيقاع سريع: المرجع ٢٣ لقطة في ٣٩ ثانية (~١.٧ ثانية للقطة). مونتاج قوي: حركة كاميرا حقيقية على كل لقطة، انتقالات متغيرة، قطع على الضربات، ومؤثرات (جزيئات، ضوء، شيك، تعريض وتدرّج لوني، ومؤثرات صوتية على القطع). ممنوع سلايد شو. الصوت بيحدد لهجة السكريبت: Algenib → عامية مصرية (مع التعليمة: native Egyptian male in his thirties talking casually to a friend, everyday street Egyptian, not Modern Standard Arabic, not a formal narrator)، وedge-tts / ar-EG-ShakirNeural → فصحى. Achird بديل احتياطي بس، Charon مرفوض، وممنوع نبرة مذيع في أي صوت. اللوجو «أحمد سلامه» أعلى يمين، صغير وثابت. الستايل ده لسلسلة «ماذا لو» بس.",
         "rule_en": "Clean 3D cartoon environment (street/room/kitchen/office) with soft light, warm colors and real background detail. The character is 2D cartoon with thick black outlines, flat colors and an expressive face, placed inside the scene with matching light, shadow and ground contact — never pasted flat over the background. No image-on-image: no floating cutout over a backdrop, no stacked cards, no picture inside a picture. Fast pace: the reference is 23 shots in 39 seconds (~1.7 s per shot). Strong editing: real camera move on every shot, varied transitions, cuts on the beats, and effects (particles, light, shake, exposure and color grade, sound effects on cuts). No slideshows. Voice is locked to Algenib (Egyptian colloquial, approved by Ahmed after hearing a sample) with the instruction: native Egyptian male in his thirties talking casually to a friend, everyday street Egyptian, not Modern Standard Arabic, not a formal narrator. Achird is the backup only, Charon is rejected. No Modern Standard, no narrator tone. The «أحمد سلامه» logo sits small and fixed top-right. This style is for the «ماذا لو» (What If) series only."},
    ],
}

HOOKS = json.loads(r'''{
 "types": {
  "real-estate": {
   "set_id": "real-estate",
   "cards": [
    "قبل ما تسلّم الشقة",
    "السعر ده يستاهل؟",
    "٣ حاجات اتأكد منها",
    "مفيش عمولة عليك",
    "الغلطة اللي بتكلفك آلاف"
   ],
   "palette": {
    "bg": "#0b5d57",
    "accent": "#f3d79b",
    "ink": "#fbfbf8"
   },
   "font": "Cairo 900",
   "logo": "براند «وسيط بلا عمولة» أعلى يمين — من غير لوجو أحمد سلامه",
   "sheet": "hook-real-estate.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "fruit-company": {
   "set_id": "fruit-company",
   "cards": [
    "إجازات آخر السنة",
    "مين هيشتغل بدالك؟",
    "المدير قال تمام",
    "الفريق كله مسافر",
    "العميل مستني ومفيش حد"
   ],
   "palette": {
    "bg": "#fbf6ef",
    "accent": "#c2622a",
    "ink": "#120e0b"
   },
   "font": "Cairo 900",
   "logo": "لوجو شركة الفواكه أسفل يمين على بلاطة كريمي — من غير لوجو أحمد",
   "sheet": "hook-fruit-company.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "malomat-el-naharda": {
   "set_id": "malomat-el-naharda",
   "cards": [
    "ليه بنتعب بسرعة؟",
    "دماغك بتشتغل امتى؟",
    "حاجة صغيرة بتفرق",
    "جربها النهاردة",
    "المعلومة اللي هتفيدك"
   ],
   "palette": {
    "bg": "#1d3a33",
    "accent": "#f6efdf",
    "ink": "#faf8f4"
   },
   "font": "IBM Plex Sans Arabic 700",
   "logo": "اللوجو الدائري أعلى يمين + رقم الحلقة",
   "sheet": "hook-malomat-el-naharda.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "nasi7a-edareya": {
   "set_id": "nasi7a-edareya",
   "cards": [
    "اجتماع من غير أجندة",
    "القرار اللي بيتأجل",
    "مديرك بيعمل كده؟",
    "فريق بيسيب الشغل",
    "نصيحة واحدة تكفي"
   ],
   "palette": {
    "bg": "#0e2a33",
    "accent": "#e8dcc2",
    "ink": "#fbfaf7"
   },
   "font": "Cairo 900",
   "logo": "لوجو أحمد أسفل يسار (الستايل المعتمد ١٣ ديسمبر) — القاعدة العامة أعلى يمين لباقي الأنواع",
   "sheet": "hook-nasi7a-edareya.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "doros-4": {
   "set_id": "doros-4",
   "cards": [
    "الجهاز الهضمي",
    "حالات المادة",
    "دورة الماء في الطبيعة",
    "المقياس والخريطة",
    "الطاقة وتحولاتها"
   ],
   "palette": {
    "bg": "#fffdf7",
    "accent": "#12263a",
    "ink": "#ffc247"
   },
   "font": "Cairo 900",
   "logo": "لوجو السلامة التعليمي أسفل يسار + الدائري أعلى يمين",
   "sheet": "hook-doros-4.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "doros-1": {
   "set_id": "doros-1",
   "cards": [
    "الموقع والمساحة",
    "الحضارة المصرية القديمة",
    "المناخ والنشاط",
    "توزيع السكان",
    "الموارد الطبيعية"
   ],
   "palette": {
    "bg": "#fffdf7",
    "accent": "#12263a",
    "ink": "#ffc247"
   },
   "font": "Cairo 900",
   "logo": "لوجو السلامة التعليمي أسفل يسار + الدائري أعلى يمين",
   "sheet": "hook-doros-1.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "omma-azamaa": {
   "set_id": "omma-azamaa",
   "cards": [
    "عماد الدين زنكي",
    "الإمام مالك",
    "الرجل اللي وحّد الشام",
    "موقف غيّر تاريخ",
    "سيرة تستاهل"
   ],
   "palette": {
    "bg": "#f6efdf",
    "accent": "#c2a463",
    "ink": "#1f1b16"
   },
   "font": "Amiri 700",
   "logo": "اللوجو الدائري أعلى يمين + كبير في الكارت الأخير",
   "sheet": "hook-omma-azamaa.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "khareetat-elhekaya": {
   "set_id": "khareetat-elhekaya",
   "cards": [
    "تحت رمال سقارة",
    "دهشور",
    "دندرة",
    "أبيدوس",
    "أبو سمبل"
   ],
   "palette": {
    "bg": "#f4e7c9",
    "accent": "#8d6b26",
    "ink": "#3a2d12"
   },
   "font": "Cairo 900",
   "logo": "اللوجو الدائري أعلى يمين",
   "sheet": "hook-khareetat-elhekaya.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "sakina-adhkar": {
   "set_id": "sakina-adhkar",
   "cards": [
    "اللهم إني أسألك العفو والعافية",
    "حسبي الله ونعم الوكيل",
    "دعاء يكفيك كل هم",
    "اللهم اجعلنا من الصالحين",
    "ذكر يهدّي القلب"
   ],
   "palette": {
    "bg": "#0d1a15",
    "accent": "#c9b98f",
    "ink": "#f7faf6"
   },
   "font": "Amiri 700",
   "logo": "من غير لوجو أحمد خالص",
   "sheet": "hook-sakina-adhkar.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "mawaqif": {
   "set_id": "mawaqif",
   "cards": [
    "موقف في ثانية",
    "اللي حصل في الشارع",
    "فرحة على غير ميعاد",
    "قصة قصيرة",
    "آخر اليوم"
   ],
   "palette": {
    "bg": "#1a1512",
    "accent": "#c2a463",
    "ink": "#f6efdf"
   },
   "font": "Aref Ruqaa 700",
   "logo": "اللوجو الدائري أعلى يمين",
   "sheet": "hook-mawaqif.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "pixel-alam": {
   "set_id": "pixel-alam",
   "cards": [
    "إيه هو الكمبيوتر؟",
    "أجزاء الكمبيوتر",
    "الملفات والفولدرات",
    "الإنترنت",
    "الأمان على النت"
   ],
   "palette": {
    "bg": "#12263a",
    "accent": "#ff7a00",
    "ink": "#fff7ec"
   },
   "font": "Baloo Bhaijaan 2 800",
   "logo": "لوجو عالم بكسِل أسفل يسار + الدائري أعلى يمين",
   "sheet": "hook-pixel-alam.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "railway-signals": {
   "set_id": "railway-signals",
   "cards": [
    "إشارة الدخول",
    "التحويلة",
    "السيمافور",
    "دايرة الإشارة",
    "أعطال الإشارات"
   ],
   "palette": {
    "bg": "#0e1a24",
    "accent": "#22c55e",
    "ink": "#e9eff4"
   },
   "font": "Cairo 900",
   "logo": "لوجو Eng Rokia أعلى يمين على بلاطة فاتحة — ممنوع اسم أحمد سلامه",
   "sheet": "hook-railway-signals.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "kazionat-videos": {
   "set_id": "kazionat-videos",
   "cards": [
    "اعرض منتجك",
    "اشتري من مكانك",
    "تجار طنطا",
    "عرض في دقيقة",
    "الطلب بيوصلك"
   ],
   "palette": {
    "bg": "#0b1b2b",
    "accent": "#ff9a3c",
    "ink": "#fdfcf9"
   },
   "font": "Cairo 900",
   "logo": "لوجو كازيونات أعلى يمين + سطر البراند والرقم تحت العنوان",
   "sheet": "hook-kazionat-videos.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "videodokan": {
   "set_id": "videodokan",
   "cards": [
    "إعلان لمحلك",
    "منتجك في فيديو",
    "السعر جوه الفيديو",
    "٢٠ ثانية تكفي",
    "اطلب إعلانك"
   ],
   "palette": {
    "bg": "#e8b54b",
    "accent": "#1f7a4d",
    "ink": "#0b1b2b"
   },
   "font": "Cairo 900",
   "logo": "بادج «فيديو دكانك» أعلى يمين + مكان مخصص للوجو المحل على الصورة",
   "sheet": "hook-videodokan.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  },
  "product-ads": {
   "set_id": "product-ads",
   "cards": [
    "عرض محدود",
    "جديد عندنا",
    "قبل ما تشتري",
    "خصم النهاردة",
    "اطلبه دلوقتي"
   ],
   "palette": {
    "bg": "#0b5d57",
    "accent": "#fff5c2",
    "ink": "#ffffff"
   },
   "font": "Cairo 900",
   "logo": "بالبراند، من غير اسم أحمد",
   "sheet": "hook-product-ads.webp",
   "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
  }
 },
 "seasonal": [
  {
   "id": "year-2026",
   "name": "٢٠٢٦ — نهاية السنة",
   "tag": "مجموعة موسمية مستقلة (مش من الـ١٥)",
   "hook_cards": {
    "set_id": "year-2026",
    "cards": [
     "سنة عدّت",
     "آخر يوم في ٢٠٢٦",
     "اللي اتعلمناه",
     "خطة ٢٠٢٧",
     "شكرًا ٢٠٢٦"
    ],
    "palette": {
     "bg": "#0b1020",
     "accent": "#d9a44a",
     "ink": "#f7efdf"
    },
    "font": "Cairo 900",
    "logo": "اللوجو الدائري أعلى يمين — مجموعة موسمية مستقلة",
    "sheet": "hook-year-2026.webp",
    "status": "مسجّل للمعاينة — مش معتمد نهائي لحد ما أحمد يختار"
   }
  }
 ]
}''')

def hook_section():
    return """<h2 class="sect" id="hook-cards">كروت الهوك</h2>
<div class="panel" style="font-size:13px;color:#cfccc4">
لكل ستايل مجموعة كروت هوك ثابتة: ٥ عناوين بألوان الستايل وخطه ولوجوه. مفيش تغيير في أي مجموعة إلا بكلام من أحمد، والمصدر الوحيد للبيانات هو <a href="specs.json" style="color:#9fd0ff">specs.json</a>.
<p id="hookCount" style="margin:10px 0 0;font-size:12.5px;color:#c9a75a"></p>
</div>
<div id="hookCards"></div>
<script>
(function(){
  var box=document.getElementById('hookCards');
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function render(title,items){
    var h=document.createElement('h2'); h.className='sect'; h.textContent=title; box.appendChild(h);
    var any=false;
    items.forEach(function(it){
      var k=it.hook_cards; if(!k) return; any=true;
      var d=document.createElement('div'); d.className='card'; d.id='hk-'+it.id;
      var sw=['bg','accent','ink'].map(function(key){
        var v=(k.palette||{})[key]||'';
        return '<span style="display:inline-flex;align-items:center;gap:6px;margin-left:12px;font-size:11.5px;color:#97968f"><i style="width:18px;height:18px;border-radius:6px;border:1px solid rgba(255,255,255,.2);display:inline-block;background:'+esc(v)+'"></i><code style="direction:ltr">'+esc(v)+'</code></span>';
      }).join('');
      var list=(k.cards||[]).map(function(t){return '<li>'+esc(t)+'</li>';}).join('');
      d.innerHTML='<div style="display:flex;justify-content:space-between;gap:10px;align-items:baseline">'+
        '<div><h2 style="margin:0;font-size:16px">'+esc(it.name)+'</h2>'+
        (it.tag?'<p class="tag" style="margin:2px 0 0">'+esc(it.tag)+'</p>':'')+'</div>'+
        '<code style="font-size:10.5px;color:#6d6c66;direction:ltr">'+esc(it.id)+'</code></div>'+
        '<div style="margin-top:10px">'+sw+'</div>'+
        '<ol style="margin:10px 0 0;padding-inline-start:20px;font-size:13.5px">'+list+'</ol>'+
        '<dl><div><dt>الخط</dt><dd>'+esc(k.font)+'</dd></div><div><dt>اللوجو</dt><dd>'+esc(k.logo)+'</dd></div></dl>'+
        (k.sheet?'<a href="'+esc(k.sheet)+'" target="_blank" rel="noopener" style="display:block;margin-top:12px;text-decoration:none"><img src="'+esc(k.sheet)+'" alt="شيت كروت '+esc(it.name)+'" loading="lazy" style="max-width:100%;max-height:420px;width:auto;display:block;margin:0 auto;border-radius:14px;border:1px solid rgba(255,255,255,.085)"><span style="display:block;text-align:center;font-size:11.5px;color:#9fd0ff;margin-top:6px">الشيت كامل ↗</span></a>':'')+
        '<p style="margin:10px 0 0;font-size:11.5px;color:#6d6c66">'+esc(k.status)+'</p>';
      box.appendChild(d);
    });
    if(!any && h.parentNode) h.parentNode.removeChild(h);
  }
  fetch('specs.json',{cache:'no-store'}).then(function(r){return r.json();}).then(function(d){
    var T=(d.types||[]).filter(function(t){return t.hook_cards;}).length;
    var S=(d.seasonal||[]).filter(function(t){return t.hook_cards;}).length;
    var c=document.getElementById('hookCount');
    if(c) c.textContent='المجموع: '+(T+S)+' مجموعة — '+T+' نوع + '+S+' موسمي.';
    render('الأنواع ('+T+')',(d.types||[]));
    render('موسمي ('+S+')',(d.seasonal||[]));
  }).catch(function(){box.innerHTML='<div class="panel">تعذّر قراءة specs.json — افتح الصفحة من لينك الموقع.</div>';});
})();
</script>
"""

def thumb(path):
    return THUMBS.get(path, path)


TYPES = [
    {
        "id": "whatif",
        "name": "ماذا لو",
        "tag": "سلسلة افتراضات: إيه اللي يحصل لو حصل كذا؟",
        "page": "",
        "accounts": ["لسه مفيش صفحة مخصصة للسلسلة — الرفع بيقف عند أحمد وهو اللي ينشر"],
        "logo": {"file": BADGE, "position": "أعلى يمين، صغير وثابت طول الفيديو", "size": "صغير ومش مغطي على المشهد",
                 "rules": ["شعار «أحمد سلامه» أعلى يمين طول الفيديو.",
                           "المرجع البصري اللي أحمد عمله بنفسه (net24) مفيهوش لوجو — هو مرجع للستايل بس، والحلقات بتطلع باللوجو."]},
        "style": "بيئة ٣D كارتونية نضيفة (شارع/أوضة/مطبخ/مكتب) بإضاءة ناعمة وألوان دافية وتفاصيل حقيقية في الخلفية. الشخصية كارتون ٢D بخط أسود عريض وألوان فلات ووش معبّر، وبتتحط في المشهد بإضاءة وظل وتماس أرضي — مش لاصقة فوق الخلفية. ممنوع صورة على صورة. إيقاع سريع: المرجع ٢٣ لقطة في ٣٩ ثانية (~١.٧ ثانية للقطة). مونتاج قوي: حركة كاميرا حقيقية على كل لقطة، انتقالات متغيرة، قطع على الضربات، ومؤثرات (جزيئات، ضوء، شيك، تعريض وتدرّج لوني، ومؤثرات صوتية على القطع).",
        "voice": "قاعدة الصوت واللهجة (أحمد ١ يناير ٢٠٢٧): صوت Algenib → السكريبت عامية مصرية، والتعليمة المرفقة بيه: native Egyptian male in his thirties talking casually to a friend, everyday street Egyptian, not Modern Standard Arabic, not a formal narrator. وصوت edge-tts / ar-EG-ShakirNeural (Shakir) → السكريبت فصحى. Achird بديل احتياطي بس لو Algenib مش متاح. Charon مرفوض (أحمد رفضه). ممنوع نبرة مذيع في أي صوت.",
        "length": {"typical": "٤٠–٩٠ ثانية", "notes": "المرجع ٣٩ ثانية بـ٢٣ لقطة (~١.٧ ثانية للقطة). المرجع اللي أحمد عمله بنفسه أفقي 1920×1080، لكن الحلقات بتطلع راسي 1080×1920 للتيك توك."},
        "structure": ["هوك في أول ثانية", "لقطات قصيرة سريعة، كل لقطة تكوين واحد مالي الشاشة", "قطع على الضربات + انتقالات متغيرة", "كارت نهاية باللوجو"],
        "caption": "عنوان + أكتر هاشتاج منتشر. مفيش إيموجي في الأول.",
        "prohibitions": ["ممنوع صورة على صورة: مفيش قصاصة عايمة فوق خلفية، ومفيش كروت متراكبة، ومفيش صورة جوه صورة.",
                          "ممنوع سلايد شو.",
                          "ممنوع نبرة مذيع في الصوت. الفصحى مسموحة بس مع صوت edge-tts (Shakir)؛ مع Algenib السكريبت عامية مصرية.",
                          "الستايل ده لسلسلة «ماذا لو» بس — ممنوع على أي سلسلة تانية."],
        "sources": ["/downloads/net24-web-cbc9c5a1.mp4 — المرجع اللي أحمد عمله بنفسه (٣٩ ثانية، ٢٣ لقطة، ١ يناير ٢٠٢٧)",
                    "أحمد ١ يناير ٢٠٢٧: «دا هيبقي ستايل ماذا لو — ثبته واعمله دايما»"],
    },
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
        "must": ["مع كل فيديو فواكه، ترفع صورة الشخصيات المرجعية مع الطلب — كل مرة، مش مرة واحدة.",
                 "السبب: Flow's Character المخزّن مش بيثبت هوية الفاكهة (البطيخة طلعت تفاحة)، فالهوية لازم تيجي من الصور المرجعية في كل توليد."],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع توليد فيديو فواكه من غير رفع صور الشخصيات المرجعية مع الطلب (كل مرة، مش مرة واحدة).",
                          "ممنوع أي كتابة أو حروف على الصور المولّدة.",
                          "ممنوع صوت من مقاطع فلو.",
                          "ممنوع أي لوجو غير لوجو شركة الفواكه.",
                          "ممنوع تصريف كريدت على صورة مش متأكد منها."],
        "chars_anchor": "#characters-fruit",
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
        "caption": "استثناء معتمد: عنوان + سطرين وصف + ٨ هاشتاجات (مش عنوان + هاشتاج واحد). ده الشكل اللي اتسلّم ٢٤ مرة ومتفق عليه من أول السلسلة — ممنوع تغييره.",
        "prohibitions": ["ممنوع تعدّي ٩٠ ثانية.", "ممنوع ترجّع الكابشن لقاعدة «عنوان + هاشتاج» العامة — السلسلة دي ليها شكلها المعتمد (عنوان + سطرين وصف + ٨ هاشتاجات)."],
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
        "id": "revision",
        "name": "مراجعة",
        "tag": "مراجعة المنهج — ٣ إعدادي و٣ ثانوي",
        "page": None,
        "accounts": ["مفيش صفحة مخصصة مسجلة للنوع ده — الرفع بيقف عند أحمد"],
        "logo": {"file": BADGE, "position": "الشعار الدائري «أحمد سلامه» أعلى يمين", "size": "صغير وواضح",
                 "rules": ["الشعار الدائري «أحمد سلامه» بس.",
                           "من غير لوجو «السلامة لإنتاج المواد التعليمية» — ده اللي بيفرقه عن doros-4 وdoros-1 اللي عليهم لوجو السلامة كمان (أمر أحمد ١ يناير ٢٠٢٧)."]},
        "style": "لسه مفيش ستايل معتمد للمراجعة. الافتراضي لحد ما أحمد يحدد: نفس أسلوب الدروس (صور حقيقية + شرح + ملخص) مع تركيز على المراجعة السريعة.",
        "voice": "قاعدة الصوت واللهجة العامة: Algenib → السكريبت عامية مصرية، وedge-tts / ar-EG-ShakirNeural → السكريبت فصحى.",
        "length": {"typical": "لسه مش محدد", "notes": "أول حلقة بتتنفذ ١ يناير ٢٠٢٧."},
        "structure": ["عنوان المراجعة + الصف", "مراجعة النقط الأساسية", "ملخص/أسئلة"],
        "caption": "عنوان + أكتر هاشتاج منتشر.",
        "prohibitions": ["ممنوع لوجو «السلامة لإنتاج المواد التعليمية» — الشعار الدائري بس."],
        "status": "نوع جديد (١ يناير ٢٠٢٧). الستايل والطول لسه مش معتمدين من أحمد.",
        "sources": ["أحمد ١ يناير ٢٠٢٧: فيديوهات مراجعة المنهج لـ٣ إعدادي و٣ ثانوي، بالشعار الدائري بس من غير لوجو السلامة."],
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
    if t.get("chars_anchor"):
        page += f' <a class="pagelink" href="{esc(t["chars_anchor"])}">شخصيات السلسلة ↗</a>'
    status = f'<div class="status"><b>الحالة:</b> {esc(t["status"])}</div>' if t.get("status") else ""
    must_html = ""
    if t.get("must"):
        _mi = "".join(f"<li>{esc(m)}</li>" for m in t["must"])
        must_html = f'<div class="mustBox"><b>شرط إلزامي مع كل طلب:</b><ul>{_mi}</ul></div>'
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
  {must_html}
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

def ar_num(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))

AR_MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]

def ar_date(iso):
    y, m, d = iso.split("-")
    return f"{ar_num(int(d))} {AR_MONTHS[int(m)-1]} {ar_num(int(y))}"

def build_html():
    ar_count = ar_num(len(TYPES))
    nav = '<a class="chip" href="#workflow">سير العمل</a>'
    nav += "".join(f'<a class="chip" href="#{esc(t["id"])}">{esc(t["name"])}</a>' for t in TYPES)
    nav += '<a class="chip" href="#voices">الأصوات</a>'
    nav += '<a class="chip" href="#hook-cards">كروت الهوك</a>' 
    cards = "".join(card(t) for t in TYPES)
    g = GLOBAL
    gl = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    wf_steps = "".join(
        f'<li style="margin:6px 0"><b style="color:#c9a75a">{st["n"]}.</b> {esc(st["ar"])}</li>'
        for st in WORKFLOW["steps"])
    logos = "".join(
        f'<div class="lg"><img src="{esc(thumb(l["file"]))}" alt="{esc(l["name"])}"><div><b>{esc(l["name"])}</b><p>{esc(l["note"])}</p><code>{esc(l["file"])}</code></div></div>'
        for l in LOGOS.values())
    missing = "".join(f"<li><b>{esc(a)}</b> — {esc(b)}</li>" for a, b in MISSING)
    voices_rows = "".join(
        f'<div class="lg" style="align-items:flex-start"><div style="flex:1"><b>{esc(v["voice"])}</b>'
        f'<p style="margin:2px 0;font-size:12.5px;color:#97968f">{esc(v["engine"])} · <span style="color:#c9a75a">{esc(v["dialect"])}</span></p>'
        f'<p style="margin:2px 0;font-size:12.5px">{esc(v["rule"])}</p></div></div>'
        for v in VOICES)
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
.mustBox{{margin-top:10px;background:rgba(201,167,90,.10);border:1px solid rgba(201,167,90,.38);border-radius:12px;padding:10px 12px;font-size:12.5px;color:#f3e6c8}}
.mustBox b{{color:#e7c982}}
.mustBox ul{{margin:5px 0 0;padding-inline-start:18px}}
.mustBox li{{margin:3px 0;line-height:1.65}}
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
  <p class="stamp">آخر تحديث: {ar_date(UPDATED)} · <a href="specs.json" style="color:#9fd0ff">specs.json</a></p>
</header>

<div style="margin:22px 0 0;background:rgba(201,167,90,.13);border:1px solid rgba(201,167,90,.5);border-radius:16px;padding:14px 16px;text-align:center">
  <div style="font-size:11.5px;color:#c9a75a;letter-spacing:.5px">قبل أي تنفيذ</div>
  <div style="font-size:15.5px;font-weight:700;margin-top:4px;line-height:1.6">{esc(MUST_READ)}</div>
</div>

<h2 class="sect">قواعد بتتكرر في كل الأنواع</h2>
<div class="panel">
  <b style="font-size:13px">اللوجو والعلامة</b>
  <ul>{gl(g["watermark"])}</ul>
  <b style="font-size:13px;display:block;margin-top:10px">الصوت</b>
  <ul><li>{esc(g["voice"])}</li><li>{esc(g["voice_dialect"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">الكابشن</b>
  <ul><li>{esc(g["caption"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">الصورة</b>
  <ul><li>{esc(g["picture"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">المحظور الشرعي</b>
  <ul><li>{esc(g["faith"])}</li></ul>
  <b style="font-size:13px;display:block;margin-top:10px">النشر</b>
  <ul><li>{esc(g["publish"])}</li><li>{esc(g["tiktok"])}</li></ul>
</div>

<h2 class="sect" id="voices">الأصوات والسكريبت</h2>
<div class="panel">
  <p style="margin:0 0 10px;font-size:13.5px;color:#cfccc4">الصوت هو اللي بيحدد لغة السكريبت — قاعدة، مش اختيار حر.</p>
  {voices_rows}
  <p style="margin:10px 0 0;font-size:12.5px;color:#c9a75a">{esc(g["voice_dialect"])}</p>
</div>

<h2 class="sect" id="workflow">سير العمل</h2>
<div class="panel">
  <p style="margin:0 0 10px;font-size:13.5px;color:#cfccc4">{esc(WORKFLOW["rule_ar"])}</p>
  <ol style="margin:0;padding-inline-start:0;list-style:none;font-size:13.5px;color:#dcd9d2">{wf_steps}</ol>
  <div style="margin-top:12px;border-top:1px solid rgba(255,255,255,.05);padding-top:10px;font-size:13px;color:#e9d9a8">
    <b>قاعدة إضافية:</b> {esc(WORKFLOW["styles"][0]["rule_ar"])}
  </div>
</div>

<h2 class="sect">الأنواع ({ar_count})</h2>
{cards}

{hook_section()}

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
        "must_read_first": MUST_READ,
        "version": 1,
        "updated": UPDATED,
        "owner": "أحمد سلامه",
        "global_rules": GLOBAL,
        "voices": VOICES,
        "workflow": WORKFLOW,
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
                "must_do": t.get("must") or [],
                "caption_rules": t["caption"],
                "prohibitions": t["prohibitions"],
                "status": t.get("status"),
                "sources": t["sources"],
                "hook_cards": HOOKS["types"].get(t["id"]),
            } for t in TYPES
        ],
        "characters": {"fruit": CHARS},
        "seasonal": HOOKS["seasonal"],
        "missing_logos": [{"item": a, "note": b} for a, b in MISSING],
    }



MOTION_CSS = """.msGrid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0 0}
@media(max-width:560px){.msGrid{grid-template-columns:1fr}}
.msCard{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:12px}
.msThumb{border-radius:12px;overflow:hidden;border:1px solid var(--line-2);line-height:0;background:#0b0c0e}
.msThumb svg{display:block;width:100%;height:auto}
.msCard h3{margin:10px 2px 0;font-size:15px}
.msCard h3 span{font-size:11px;color:var(--dim);font-weight:400;direction:ltr;display:inline-block;margin-inline-start:6px}
.msCard p{margin:4px 2px 0;font-size:12.5px;color:var(--muted)}
.msCard p b{color:var(--gold);font-weight:700}
"""

CHARS = {
  "title": "شخصيات شركة الفواكه",
  "intro": "الكانون: أي وكيل يقرأ القسم ده قبل أي توليد. لكل شخصية صورتها المرجعية بلينك مباشر، واسمها، ودورها، ولبسها الثابت. الصور محفوظة في المستودع في مجلد characters/fruit/.",
  "warning": "الصور المرجعية بتترفع مع كل طلب — كل مرة، مش مرة واحدة. الشخصية المخزّنة على Flow مش بتحفظ الهوية (البطيخة طلعت تفاحة).",
  "status": "٦ شخصيات بصور مرجعية رسمية. أناناس لسه مفيش له لقطة فوتوريالستيك نضيفة — مكانه محجوز تحت.",
  "base_url": "https://kazionat-tanta.github.io/brand-kit/characters/fruit/",
  "items": [
    {"id": "batikha", "name": "بطيخة", "fruit": "بطيخ", "color": "أخضر غامق مخطط", "skin": "قشرة مخططة ناعمة",
     "clothes": "بدلة كحلي مقلمة + قميص أبيض + تاي كحلي (وأحيانًا جوانتي أسود)", "role": "المدير العام", "voice": "صوت راجل",
     "image": "characters/fruit/batikha.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "lamona", "name": "ليمونة", "fruit": "ليمون", "color": "أصفر", "skin": "قشرة منقّرة (بوريه)",
     "clothes": "قميص رمادي في المكتب", "role": "الموارد البشرية", "voice": "صوت بنت (Aoede)",
     "image": "characters/fruit/lamona.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "mango", "name": "مانجو", "fruit": "مانجو", "color": "أحمر لأصفر متدرّج", "skin": "ناعمة",
     "clothes": "قميص أخضر + شنطة ظهر", "role": "الموظف الجديد", "voice": "صوت راجل",
     "image": "characters/fruit/mango.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "farawla", "name": "فراولة", "fruit": "فراولة", "color": "أحمر منقّط بقمة خضرا", "skin": "بذور بارزة",
     "clothes": "بليزر بيج + قميص أخضر + جوانتي أسود", "role": "المبيعات", "voice": "صوت بنت",
     "image": "characters/fruit/farawla.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "kiwi", "name": "كيوي", "fruit": "كيوي", "color": "بني", "skin": "مفتّل (زغب)",
     "clothes": "قميص كارو + تاي نبيتي + جوانتي أسود", "role": "العمليات", "voice": "صوت راجل",
     "image": "characters/fruit/kiwi.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "enab", "name": "عنب", "fruit": "عنب (عنبة واحدة كبيرة)", "color": "بنفسجي", "skin": "لامعة",
     "clothes": "جيليه رمادي + قميص أبيض + تاي نبيتي + نضارة", "role": "الحسابات", "voice": "صوت راجل",
     "image": "characters/fruit/enab.png",
     "source": "أحمد ١ يناير ٢٠٢٧ (الصورة + اللبس الثابت)"},
    {"id": "ananas", "name": "أناناس", "fruit": "أناناس", "color": "", "skin": "",
     "clothes": "", "role": "", "voice": "",
     "image": "",
     "source": "أحمد ١ يناير ٢٠٢٧: مفيش لقطة فوتوريالستيك نضيفة لسه — المكان محجوز"},
  ],
}

CHARS_CSS = """.chGrid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0 0}
@media(max-width:560px){.chGrid{grid-template-columns:1fr}}
.chCard{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:12px}
.chImg{border-radius:12px;overflow:hidden;border:1px solid var(--line-2);background:#0b0c0e;aspect-ratio:3/4;display:flex;align-items:center;justify-content:center}
.chImg img{width:100%;height:100%;object-fit:cover;object-position:50% 10%;display:block}
.chImg.empty span{font-size:12px;color:#6d6c66;text-align:center;padding:8px;line-height:1.6}
.chCard h3{margin:10px 2px 2px;font-size:16px}
.chCard .chRole{font-size:12px;color:#c9a75a;margin:0 2px 8px}
.chCard dl{margin:0}
.chCard dt{font-size:11.5px;color:#6d6c66;margin-top:6px}
.chCard dd{margin:1px 0 0;font-size:12.5px;color:#cfccc4;line-height:1.6}
.chCard .dim{color:#6d6c66}
.chLink{margin:8px 0 0;font-size:10.5px;line-height:1.5;word-break:break-all}
.chLink code{color:#9fd0ff;background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:6px;padding:2px 5px;font-family:ui-monospace,Menlo,monospace;font-size:10px}
"""

def chars_section():
    cards = []
    for c in CHARS["items"]:
        link = ""
        if c.get("image"):
            _u = CHARS["base_url"] + c["image"].split("/")[-1]
            link = f'<p class="chLink"><code>{esc(_u)}</code></p>'
        if c.get("image"):
            img = f'<div class="chImg"><img src="{esc(c["image"])}" alt="{esc(c["name"])}" loading="lazy"></div>'
        else:
            img = '<div class="chImg empty"><span>مفيش صورة مرجعية<br>لسه (مكان محجوز)</span></div>'
        def v(x):
            return esc(x) if x else '<span class="dim">مش متسجل</span>'
        cards.append(f"""<div class="chCard" id="char-{esc(c["id"])}">
  {img}
  <h3>{esc(c["name"])}</h3>
  <p class="chRole">{esc(c["role"])}</p>
  <dl>
    <div><dt>الفاكهة</dt><dd>{v(c["fruit"])}</dd></div>
    <div><dt>اللون</dt><dd>{v(c["color"])}</dd></div>
    <div><dt>شكل القشرة</dt><dd>{v(c["skin"])}</dd></div>
    <div><dt>الهدوم</dt><dd>{v(c["clothes"])}</dd></div>
    <div><dt>الصوت</dt><dd>{v(c["voice"])}</dd></div>
  </dl>{link}
</div>""")
    grid = "".join(cards)
    return f"""<h2 class="sect" id="characters-fruit">{esc(CHARS["title"])}</h2>
<div class="panel" style="font-size:13px;color:#cfccc4">{esc(CHARS["intro"])}
<p style="margin:10px 0 0"><b style="color:#c9a75a">شرط:</b> {esc(CHARS["warning"])}</p>
<p style="margin:8px 0 0;color:#97968f;font-size:12.5px">{esc(CHARS["status"])}</p></div>
<div class="chGrid">{grid}</div>
"""

MOTION_SECTION = """<h2 class="sect" id="motion-styles">ستايلات الموشن (٦)</h2>
<div class="panel" style="font-size:13px;color:#cfccc4">الستايلات الستة دي جت من فيديو موشن جرافيك أحمد بعته. الاسم و«بيتقال إمتى» من الفيديو نفسه، و«اللي بيميّزه» تفصيل للستايل عشان أي حد ينفّذ يبقى عارف الفرق. <p style="margin:10px 0 0"><b style="color:#c9a75a">نصيحة صاحب الفيديو:</b> نفس الخط في كل الستايلات — عشان الهوية تبقى واحدة.</p></div>
<div class="msGrid"><div class="msCard" id="ms-paper"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<g opacity=".55"><rect x="58" y="96" width="120" height="52" rx="4" fill="#3b3f46"/></g>
<rect x="66" y="84" width="120" height="52" rx="4" fill="#c9a75a"/>
<rect x="96" y="58" width="120" height="52" rx="4" fill="#e8e3d8"/>
<circle cx="238" cy="66" r="22" fill="#7c8b7a"/>
<path d="M246 118 l16 16 -16 16 -16 -16z" fill="#c9a75a"/>
<g stroke="#0b0c0e" stroke-opacity=".25" stroke-width="1"><line x1="66" y1="136" x2="186" y2="136"/><line x1="96" y1="110" x2="216" y2="110"/></g></svg></div><h3>قصاصة ورق <span>Paper Cut-out</span></h3><p><b>بيتقال إمتى:</b> لما بتحكي قصة</p><p><b>اللي بيميّزه:</b> عناصر ورقية متطبقة، حدود قاطعة، وظل خفيف تحت كل طبقة. الحركة إزاحة ورق (تطلع من تحت، تتزحلق، تتقلب) مش تحوّل ناعم. ألوان مسطحة قليلة وخلفية فاتحة أو غامقة سادة.</p></div><div class="msCard" id="ms-doodle"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<g fill="none" stroke="#ece9e3" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<path d="M34 128 C 62 60, 96 148, 124 82 S 186 40, 210 96"/>
<path d="M204 78 l14 20 -24 4"/>
<path d="M40 44 q 10 -10 20 0 t 20 0"/>
<path d="M232 132 q 16 -12 32 0 t 32 0" stroke="#c9a75a"/>
<circle cx="262" cy="46" r="12"/>
</g></svg></div><h3>دودل سكتش <span>Doodle Sketch</span></h3><p><b>بيتقال إمتى:</b> لما بتشرح فكرة</p><p><b>اللي بيميّزه:</b> خط قلم يدوي بيرسم نفسه على الشاشة بالتدريج، مع أسهم وتسطير على الكلمة المهمة. الخلفية ورق فاتح أو أسود زي السبورة. الإحساس إن حد بيرسم قدامك، مش إن حاجة بتتحرك.</p></div><div class="msCard" id="ms-line"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<g fill="none" stroke="#c9a75a" stroke-width="1.6" stroke-linecap="round">
<circle cx="160" cy="90" r="52"/>
<circle cx="160" cy="90" r="34" stroke-opacity=".6"/>
<path d="M96 90 q 32 -46 64 0 t 64 0" stroke-opacity=".9"/>
<path d="M160 38 q 26 52 0 104" stroke-opacity=".55"/>
<path d="M60 140 h 200" stroke-opacity=".35"/>
<path d="M78 150 h 60" stroke-opacity=".25"/>
</g></svg></div><h3>لاين آرت <span>Line Art</span></h3><p><b>بيتقال إمتى:</b> براند هادي</p><p><b>اللي بيميّزه:</b> خطوط رفيعة بنفس السماكة بترسم الشكل مرة واحدة، من غير تظليل ولا ألوان تقيلة: لون واحد (أبيض أو ذهبي) على خلفية سادة. الحركة بطيئة ومرتبة، والفراغ جزء من التصميم.</p></div><div class="msCard" id="ms-silh"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b3a4a"/><stop offset=".55" stop-color="#7a5c46"/><stop offset="1" stop-color="#c9a75a"/></linearGradient></defs>
<rect x="0" y="0" width="320" height="180" fill="url(#sg)"/>
<g fill="#0b0c0e">
<circle cx="160" cy="66" r="20"/>
<path d="M132 92 q28 -12 56 0 l10 56 q-38 12 -76 0z"/>
</g>
<g fill="#0b0c0e" opacity=".55"><circle cx="72" cy="80" r="12"/><path d="M58 98 q14 -8 28 0 l6 40 q-20 8 -40 0z"/></g>
<g fill="#0b0c0e" opacity=".35"><circle cx="248" cy="86" r="10"/><path d="M236 102 q12 -6 24 0 l5 34 q-17 7 -34 0z"/></g></svg></div><h3>سيلويت <span>Silhouette</span></h3><p><b>بيتقال إمتى:</b> كلام مؤثر</p><p><b>اللي بيميّزه:</b> الشخصية أو العنصر بيتحول أسود أو غامق من غير تفاصيل وش، والخلفية هي اللي متدرجة وملونة، فالعين تروح للكلام. الحركة بسيطة جدًا: دخول من الجنب أو تكبير بطيء.</p></div><div class="msCard" id="ms-char"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<g fill="none" stroke="#ece9e3" stroke-width="3" stroke-linecap="round">
<circle cx="150" cy="62" r="18" fill="#c9a75a" stroke="none"/>
<path d="M150 80 v 34"/>
<path d="M150 92 l -26 16"/><path d="M150 92 l 28 12"/>
<path d="M150 114 l -18 34"/><path d="M150 114 l 20 32"/>
<path d="M124 108 l -8 18"/><path d="M178 104 l 10 16"/>
</g>
<g fill="#ece9e3"><circle cx="144" cy="60" r="2.6"/><circle cx="157" cy="60" r="2.6"/></g>
<g stroke="#c9a75a" stroke-width="2" fill="none" opacity=".7"><path d="M196 118 q 26 -14 44 2"/><path d="M232 112 l 10 8 -12 6"/></g></svg></div><h3>أنيميشن كاركتر <span>Character Animation</span></h3><p><b>بيتقال إمتى:</b> إعلان منتج</p><p><b>اللي بيميّزه:</b> كاركتر بيتكلم ويتحرك (إيد وراس وتعبيرات) والمنتج بيتحط في إيده أو جنبه، والتوقيت متظبط على الصوت. محتاج شيت كاركتر ثابت لكل سلسلة عشان الشكل يفضل واحد.</p></div><div class="msCard" id="ms-ui"><div class="msThumb"><svg viewBox="0 0 320 180" xmlns="http://www.w3.org/2000/svg" role="img"><rect width="320" height="180" fill="#0b0c0e"/>
<rect x="40" y="26" width="240" height="128" rx="10" fill="#15171a" stroke="#3b3f46"/>
<rect x="40" y="26" width="240" height="18" rx="10" fill="#22262b"/>
<circle cx="54" cy="35" r="3" fill="#e06c5a"/><circle cx="66" cy="35" r="3" fill="#c9a75a"/><circle cx="78" cy="35" r="3" fill="#7c8b7a"/>
<rect x="56" y="58" width="90" height="10" rx="5" fill="#ece9e3" opacity=".85"/>
<rect x="56" y="76" width="60" height="8" rx="4" fill="#97968f" opacity=".7"/>
<rect x="56" y="98" width="96" height="34" rx="8" fill="#c9a75a" opacity=".9"/>
<rect x="166" y="58" width="98" height="74" rx="8" fill="#22262b" stroke="#3b3f46"/>
<rect x="176" y="70" width="78" height="8" rx="4" fill="#97968f" opacity=".6"/>
<rect x="176" y="86" width="52" height="8" rx="4" fill="#97968f" opacity=".45"/>
<path d="M214 142 l 0 14" stroke="#c9a75a" stroke-width="2" stroke-dasharray="3 4"/></svg></div><h3>موشن واجهات <span>UI Motion</span></h3><p><b>بيتقال إمتى:</b> حركة واجهات</p><p><b>اللي بيميّزه:</b> موبايل أو متصفح جوه الكادر والمحتوى بيتحرك جواه: سكرول، كارت بيفتح، زرار بيتضغط. مفيش كاركتر ولا ورق، التركيز كله على الواجهة نفسها. مناسب لشرح تطبيق أو خدمة.</p></div></div>
"""

if __name__ == "__main__":
    (OUT / "index.html").write_text(build_html(), encoding="utf-8")
    _p = (OUT / "index.html").read_text(encoding="utf-8")
    _chip_old = '<a class="chip" href="#hook-cards">كروت الهوك</a>'
    _chip_new = _chip_old + '<a class="chip" href="#motion-styles">ستايلات الموشن</a>'
    _anchor = '<h2 class="sect">اللوجوهات المحفوظة</h2>'
    _p = _p.replace("</style>", MOTION_CSS + CHARS_CSS + "</style>", 1)
    _p = _p.replace(_chip_old, _chip_new, 1)
    _p = _p.replace(_anchor, MOTION_SECTION + chars_section() + _anchor, 1)
    _chip2_old = '<a class="chip" href="#motion-styles">ستايلات الموشن</a>'
    _p = _p.replace(_chip2_old, _chip2_old + '<a class="chip" href="#characters-fruit">شخصيات الفواكه</a>', 1)
    (OUT / "index.html").write_text(_p, encoding="utf-8")

    (OUT / "specs.json").write_text(json.dumps(build_specs(), ensure_ascii=False, indent=2), encoding="utf-8")
    print("ok", (OUT / "index.html").stat().st_size, (OUT / "specs.json").stat().st_size)
