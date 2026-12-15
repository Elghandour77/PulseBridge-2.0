// Every string the app shows, Arabic first. Numbers on screen come from the API, never from this file.
window.I18N = {
  ar: {
    dir: "rtl", other: "English", brand: "PulseBridge 2.0",
    tabs: { check: "فحصك", study: "الدراسة", trust: "الأمان", food: "الأكل" },
    check: {
      title: "اعرف موقفك في دقيقة",
      lede: "اكتب سنك ومقاساتك. هنقدّر احتمال ٧ حاجات بتظهر في التحاليل، ونقولك قد إيه النتيجة دي تستاهل ثقتك.",
      body: "بياناتك", age: "السن", years: "سنة", sex: "النوع", male: "راجل", female: "ست",
      weight: "الوزن", kg: "كجم", height: "الطول", cm: "سم", waist: "محيط الوسط", waistHint: "عند مستوى السُرّة",
      labs: "تحاليل عندك (اختياري)", labsHint: "لو اكتبت تحليل، نتيجته بتكسب تقدير النموذج.",
      told: "دكتور قالك قبل كده إن عندك… (اختياري)", yes: "أيوه", no: "لأ", unk: "مش عارف",
      go: "احسب", going: "بيحسب…",
      privacy: "مفيش حاجة بتتخزن ولا بتخرج من جهازك. ده تقدير للفحص المبكر من بيانات NHANES 2013–2014 لناس من ٢٠ لـ ٧٩ سنة، ومش تشخيص.",
      summary: "ملخص النتيجة", bmi: "مؤشر كتلة الجسم", bmiFrom: "محسوب من الوزن والطول",
      riskOf: "الاحتمال", range: "المدى", threshold: "حد الفحص", above: "أعلى من حد الفحص", below: "أقل من حد الفحص",
      noRisk: "مفيش رقم هنا: الطبقة وقفت قبل ما تدّي تقدير.", why: "ليه؟", todo: "تعمل إيه",
      prov: "مصدر النتيجة", model: "النموذج", snapshot: "بصمة بيانات التدريب", inputs: "المدخلات في Bronze", labsSrc: "التحاليل في Bronze",
      labsCard: "تحاليلك حسب الإرشادات", warmup: "النموذج بيتجهّز لأول مرة (حوالي دقيقة)…", err: "حصلت مشكلة: ",
      rhythmNote: "ليه مش بنستخدم بيانات الساعة؟ دراستنا (الدراسة أ) لقت إن إيقاع الحركة اليومي ما زودش دقة التنبؤ بعد السن والنوع والوزن والوسط.",
      states: "معنى الحالات"
    },
    outcomes: {
      t_diabetes: "سكر في مدى السكري", t_high_cholesterol: "كوليسترول عالي", t_low_hdl: "الكوليسترول النافع واطي",
      t_high_bp: "ضغط مرتفع (درجة تانية)", t_kidney_disease: "علامة على مرض الكلى", t_anemia: "أنيميا",
      t_metabolic_syndrome: "متلازمة الأيض", t_died: "الوفاة حتى ٢٠١٩ (بحثي)"
    },
    tests: {
      t_diabetes: "تحليل السكر التراكمي", t_high_cholesterol: "تحليل دهون شامل", t_low_hdl: "تحليل دهون شامل",
      t_high_bp: "قياس ضغط مرتين في يومين مختلفين", t_kidney_disease: "وظائف كلى: كرياتينين وزلال في البول", t_anemia: "صورة دم كاملة",
      t_metabolic_syndrome: "قياس الوسط والضغط والدهون والسكر", t_died: "—"
    },
    stateName: {
      SUPPORTED: "مدعومة", SUPPORTED_WITH_UNCERTAINTY: "مدعومة بحذر", INSUFFICIENT_DATA: "البيانات مش كفاية",
      CONFLICTING_EVIDENCE: "فيه تعارض", OUT_OF_DISTRIBUTION: "برّه خبرة النموذج", REQUIRES_CLINICIAN_REVIEW: "محتاج دكتور"
    },
    stateHelp: {
      SUPPORTED: "النموذج واثق، والمدخلات طبيعية.",
      SUPPORTED_WITH_UNCERTAINTY: "فيه تقدير، بس ممكن يتقلب للناحية التانية أو النموذج نفسه ضعيف.",
      INSUFFICIENT_DATA: "مدخل ناقص أو رقم مستحيل. صلّحه الأول.",
      CONFLICTING_EVIDENCE: "تحليلك أو تشخيص سابق بيقول عكس النموذج. صدّق التحليل.",
      OUT_OF_DISTRIBUTION: "حالتك مختلفة عن الناس اللي النموذج اتعلم منهم.",
      REQUIRES_CLINICIAN_REVIEW: "قيمة في أخطر مستوى في الإرشادات. اعرضها على دكتور."
    },
    todoBy: {
      SUPPORTED_hi: "اعمل {t}.", SUPPORTED_lo: "مفيش حاجة عاجلة. افحص بشكل دوري.",
      SUPPORTED_WITH_UNCERTAINTY: "لو عايز تتطمن، اعمل {t}.", INSUFFICIENT_DATA: "راجع الأرقام والوحدات (سم وكجم) وجرّب تاني.",
      CONFLICTING_EVIDENCE: "نتيجة التحليل أهم من التقدير. ناقشها مع دكتور.", OUT_OF_DISTRIBUTION: "التقدير هنا مش موثوق. اسأل دكتور.",
      REQUIRES_CLINICIAN_REVIEW: "اعرض النتيجة على دكتور قريب."
    },
    rules: {
      "T-MISS": "ناقص مدخل أساسي: الوزن والطول (أو مؤشر الكتلة) أو محيط الوسط.",
      "T-C2": "رقم برّه المدى المعقول لجسم الإنسان، وغالبًا الوحدة غلط.",
      "T-DEF": "قيمة من الساعة مستحيلة حسب تعريفها.", "T-WEAR": "الساعة اتلبست أقل من ٣ أيام.",
      "T-SEX": "النوع مش محدد.", "T-AGE": "النموذج اتعلم من ناس من ٢٠ لـ ٧٩ سنة بس.",
      "T-ENV": "قيمة نادرة جدًا في بيانات التدريب (برّه ٠٫١–٩٩٫٩٪).",
      "T-MAH": "الوزن والوسط مش متناسقين مع بعض مقارنةً ببيانات التدريب. راجع الأرقام.",
      "T-CR": "قيمة تحليل في أعلى درجة خطورة في جدول الإرشادات.",
      "T-LAB": "تحليلك بيقول عكس تقدير النموذج.", "T-SELF": "قلت إن دكتور شخّصك قبل كده، والنموذج مقدّر احتمال قليل.",
      "T-CI": "مدى عدم اليقين بيعدّي حد الفحص.", "T-WEAK": "دقة النموذج ده محدودة في بيانات التدريب: AUC أقل من ٠٫٧٠."
    },
    labs: { sugar_hba1c: "السكر التراكمي", cholesterol: "الكوليسترول الكلي", hdl: "الكوليسترول النافع (HDL)", ldl: "الكوليسترول الضار (LDL)",
            triglycerides: "الدهون الثلاثية", egfr: "معدل ترشيح الكلى (eGFR)", urine_acr: "الزلال في البول (ACR)", hemoglobin: "الهيموجلوبين",
            systolic_bp: "الضغط العالي (الرقم الفوق)", diastolic_bp: "الضغط الواطي (الرقم التحت)" },
    told: { told_diabetes: "سكر", told_high_cholesterol: "كوليسترول عالي", told_high_bp: "ضغط عالي", told_kidney_disease: "مرض في الكلى" },
    level: { normal: "طبيعي", prediabetes: "مقدمات سكر", diabetes: "مدى السكري", desirable: "مرغوب", borderline_high: "على الحد", high: "عالي",
             very_high: "عالي جدًا", low: "واطي", optimal: "مثالي", near_optimal: "قريب من المثالي", mildly_decreased: "نقص بسيط",
             decreased: "نقص", severely_decreased: "نقص شديد", moderately_increased: "زيادة متوسطة", severely_increased: "زيادة شديدة",
             anemia: "أنيميا", elevated: "مرتفع قليلًا", stage_1: "درجة أولى", stage_2: "درجة تانية" },
    implausible: "الرقم ده برّه المدى المعقول. اتأكد من الوحدة.",
    study: {
      title: "هل إيقاع الحركة اليومي بيضيف حاجة؟",
      lede: "اختبار واحد مسجّل مسبقًا: النموذج اتعلم من NHANES 2013–2014، واتختبر مرة واحدة بس على 2011–2012.",
      verdict: "الإجابة: لأ، مفيش زيادة مؤكدة.",
      h1: "الفرضية الأساسية (الكلى)", h2: "تكرار نتيجة 1.0 (السكر)", notConfirmed: "مش مؤكدة", replicated: "اتكررت",
      forest: "الزيادة في الدقة (AUC) لما نضيف ١٢ مقياس للإيقاع اليومي (M3 − M1)",
      forestFoot: "النقطة هي الزيادة، والخط هو مدى الثقة ٩٥٪. لو الخط بيعدّي الصفر، يبقى مفيش زيادة مؤكدة.",
      auc: "دقة النموذج الأساسي (M1) على سنة الاختبار", aucFoot: "AUC: ٠٫٥ يعني عشوائي، ١ يعني مثالي.",
      table: "اعرض كجدول", run: "اتشغّل", protocol: "البروتوكول", n: "العدد", events: "الحالات"
    },
    trust: {
      title: "إزاي بنعرف إن النتيجة تستاهل الثقة؟",
      lede: "كل نتيجة بتعدّي على طبقة أمان بتختار حالة من ٦، وبتقول السبب ومصدر كل رقم لحد البيانات الخام.",
      test: "اختبرناها إزاي", testLede: "زرعنا أخطاء مصطنعة (synthetic) في سجلات حقيقية من 2011–2012، وشفنا الطبقة مسكت كام.",
      falseAb: "سجلات سليمة اتوقفت غلط", targeted: "أخطاء مزروعة اتمسكت", targetsMet: "أهداف اتحققت",
      faults: "نسبة الأخطاء اللي اتمسكت (النموذج M1)", reliab: "دقة النتيجة حسب الحالة (النموذج M1)",
      reliabFoot: "تحليل لاحق (post-hoc) على سجلات سليمة. النتايج المدعومة أدق من اللي فيها حذر.",
      honest: "اللي ما اشتغلش: ترتيب الثقة حسب البعد عن حد الفحص ما حسّنش الدقة. ده مكتوب في التقرير كنتيجة سلبية.",
      synthetic: "الأخطاء دي مصطنعة ومعلّم عليها إنها كده.",
      F: { F1a: "الوسط بالبوصة بدل السم", F1b: "مؤشر الكتلة من الرطل", F2a: "مؤشر كتلة = صفر", F2b: "وسط = ٩٩٩٩",
           F3a: "مقاسات الجسم ناقصة", F4a: "سن ١٥", F4b: "سن ٨٥", F4c: "سن ٩٥", F6: "وزن ووسط مش متناسقين" },
      supported: "مدعومة", uncertain: "مدعومة بحذر", acc: "الدقة"
    },
    food: {
      title: "أكل مصري على مقاسك",
      lede: "مخطط وجبات مصرية بيحترم الحساسية والقيود الطبية كشروط إجبارية، والذوق كتفضيل.",
      status: "لسه بيتبني (المرحلة M6)", statusBody: "الشاشة دي مش متوصلة بحاجة لسه. مش هنعرض وجبات تجريبية عشان متتلخبطش بينها وبين الحقيقي.",
      plan: "اللي جاي", p1: "مكونات من قاعدة USDA FoodData Central (رخصة CC0).", p2: "أكلات مصرية متكتبة كوصفات: المكون، الجرامات، وطريقة الطبخ، ومع كل وصفة مصدرها.",
      p3: "محسّن (OR-Tools) بيختار وجبات تحقق القيود من غير ولا مخالفة." , p4: "اختبارات تتأكد إن مفيش قيد إجباري اتكسر."
    },
    common: { loading: "بيحمّل…", of: "من", pct: "٪" }
  },
  en: {
    dir: "ltr", other: "عربي", brand: "PulseBridge 2.0",
    tabs: { check: "Check", study: "Study", trust: "Trust", food: "Food" },
    check: {
      title: "Know where you stand in a minute",
      lede: "Enter your age and measures. We estimate 7 things that show up in blood tests, and tell you how far each estimate can be trusted.",
      body: "Your details", age: "Age", years: "years", sex: "Sex", male: "Male", female: "Female",
      weight: "Weight", kg: "kg", height: "Height", cm: "cm", waist: "Waist", waistHint: "at the level of the navel",
      labs: "Lab results you have (optional)", labsHint: "A lab you enter beats the model's estimate.",
      told: "A doctor has told you that you have… (optional)", yes: "Yes", no: "No", unk: "Not sure",
      go: "Check", going: "Checking…",
      privacy: "Nothing is stored and nothing leaves your device. This is a screening estimate from NHANES 2013–2014 adults aged 20–79, not a diagnosis.",
      summary: "Summary", bmi: "BMI", bmiFrom: "from weight and height",
      riskOf: "Risk", range: "range", threshold: "screening threshold", above: "above the screening threshold", below: "below the screening threshold",
      noRisk: "No number here: the layer stopped before giving an estimate.", why: "Why?", todo: "What to do",
      prov: "Where this comes from", model: "Model", snapshot: "Training data hash", inputs: "Inputs in Bronze", labsSrc: "Labs in Bronze",
      labsCard: "Your labs by guideline", warmup: "Preparing the model for the first time (about a minute)…", err: "Something went wrong: ",
      rhythmNote: "Why no watch data? Our Study A found that the daily activity rhythm did not improve prediction beyond age, sex, BMI and waist.",
      states: "What the states mean"
    },
    outcomes: {
      t_diabetes: "Diabetes-range blood sugar", t_high_cholesterol: "High cholesterol", t_low_hdl: "Low good cholesterol (HDL)",
      t_high_bp: "Stage 2 high blood pressure", t_kidney_disease: "Sign of kidney disease", t_anemia: "Anemia",
      t_metabolic_syndrome: "Metabolic syndrome", t_died: "Death by 2019 (research)"
    },
    tests: {
      t_diabetes: "an HbA1c test", t_high_cholesterol: "a lipid profile", t_low_hdl: "a lipid profile",
      t_high_bp: "two blood-pressure readings on different days", t_kidney_disease: "a kidney check: creatinine and urine albumin",
      t_anemia: "a complete blood count (CBC)", t_metabolic_syndrome: "waist, blood pressure, lipids and sugar checks", t_died: "—"
    },
    stateName: {
      SUPPORTED: "Supported", SUPPORTED_WITH_UNCERTAINTY: "Supported, with uncertainty", INSUFFICIENT_DATA: "Insufficient data",
      CONFLICTING_EVIDENCE: "Conflicting evidence", OUT_OF_DISTRIBUTION: "Outside the model's experience", REQUIRES_CLINICIAN_REVIEW: "See a clinician"
    },
    stateHelp: {
      SUPPORTED: "The model is confident and the inputs look normal.",
      SUPPORTED_WITH_UNCERTAINTY: "There is an estimate, but it could flip, or the model itself is weak.",
      INSUFFICIENT_DATA: "An input is missing or impossible. Fix it first.",
      CONFLICTING_EVIDENCE: "Your lab or a past diagnosis says the opposite of the model. Trust the lab.",
      OUT_OF_DISTRIBUTION: "You differ from the people the model learned from.",
      REQUIRES_CLINICIAN_REVIEW: "A value is at the most severe guideline level. Show it to a doctor."
    },
    todoBy: {
      SUPPORTED_hi: "Get {t}.", SUPPORTED_lo: "Nothing urgent. Keep regular check-ups.",
      SUPPORTED_WITH_UNCERTAINTY: "To be sure, get {t}.", INSUFFICIENT_DATA: "Check the numbers and units (cm, kg) and try again.",
      CONFLICTING_EVIDENCE: "The lab result matters more than the estimate. Discuss it with a doctor.",
      OUT_OF_DISTRIBUTION: "The estimate is not reliable here. Ask a doctor.", REQUIRES_CLINICIAN_REVIEW: "Show this result to a doctor soon."
    },
    rules: {
      "T-MISS": "A core input is missing: weight and height (or BMI), or waist.",
      "T-C2": "A value is outside the plausible human range (meta.measure). Probably a wrong unit.",
      "T-DEF": "A watch value is impossible by its definition.", "T-WEAR": "The watch was worn on fewer than 3 days.",
      "T-SEX": "Sex is not set.", "T-AGE": "The model learned from people aged 20–79 only.",
      "T-ENV": "A value is very rare in the training data (outside 0.1–99.9 %).",
      "T-MAH": "Weight and waist do not fit together compared with the training data. Check the numbers.",
      "T-CR": "A lab value is at the most severe level in the guideline table.",
      "T-LAB": "Your lab says the opposite of the model's estimate.", "T-SELF": "You said a doctor diagnosed this, but the model estimates a low risk.",
      "T-CI": "The uncertainty range crosses the screening threshold.", "T-WEAK": "This model is weak (AUC below 0.70 in the training data)."
    },
    labs: { sugar_hba1c: "HbA1c", cholesterol: "Total cholesterol", hdl: "HDL cholesterol", ldl: "LDL cholesterol", triglycerides: "Triglycerides",
            egfr: "Kidney filtering (eGFR)", urine_acr: "Urine albumin (ACR)", hemoglobin: "Hemoglobin", systolic_bp: "Systolic BP (top)",
            diastolic_bp: "Diastolic BP (bottom)" },
    told: { told_diabetes: "Diabetes", told_high_cholesterol: "High cholesterol", told_high_bp: "High blood pressure", told_kidney_disease: "Kidney disease" },
    level: { normal: "normal", prediabetes: "prediabetes", diabetes: "diabetes range", desirable: "desirable", borderline_high: "borderline high",
             high: "high", very_high: "very high", low: "low", optimal: "optimal", near_optimal: "near optimal", mildly_decreased: "mildly decreased",
             decreased: "decreased", severely_decreased: "severely decreased", moderately_increased: "moderately increased",
             severely_increased: "severely increased", anemia: "anemia", elevated: "elevated", stage_1: "stage 1", stage_2: "stage 2" },
    implausible: "This value is outside the plausible range. Check the unit.",
    study: {
      title: "Does the daily activity rhythm add anything?",
      lede: "One pre-registered test: the model learned from NHANES 2013–2014 and was tested once on 2011–2012.",
      verdict: "The answer: no confirmed gain.",
      h1: "Main hypothesis (kidney)", h2: "Replication of 1.0 (diabetes)", notConfirmed: "Not confirmed", replicated: "Replicated",
      forest: "Gain in accuracy (AUC) from adding 12 rhythm features (M3 − M1)",
      forestFoot: "The dot is the gain; the line is the 95 % confidence interval. A line that crosses zero means no confirmed gain.",
      auc: "Accuracy of the base model (M1) in the test cycle", aucFoot: "AUC: 0.5 is chance, 1 is perfect.",
      table: "Show as a table", run: "Run", protocol: "Protocol", n: "n", events: "cases"
    },
    trust: {
      title: "How do we know a result deserves trust?",
      lede: "Every result passes a trust layer that picks one of 6 states and gives the reason and the source of every number, back to the raw data.",
      test: "How we tested it", testLede: "We injected synthetic faults into real 2011–2012 records and counted how many the layer caught.",
      falseAb: "clean records wrongly held back", targeted: "injected faults caught", targetsMet: "targets met",
      faults: "Share of faults caught (model M1)", reliab: "Accuracy by state (model M1)",
      reliabFoot: "Post-hoc analysis on clean records. Supported results are more accurate than uncertain ones.",
      honest: "What did not work: ranking confidence by distance from the threshold did not raise accuracy. The report keeps this as a negative result.",
      synthetic: "These faults are synthetic and labelled as such.",
      F: { F1a: "Waist in inches, not cm", F1b: "BMI from pounds", F2a: "BMI = 0", F2b: "Waist = 9999", F3a: "Body measures missing",
           F4a: "Age 15", F4b: "Age 85", F4c: "Age 95", F6: "Weight and waist do not fit" },
      supported: "Supported", uncertain: "Uncertain", acc: "Accuracy"
    },
    food: {
      title: "Egyptian food, fitted to you",
      lede: "An Egyptian meal planner that treats allergies and medical limits as hard rules and taste as a preference.",
      status: "Still being built (milestone M6)", statusBody: "This screen is not connected to anything yet. We show no demo meals, so nothing here can be mistaken for the real thing.",
      plan: "What is coming", p1: "Ingredients from USDA FoodData Central (CC0 licence).", p2: "Egyptian dishes written as recipes: ingredient, grams, method, each with its source.",
      p3: "An optimizer (OR-Tools) that picks meals meeting every constraint.", p4: "Tests that prove no hard constraint is ever broken."
    },
    common: { loading: "Loading…", of: "of", pct: "%" }
  }
};
