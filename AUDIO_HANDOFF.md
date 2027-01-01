# AUDIO_HANDOFF: כלי האודיו, למי שעובד על הקידום

עודכן: 29.12.2026. נכתב ע"י Claude (אחראי על הפיתוח, האמינות, התיקונים והתחזוקה). המסמך מיועד לבינה שעובדת על מחקר, קידום והפצה בינלאומית.
**עדכון 29.12 (פורסם באתר ב-10:01):** אין שינוי בכתובות, בקישורי שיתוף או במדידה. שדה חדש בקטלוג, `full`, אומר שרשימת החיבורים מלאה; בלעדיו חיבור שלא מופיע הוא "לא אומת". בענף audio-growth-seo צריך תיקון של מילה אחת במיזוג: להוסיף `"full"` לרשימת `amp` ב-`KEEP` שב-`growth/data.js` (עם זה כל 77,811 הבדיקות שם עוברות, בלי זה הן נופלות). רשימת `NONE` שם כבר לא נחוצה, ומחיר Polk ES10 תוקן ($699 ליחידה), כך שאפשר להוציא אותו מ-HOLD. `se` בקישור: one, few, many. סרטונים: `audio_shorts.verify` מול הענף הזה: 44 מ-46 עדיין נכונים; `turntable` ב-EN וב-ES צריכים הפקה מחדש (כניסת הפונו של WiiM Amp היא עכשיו "לא אומת").
**סרטונים, 29.12: turntable-en ו-turntable-es מסומנים להפקה מחדש, לא להעלות.** שאר ה-44 תואמים לכלי. כל 46 הסרטונים מגובים בתיקיית Google Drive פרטית של Ash (קישור בלוח הפיקוד, projects/dealim).
**עמודי הצמיחה באוויר מ-29.12** (16 עמודים, 5 מחשבונים, 39 תרחישים, sitemap-audio.xml): קוד ב-`growth/`, מוזג מהענף claude/audio-growth-merge. לא למזג את audio-growth-seo, הוא ישן. הגנה מהיעלמות: אם החישוב נכשל, הבנייה מחזירה את הגרסה האחרונה מ-git (`keep_last`), והשלב `growth` ב-tools/user_check.py חוסם פרסום שחסר בו עמוד או מחשבון.
**Bing ו-IndexNow, 30.12:** /en/audio-setup באינדקס של Bing. AI Performance פתוח ומציג 0 ציטוטים. tools/indexnow.py שולח ל-IndexNow את עמודי האודיו שהשתנו, כשלב בריצת הדילים הקיימת. עמוד הוואטים (EN+ES) משווה את ההספק שצריך ל-2, 3 ו-4 מ' לפי דפי היצרנים בלבד (growth/data.js, power), עם שיטה, נוסחה ומגבלות.
**גוגל, 29.12:** שתי המפות הוגשו ונקראו (sitemap.xml 2,522 כתובות, sitemap-audio.xml 48). בקשת אינדוקס התקבלה ל-10: audio-setup, build-a-system / montar-un-sistema, דף התרחישים ודף הוואטים (EN+ES), conectar-subwoofer-a-amplificador-estereo, 4-ohm-speakers-which-amplifiers. **אף אחד מהם לא היה באינדקס באותו יום.** לשאר העמודים החדשים עוד לא התבקש.
**גוגל, 30.12:** בעמודי הכלי (audio-setup וחמשת המסלולים, EN+ES) יש עכשיו תשובות קצרות, דוגמאות מחושבות ומקורות בתוך ה-HTML (growth/pages.py, SHOW). קישור ליועץ מתחתית כל עמודי האתר. בקשת אינדוקס התקבלה גם ל-check-compatibility / comprobar-compatibilidad ול-fix-sound-problem / resolver-problema-de-sonido. עדיין לא באינדקס.
**עיצוב Dealim Audio, 29.12 (אושר ע"י Ash, פורסם אחר הצהריים):** מראה חדש לעמודי האודיו בלבד (webgen/audio_shell.py, webgen/audio_ui/, gear/icons.js). כתובות, קישורי שיתוף, הטמעות, מדידה וכלי הכבלים לא השתנו. ליד כל תצורה (למשל 3.0) יש הסבר במילים פשוטות. צילומי מסך ישנים של הכלי מראים את המראה הקודם.

התאמת מצב: מה שמסומן "אומת" נבדק ב-29.12. השאר לפי המסמכים במאגר.

## 1. חלוקת עבודה
| מי | מה |
|---|---|
| Claude | קוד הכלי, נתוני המוצרים, כללי ההתאמה, תקלות, בדיקות, תחזוקה, והקידום שכבר רץ (סעיף 7) |
| הבינה של הקידום | מחקר, קידום והפצה בינלאומית. לא משנה קוד, כתובות או מדידה |

Claude לא מתחיל כרגע פרויקט קידום חדש. שינוי בכתובות, במבנה קישורי השיתוף או במדידה: רק בתיאום, דרך Ash.

## 2. כתובות (כולן תחת https://dealim.net)
| עמוד | EN | ES |
|---|---|---|
| הכלי המלא, כל המסלולים | /en/audio-setup | /es/audio-setup |
| בנייה | /en/audio/build-a-system | /es/audio/montar-un-sistema |
| שדרוג | /en/audio/upgrade | /es/audio/mejorar-mi-equipo |
| בדיקת התאמה | /en/audio/check-compatibility | /es/audio/comprobar-compatibilidad |
| פתרון תקלה | /en/audio/fix-sound-problem | /es/audio/resolver-problema-de-sonido |
| השוואה | /en/audio/compare | /es/audio/comparar |
| עזרה: dialogue | /en/audio/cant-hear-dialogue-on-tv | /es/audio/no-entiendo-los-dialogos-de-la-tele |
| עזרה: sofa51 | /en/audio/5-1-with-sofa-against-the-wall | /es/audio/5-1-con-el-sofa-contra-la-pared |
| עזרה: ampmatch | /en/audio/can-my-amp-drive-my-speakers | /es/audio/puede-mi-amplificador-con-mis-altavoces |
| עזרה: barstereo | /en/audio/soundbar-or-stereo-for-living-room | /es/audio/barra-de-sonido-o-estereo-para-el-salon |
| עזרה: boomy | /en/audio/why-does-my-bass-sound-boomy | /es/audio/por-que-retumban-los-graves |
| עזרה: mains | /en/audio/can-i-use-120v-amplifier-in-europe | /es/audio/usar-amplificador-120v-en-europa |
| עזרה: roomeq | /en/audio/audyssey-dirac-ypao-arc-included-or-paid | /es/audio/audyssey-dirac-ypao-arc-incluido-o-de-pago |
| עזרה: opensub | /en/audio/subwoofer-for-open-plan-living-room | /es/audio/subwoofer-para-salon-abierto |
| תצורות רמקולים | /en/audio/speaker-layouts | /es/audio/configuraciones-de-altavoces |
| קטלוג ומקורות | /en/audio/catalogue | /es/audio/catalogo |
| הטמעה | /en/audio/embed | /es/audio/insertar |

- גרסה להטמעה: /en/audio/widget, /es/audio/widget (noindex בכוונה, לא לקדם כעמוד).
- פיד: /en/audio/feed.xml, /es/audio/feed.xml. נתונים: /gear/catalog.json.
- /he/audio-setup הוא כלי הכבלים הישן בעברית בלבד. היועץ החדש לא קיים בעברית.
- כלי הכבלים הישן נמצא גם בתחתית /en|es/audio-setup, עם קישורי שותפים. קישור ישן (`?de=&a=&p=&ref=`) פותח אותו ראשון. לא לשבור.

## 3. מה הכלי יודע
- חמישה מסלולים: לבנות מערכת, לשפר קיימת (12 שאלות), לבדוק התאמה, לפתור תקלה צעד-צעד, להשוות 2–3 דגמים.
- תשובה ראשונה אחרי 2–3 שאלות, הכול ניתן לדילוג, בלי שמות דגמים ובלי הרשמה. ההרחבות מקופלות.
- "My current system": תיאור אחד של המערכת, נשמר רק במכשיר, משמש את כל המסלולים. כמה סאבים, מגבר חיצוני, תצורות עד 9.2.4.
- מתח חשמל לפי מדינה, מחירים מתוארכים ב-USD/EUR/GBP (המרה מסומנת "estimate"), רמת ביטחון לכל תשובה ומקור לכל נתון.
- 1,755 דגמים, 134 מותגים. לא כל דגם מוכן להתאמה או מתומחר.
- כללים כתובים, בלי בינה בזמן השימוש. ביועץ אין קישורי קנייה ואין השפעה של עמלות.

### מה מותר ומה אסור לטעון בפרסום
| מותר | אסור |
|---|---|
| חינם, בלי הרשמה, EN+ES | "AI ממליץ", "מודד את החדר שלך" |
| מבוסס על נתוני יצרן וחנות עם מקור ותאריך | "בדקנו", "האזנו", "המלצת מומחה" |
| אומר גם כשלא צריך לקנות | "המחיר הזול ביותר", "מחיר בזמן אמת" |
| היועץ בלי קישורי קנייה | "אין קישורי שותפים בעמוד" (בכלי הישן שבתחתית יש) |
| מספר הדגמים והמותגים, עם תאריך | ציטוט ביקורות או ציונים של אחרים |

שפה: אנגלית וספרדית בלבד, בכל העמודים שלמעלה. קהלים בשפות אחרות יגיעו לאנגלית; לא להבטיח תרגום.

## 4. שיתוף והטמעה
- "Copy link to this result": קישור שמשחזר תשובות, מערכת, נעילות ובחירות. מוסיף `ref=aud_share`. מחירים ושמות שהוקלדו ביד לא נכנסים לקישור.
- "Share…" (בנייד), "Save as image" (כרטיס PNG), "Copy as text".
- הטמעה: iframe אחד מעמוד /en/audio/embed או /es/audio/insertar. עד 28.12 לא נרשמה התקנה.
- קישור מוכן לתרחיש: `/en/audio-setup?r=build&g=movies&b=1200&c=USD&co=US&m=3`.
  `r` מסלול (build, upgrade, check, fix, compare); `g` מטרה (movies, music, both, speech, simple); `b` תקציב; `c` מטבע; `co` מדינה; `m` מרחק במטרים; `x` תקלה (speech, bass, place, lr, sync, tired); `bx`/`sp`/`sb` מזהי דגמים בבדיקת התאמה; `ma`/`mb`/`mc` בהשוואה.
  תמיד לפתוח את הקישור ולראות תוצאה לפני הפרסום.
- קובצי וידאו וכרטיסים מוכנים בשתי השפות: תיקיית `gear_media/` (רשימה ב-`index.json`).

## 5. מדידה
| מה | איך |
|---|---|
| מקור חיצוני | `?ref=<קוד>` בקישור מבחוץ בלבד (עד 24 תווים: אותיות, ספרות, `_`, `-`). נשמר 7 ימים ונרשם כ-SubID1 ב-Admitad כשיש קליק לחנות. קישור פנימי: `?slot=`, אף פעם לא `ref` |
| ביקורים לפי מקור | Cloudflare, לפי האתר המפנה. האם הפרמטר `ref` עצמו מוצג שם: לא אומת |
| ביקורים ואירועים | Cloudflare Web Analytics, בלי עוגיות. אירוע = צפייה בעמוד ריק `/ev/<שפה>-<מסלול>-<אירוע>` |
| אירועים בכל מסלול | start, done, better, share, shared, rig |
| נוספים ב-build | rec, tweak, tw-<פעולה>, lock, save, cmp, fork, trade |
| ביקוש לדגמים חסרים | `/ev/miss-<מותג>`, `/ev/gap-<מותג>`, `/ev/want-<מזהה>` |
| **שלבים לפי ערוץ** (מ-29.12) | `/ev/src/<en/es>-<מסלול או hub>-<ערוץ>-<visit/start/done>`. פעם אחת לכל שלב בביקור (לשונית), גם אם ההמלצה משתנה. done נספר רק אחרי שהגולש ענה על משהו: קישור מוכן שרק מציג תוצאה הוא visit. ב-Cloudflare לסנן לפי נתיב |
| קליקים לחנות (רק הכלי הישן) | Admitad, לפי SubID |
| אינדוקס | Search Console, המאפיין https://dealim.net/ |

- קודי `ref` תפוסים: aud_share, aud_embed, aud_video, aud_short, tg_audio, tg_share, yt_audio, dc_audio, tt, yt, qa<MMDD>, fba<MMDD>, fbb<MMDD>, ytp<MMDD>, li<MMDD>.
- קידומת פנויה לקידום החדש: `gx_<ערוץ><MMDD>`, למשל `gx_reddit0105`. כך התוצאות לא מתערבבות.
- רשימת הערוצים סגורה (`CHANNELS` ב-gear/app.js). מה שבא אחרי `gx_<ערוץ>` נחתך: `gx_reddit0105` נספר כ-gx_reddit. ערוץ שלא ברשימה נספר gx_other; להוסיף אותו שם לפני שמפרסמים. המקור: `ref` שבקישור, ואם הגיעו מעמוד אחר באתר, הקוד שנשמר ב-30 הדקות האחרונות.
- אומת ב-Cloudflare ב-29.12: ניסוי מבוקר שלח 7 אירועים (EN ו-ES, כולל 7 שינויי המלצה ורענון) ונרשמו בדיוק 7, כל אחד פעם אחת. לראות: Web analytics, dealim.net, Page views, מסנן Path starts with `/ev/src/`. לצפיות רגילות בלי אירועים: Path does not start with `/ev/`. הטבלה מציגה 5 שורות כברירת מחדל.
- בדיקת מדידה מבוקרת שלנו: `?ref=gx_test`. נספר רק תחת הערוץ test, גם במכשיר עם me=1, והאירועים הרגילים לא נשלחים.
- לפני בדיקה של הכלי במכשיר שלנו: לפתוח פעם אחת עם `?me=1`, אחרת הבדיקה נספרת. `?me=0` מבטל.
- עדיין אין די נתונים למסקנות. נקודות השוואה מתוכננות: 27.1 ו-26.2.2027.

## 6. כללים שחלים גם על הקידום
- PLATFORM_RULES.md, FORUMS.md ו-LINKEDIN.md: לקרוא לפני פרסום בפלטפורמה שמופיעה שם.
- Ash: אפס הוצאה נוספת, בלי קמפיינים בתשלום, בלי פורומים ישראליים, בלי אנשי קשר פרטיים, בלי חשבונות חלופיים, מעורבות מלאכותית או עקיפת חסימות.
- יוטיוב: Ash אישר העלאות ופוסטים ב-31.12.2026 (TASKS.md, סעיף video). העלאה דרך ה-API עדיין כבויה, חסרה כניסת OAuth.
- בלוסקיי, פינטרסט ואינסטגרם אוטומטי: כבויים בהחלטת Ash. לא להפעיל בלעדיו.
- גילוי נאות: זה האתר של Ash.

## 7. קידום שכבר רץ (לא לשכפל, לא לעצור)
שעון ישראל. המשימות המסומנות ✓ נראו פעילות ב-29.12.

| ערוץ | קצב | קישור | |
|---|---|---|---|
| טלגרם ES ו-EN, טיפ מהיועץ | שלישי 18:37 (GitHub, gear.yml), אחד בשבוע לכל ערוץ | tg_audio | לפי הקוד |
| סרטון זוג דגמים חדש | השבוע הראשון בכל חודש, אוטומטי | aud_short | לפי הקוד |
| TikTok, סרטון יומי (דילים, לפעמים כלי) | כל יום 11:37 | tt | ✓ |
| Quora | 3 תשובות ביום 15:43 | qa* | ✓ |
| פורומי אודיו, תשובות בלי קישור | כל יום 14:22, 2 בשבוע לכל פורום | אין | ✓ |
| יוטיוב, פוסט שאלה | יום א', באותה משימה | ytp* | ✓ |
| מדריכי קנייה באתר | א', ג', ה' 13:19 (מק 14:04) | subid למדריך | ✓ |
| קבוצות אודיו בפייסבוק | 10:10 ו-17:10 | fba*, fbb* | לפי PROJECT_STATE.md |
| /audio בבוט הטלגרם ובדיסקורד | תמיד, רק כששואלים | tg_audio, dc_audio | לפי הקוד |
| מדידה שבועית | א' 10:13 (מק 10:58) | | ✓ |
| תחזוקת מאגר ושאלה חדשה | 8 בכל חודש 20:43 | | ✓ |

חשוב: אותן קבוצות, פורומים ושאלות ב-Quora כבר מכוסים. לפני פרסום שם לבדוק ב-summary של projects/dealim בלוח הפיקוד וב-FORUMS.md מה פורסם. כדאי להתמקד במה שלא מכוסה: אתרים ובלוגים בספרדית ובאנגלית, ניוזלטרים, ספריות כלים, הטמעות.

## 8. קבצים שלא עורכים במקביל
| קבצים | סיבה |
|---|---|
| `gear/**` (engine.js, app.js, i18n.js, catalog.json, facts, tests, topics.py) | הכלי עצמו, בעריכה פעילה של Claude |
| `webgen/gear_pages.py`, `webgen/build.py` | העמודים, הכתובות והמדידה |
| `gear_media/**`, `gear/targets.json`, `gear/ledger.json` | תור הפרסום; עריכה ידנית גורמת לכפילות |
| `.github/workflows/**`, `cloudflare/**` | הריצות האוטומטיות |
| `public/**`, `data/**` | נוצרים מחדש בכל ריצת דילים, שינוי ידני נמחק |
| `CLAUDE.md`, `TASKS.md`, `PROJECT_STATE.md`, `CHECKS.md`, `LESSONS.md` | הוראות למשימות הפעילות |

לבינה של הקידום: לכתוב בקובץ חדש משלה, `PROMO_AUDIO.md` (יומן: תאריך, ערוץ, קישור, ref, תוצאה, ובקשות לפיתוח בסופו). Claude יקרא אותו לפני כל עבודה על הכלי.
אם יש לה גישת כתיבה: commit שמתחיל ב-`[CF-Pages-Skip]`, ו-`git pull --rebase` לפני push. יש מכסה של 500 פרסומי אתר בחודש.

## 9. בקשות לפיתוח
תקלה בכלי: הקישור המלא של התוצאה, מה הוצג, מה היה צריך להיות, שפה ומכשיר. דף נחיתה, תרגום או קישור מוכן: לרשום ב-`PROMO_AUDIO.md`, ו-Ash מחליט.
- 30.12.2026, guides: small answer tables live in `gear/topics.py` (field `tabs`: sofa on the wall, boomy bass) and in `CMP` in `growth/topics.py` (compare page). `data/audio_lastmod.json` now has one fingerprint per page, so sitemap dates and IndexNow cover only pages that really changed.
- 31.12.2026: new page and tool "I have speakers: find me an amplifier": `/en/audio/amplifier-for-my-speakers`, `/es/audio/amplificador-para-mis-altavoces`. Ready link: `?sp=<speaker id>&b=<budget for the amplifier>&c=<EUR|USD|GBP>&m=<metres>&co=<country>&ref=…` (more: `sr=tv~tt~pc~phone~streamer` sources, `ft=sub~stream~cal~phones` wishes, `bk=avr|any`). Counting name of the route: `amp`. All older links still work; some answers changed because an unproven amplifier is no longer recommended.
- 1.1.2027: new page with our own count, published minimum impedance of 95 speakers (77 until the top-100 round of 1.1.2027) rated 8 ohm: `/en/audio/8-ohm-speakers-minimum-impedance`, `/es/audio/altavoces-8-ohmios-impedancia-minima`. Approved by Ash. No other address changed.
- 1.1.2027: typed-in speakers can now carry their lowest impedance. Without a budget, amplifiers above about 3,000 $ (or twice the price of the speakers) are left out when something else fits; a typed budget lifts that. No address or link key changed.
