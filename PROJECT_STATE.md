# PROJECT_STATE — dealim.net (מצב הפרויקט להמשך בשיחה חדשה)

עודכן: 22.12.2026 ערב (סעיף 0א הוא התוכנית והמצב העדכני; סעיף 0 והשאר היסטוריה). בעלים: Ash. תשובות אליו: בעברית, קצר, טבלאות, ולכל המלצה זמן + עלות + צעד ראשון.

אין בקובץ הזה סיסמאות, טוקנים או מפתחות. כל הסודות נשמרים ב-GitHub Secrets או ב-Cloudflare, ו-Ash מזין אותם בעצמו.

---

## 0א. התוכנית המאוחדת (21.12.2026, אושרה ע״י Ash) — מקור האמת, ינואר–יוני 2027

**ריצה מתוזמנת: לפני הכול לקרוא TASKS.md (גובר על נוסח המשימה) ואת CLAUDE.md סעיף TWO COMPUTERS (מנעול).**

**מטרה:** תנועה והכנסה בלי השקעה כספית ובלי הפצה ידנית של Ash.
**עיקרון:** כלים שימושיים באתר (מתוכנית GPT) + הפצה יומית שכבר רצה. **כלל של Ash (21.12): לא מורידים שום פעולת קידום קיימת, רק מוסיפים ומשפרים.** ערוץ בלי קליקים מקבל פורמט אחר, לא ביטול.

### יעדים חודשיים
המדד: קליקים לחנות עם מקור מזוהה (Admitad SubID1), בלי הפורומים htmag/dtown/hfm. בסיס: 8 ב-5 שבועות (34 כולל פורומים, 16.11–21.12).

| חודש 2027 | קליקים | עמלה משוערת | מהלך |
|---|---|---|---|
| ינואר | 60 | $2 | הכלים באוויר, מלאי חג המולד מתחלף מ-3.1 |
| פברואר | 150 | $5 | מכפילים את הערוץ המוביל, משנים פורמט במי שחלש |
| מרץ | 400 | $13 | התראות מחיר + תוסף דפדפן עם קופונים |
| אפריל | 800 | $26 | כלי שני לפי חיפושים בפועל ב-Search Console |
| מאי | 1,400 | $45 | הרחבה בשוק שמוכר |
| יוני | 2,200 | $70 | החלטת Ash על ההמשך |

יעדים, לא תחזית: העמלה מניחה 2% רכישה (לא מוכח) ו-$1.6 לרכישה (ממוצע מחוץ לפורומים).

### מה רץ לבד
| חזית | קצב (שעון ישראל) | משימה | מדידה |
|---|---|---|---|
| TikTok + YouTube Shorts | סרטון ביום 11:37; א׳/ג׳/ה׳ מדגים כלי, שאר הימים מוצר | trig_015bwcpjTAbE4W5bbKUA1Tyo | tt, yt |
| Quora | 3 ביום 15:43 (2 ES, 1 EN); שאלות חיבור מקשרות לכלי "בנה מערכת" (לפי CLAUDE.md) | trig_01BQYdjBkgBnrsZoLqFibwQJ | qa* |
| מדריכי קנייה | א׳/ג׳/ה׳ 13:19 | trig_018GMf9BeGiGuLpuhn5vjvXN | subid למדריך |
| קבוצות אודיו בפייסבוק | 2 סבבים ביום 10:10, 17:10, עד 2 פוסטים בסבב; 12 קבוצות | trig_01Cux2AwecyqWUoxdKu5PFWo (Windows), trig_01GKY6BFDLZ9T89TQDqUhbZ1 (עותק מק, כבוי מ-22.12) | fba*, fbb* |
| מדידה שבועית של הכול | א׳ 10:13 | trig_01LmBmYsknmt2edvJLc5Yqkt | לוח הפיקוד |
| **בוט לקהילות של אחרים** | בענן, בלי מחשב: כל ~15 דקות (bot.yml), 1–2 דילים ביום לכל קהילה | GitHub Actions | *_grp_*, subid1 g<hash> לכל קהילה |
| כלי "בנה מערכת" | בעמוד, תמיד | /es/audio-setup, /en/audio-setup | *_guide_setup, setup_share |
| בוט "הדבק קישור" @dilim_check_bot | תמיד (Worker) | bitter-block-44f2 | *_bot_check, chk_* |
| בדיקת עמלות למוצרים ידניים | כל יום 12:23 | trig_01LEoqJSjQsT7MWVuaR42DvQ | לוח הפיקוד |
| קופונים | א׳/ב׳/ה׳ 09:17 (מק 09:47) + רענון Admitad יומי (coupons.yml) | trig_01FSAeYHtKSWvKdDGNrYufob, trig_01MqQG8ZD3aYmdx7CDo57JCM | *_calc_*, *_coupon_* |
| רענון מחירי אודיו | 24.12 20:00, אחר כך שואל את Ash אם לתזמן שוב | trig_012iA26vhvnAWWyNd5gcLXoN | לוח הפיקוד |
| בדיקה ותיקון שבועי | א׳ 08:41 | trig_018sKu9tSXjXmkTNQHyiNf6x | לוח הפיקוד |
| טלגרם ודילים | GitHub Actions, 4 ביום | ללא שינוי | *_tg_* |

כל הקידום רץ עד 18.1.2027 ואז מדווח ושואל את Ash אם להאריך. דורש מחשב Windows דלוק עם Chrome.

### יועץ האודיו, Dealim Audio (28.12.2026, תדריך של Ash)
- כלי אחד באנגלית ובספרדית: לבנות, לשדרג, לבדוק התאמה, לפתור בעיה, להשוות. `/en|es/audio-setup` (מעל כלי הכבלים הישן) ו-`/en|es/audio/*`. הכול ב-`gear/`, קוראים קודם `gear/README.md`.
- מאגר (הורחב 28.12 בלילה לבקשת Ash): 1,698 דגמים, 129 מותגים; 1,052 עם נתונים מספיקים להתאמה, 1,066 עם מחיר (USD/EUR/GBP). היעד: כ-110 מותגים, בלי תקרת דגמים. מקור ותאריך לכל שדה. מצב כל מותג מחושב מהנתונים. בלי קישורי קנייה ובלי עמלות: חריג יחיד לכלל העמלה.
- תוכן והפצה: `gear.yml` כל יום שלישי 16:37 UTC. טיפ אחד בשבוע בכל ערוץ טלגרם (ES, EN), סרטון זוג חדש פעם בחודש, בדיקת מקורות פעם בחודשיים. יעדים, סטטוס וסיבה: `gear/targets.json`; מה פורסם: `gear/ledger.json`.
- ממתין ל-Ash: אישור יוטיוב + כניסה אחת. בלוסקיי ופינטרסט נשארו כבויים לפי החלטתו מ-20.12.

### פיזור פוסטים בערוץ הספרדי (24.12.2026, אושר ע"י Ash)
`posts_per_run_total: {"es": 4}` ב-config/settings.json: עד 4 פוסטים בכל ריצה (4+4+2 ביום) במקום 10 בבת אחת. המכסה היומית נשארת 10. בכל ריצה עד פוסט אודיו אחד ופוסט אירוע אחד, והשאר דילים רגילים (`spread_run` ב-engine/core.py). הרחבה לשפה נוספת: להוסיף אותה לשדה. עברית ואנגלית לא שונו.

### מה נבנה ב-21.12
- **מחשבון קופונים** ב-/he/coupons ו-/es/coupons (webgen/coupons.py, `calculator`): הקוד הטוב לסל, כמה חסר לקוד הבא, ומוצרים מהאתר שסוגרים את הפער. subid `<lang>_calc_<niche>`. מוצג רק כשיש קודים פעילים.
- **טבלת "מה חסר לי לחיבור"** במדריך ה-DAC ב-es/en (webgen/chifi_guide.py, `routes`, עוגן #connect). subid `<lang>_guide_route`.
- **מדידה:** REF_JS חדש. `?ref=` = מקור חיצוני בלבד (עד 24 תווים, תוקף 7 ימים); `?slot=` = באנר פנימי ולא נוגע במקור. בלי ref, מזוהה המפנה: s_google, s_bing, ai_gpt, r_fb, r_quora ועוד.
- **כתובות לסרטונים:** /<lang>/tt, /yt, /ig, /fb, /qa ועוד מעבירות ל-/<lang>/?ref=<קוד>. קודם לא היו קיימות והמקור אבד.
- **404 אמיתי** (public/404.html). קודם כל כתובת חסרה החזירה את עמוד הבית עם 200.
- **נייד:** כפתור הקנייה במדריך ה-DAC כבר לא יוצא מהמסך.
- **אחרי החג:** `site_per_niche_from` ב-settings: מ-3.1.2027 היעד הוא 30 דילים לקטגוריה במקום 12, במקום מלאי חג המולד (כ-52% מהארכיון).
- **פייסבוק:** הצטרפות ל-7 קבוצות אודיו (הרשימה בפרומפט המשימה).
- healthcheck בודק גם את /es/tt ואת ה-404.

### בוט דילים לקהילות (21.12.2026, אושר ע״י Ash)
- **מה זה:** מנהל קבוצה/ערוץ טלגרם מוסיף את @dilim_deals_bot מהעמודים /es/bot או /en/bot, בוחר נושא, והבוט מפרסם שם 1–2 דילים ביום. המנהלים מגיעים אלינו: **לא שולחים פניות** (סיכון לחשבון הטלגרם של Ash, שהוגבל בדצמבר).
- **קוד:** engine/groups.py (פקודות, הפעלה, פרסום), webgen/bot_page.py (העמודים), engine/private_store.py (אחסון), .github/workflows/bot.yml.
- **פקודות למנהלים בלבד:** `/deals es coffee 1` (שפה, נושא, כמות), `/deals stop`. נושא מוצג בעמוד רק אם יש בו לפחות 8 דילים.
- **פרטיות:** מזהי קהילות ומנויי /alert מוצפנים (מפתח שנגזר מהטוקן) בענף bot-state. החלפת טוקן = הנתונים לא ייפתחו. לא להדפיס מזהים או שמות ללוגים. הסרת הבוט מוחקת את הרשומה.
- **רק groups.py קורא getUpdates.** לא להוסיף קורא נוסף.
- גילוי "קישור שותפים" בכל פוסט, כי זה מתפרסם בקהילות של אחרים.
- **ניסוי:** 30 יום (עד 20.1.2027), יעד 2 קהילות. Ash מקבל הודעה פרטית על כל קהילה חדשה.
- **בדיקה חיה 21.12:** קבוצת בדיקה פרטית בחשבון של Ash (Ash & Dilim Deals Bot): הפעלה, אישור ופוסט אחד, ואז `/deals stop` (0 קהילות פעילות). הקבוצה הריקה עדיין קיימת אצלו.
- **תזמון:** Worker bitter-block-44f2, cron `*/15 * * * *` שולח bot.yml (הוטמע 21.12 באישור Ash; הפעלה ראשונה אומתה ב-21:15). תזמון GitHub ב-bot.yml הוא גיבוי בלבד, כי הוא מאחר בשעות.
- **אינדקסים (21.12):** DirectoryTG: בעלות אושרה, הרישום בבדיקה אצלם (ניהול: @DirectoryTGApp > My listings, מהטלגרם של Ash). TelXplorer: הטופס נשלח ע״י Ash, בלי חשבון, ממתין לבדיקה ידנית; לא הוצג אישור. TGFind: דורש התחברות, לא נרשם. telegramchannels.me/submit: 404. Discord: לא נבנה, דורש חשבון מפתח.

### משוב GPT ודואט (21.12, ממתין ל-Grok)
- **תוקן ונבדק חי:** (1) המחשבון מדרג מוצרים לפי הסך הכול האמיתי אחרי ההוספה, ומציג ליד כל מוצר "חוסכים X" או "עוד X". קודם הומלצו מוצרים שמייקרים את הסל. (2) כפתור "Ir a AliExpress" / "לאליאקספרס" ליד כל קוד (בעברית תוקן רק ב-22.12 אחרי בדיקת דואט), subid `<lang>_coupon_<code>`. (3) במדריך ה-DAC בספרדית טווחי המחיר מוצגים ב-€.
- **הצעות לאישור Ash:** בוט "הדבק קישור", subid `*_bot_check`; מדריכים לפי שאילתות מ-Search Console במקומות 8–40; קיצור לכל סרטון שמוביל למוצר ולא לפיד; כלי "בנה מערכת" ששומר את הבחירות בכתובת ואפשר לשתף אותה; תצוגה מקדימה לפי נושא ובחירת תדירות בעמוד הבוט; ווידג'ט גרף מחיר להטמעה.
- **Admitad (נבדק ע"י GPT):** Toolbar = Needs approval, Coupon services ו-Messengers = Allowed. תוסף במרץ רק אחרי אישור.

### בוט "הדבק קישור" וקישורי סרטונים (21.12, באישור Ash)
- **בוט בדיקת קישור:** הקוד ב-Worker bitter-block-44f2 (cloudflare/scheduler-worker.js, נפרס 21.12, גרסה d95c9a6e). Webhook מטלגרם ל-POST /tg/check, ובדיקת header סודי שנגזר מהטוקן. צ'אט פרטי וגם inline: קישור (כולל a.aliexpress.com מהאפליקציה) -> מחיר שראינו, קופון מתאים וכפתור קנייה; subid `<lang>_bot_check`, subid1 `chk`. נותן קישור רק כשהעמלה ידועה: public/check.json (webgen/check_data.py, כ-1,060 מוצרים: עמלה מהפיד, או ליקוט עם comm_ok בתוך 10 ימים), או Admitad API (`aliexpress_commission`) אם הוגדרו ADMITAD_CLIENT_ID ו-ADMITAD_B64. בלי אלה מוצר לא מוכר מקבל "לא יכול לוודא", בלי קישור.
- **חי מ-22.12 04:44:** @dilim_check_bot (שם: "Dilim: precio y cupón AliExpress"; נוצר ב-BotFather בחשבון הטלגרם של Ash; inline פעיל; הטוקן כ-Secret בשם CHECK_BOT_TOKEN ב-Worker). Webhook הוגדר דרך /tg/check/setup. נבדק: קישור HiBy FC4 החזיר מחיר, קופון וכפתור קנייה תוך שניות. קודים לחדשים בלבד (NEW) הוצאו מ-check.json כי הוצגו כקופון כללי. אם מחליפים טוקן: לעדכן את ה-Secret ולפתוח שוב את /tg/check/setup. **Admitad API פעיל מ-22.12 05:20** (Secrets: ADMITAD_CLIENT_ID, ADMITAD_B64; scope aliexpress_commission). הבוט בודק עכשיו כל מוצר: מוצר מחוץ למאגר עם עמלה מקבל שם מה-API וקישור, בלי מחיר; מוצר עם עמלה 0 מקבל סירוב. נבדק: HiBy FC4 4%, UGREEN 4%, Shanling UA6 0% (סירוב), ATTACK SHARK מחוץ למאגר (קישור). גרסת Worker f9aa743d. **תיקוני QA 22.12 06:35 (גרסת Worker 27b06a65):** פרמטר start (למשל es_coupons, qa1222) קובע שפה (קידומת he_/es_/en_) ומקור; נשמר ב-KV בשם CHECK_KV (namespace dealim_check_bot) ל-30 יום, ו-subid1 הוא chk_<מקור>. רק דומיינים של AliExpress מתקבלים. /tg/check/setup לא משנה כלום אם ה-webhook כבר מוגדר ("already set"). אומת חי: עברית/אנגלית בטלגרם + start=es_coupons נתן תשובה בספרדית עם subid1=chk_es_coupons; evil.example נדחה.
- **כפתור "הצטרף לערוץ" (26.12, לבקשת Ash):** בכל תשובה של @dilim_check_bot בטלגרם (פתיחה, מוצר, קישור שגוי, מוצר לא מוכר, כרטיס ששותף), לפי שפה. קבוע CHAN ב-Worker, גרסה 02d1ac6f. מדידה: קישור הזמנה נפרד בשם bot בכל ערוץ (גם ב-settings.json, tg_invites.bot); טלגרם סופר הצטרפויות לכל קישור. לא מופיע ב-Discord. לא למחוק את הקישורים בטלגרם: הכפתור יפסיק לעבוד.
- **דיל יומי בפרטי (26.12, לבקשת Ash):** ב-@dilim_check_bot, בלי מונה עוקבים. הרשמה מיידית (כפתור בכל תשובה, או t.me/dilim_check_bot?start=<שפה>_day[_<נושא>][_<מקור>]), דיל ראשון מיד, ואז 1–2 ביום. בחירת נושא וכמות בכפתורים, /deals, ‏/stop מוחק את הרשומה. קוד: "private daily deals" ב-cloudflare/scheduler-worker.js, גרסה b1b71267; דילים מ-public/dc.json (כולם עם עמלה); מצב ב-CHECK_KV: pd:<chat>. שעות: עברית ואנגלית 12 (18), ספרדית 15 (20) לפי מדריד, בוקר באמריקה הלטינית. עד 12 הודעות ברבע שעה (מגבלת השרת החינמי). מעל כ-400 מנויים: לבדוק את מכסת הכתיבות של KV. באתר es/en: סרגל צף, תיבה ברשימה וסרגל צד (DAILY ב-webgen/build.py).
- **תיקיית שלושת הערוצים (26.12):** https://t.me/addlist/894l1nAFGbU1NDI8 , תיקייה "Dilim Deals" בחשבון של Ash. לא למחוק: הקישור יפסיק לעבוד. פוסט בערוץ העברי 26.12 10:31.
- **קישורי סרטון:** `python3 -m tools.video_link --id <id> --lang es --src tt` יוצר dealim.net/v/N שמפנה ישר למוצר באליאקספרס (subid `<lang>_tt_video`, subid1 `tt`) ומסרב למוצר בלי עמלה ידועה. משימת הסרטון עודכנה. /v/1 = HiBy FC4 (ES).
- **משימת המדריכים** עודכנה: הנושא נבחר משאילתות ב-Search Console במיקומים 8–40, עדיפות לספרדית.

### אפליקציית Discord (25.12.2026, באישור Ash: "עובד לבד גם כשהמחשב כבוי")
- **מה:** `/check <קישור>`, `/audio` (כלי האודיו, נתונים מ-public/dc-audio.json, קישור לאתר), תפריט הודעה "Check AliExpress price", ו-`/deals start|stop` למנהלי שרת (1–2 דילים ביום בערוץ). en/es/pt/he. אין קריאת הודעות ואין הודעות פרטיות יזומות.
- **איפה:** הכול ב-Worker bitter-block-44f2 (cloudflare/scheduler-worker.js, חלק Discord), HTTP interactions ב-POST /dc, פרסום מה-cron של 15 דקות. מצב ב-CHECK_KV: `dg:<ערוץ>`. דילים מ-public/dc.json (webgen/discord_feed.py). pt = דילים באנגלית ובדולר.
- **מצב 25.12 08:15:** חי. App ID 1585897506032848979, Worker 2c1c9612, פקודות רשומות, אייקון ובאנר הוגדרו (webgen/og/discord-*.png), 0 שרתים. עוד לא נבדק בשיחה אמיתית ב-Discord. מספר התקנות: /dc/setup מחזיר servers ו-users.
- **הבא:** התקנת בדיקה של Ash; רישום ב-top.gg / BotBoard / discordbotlist (טקסטים מוכנים: promo/discord-listings.md, Ash מתחבר). מחולל 'בקשת ייעוץ' בכלי האודיו נבנה 25.12.
- **הפעלה:** Secret אחד ב-Worker: DISCORD_BOT_TOKEN, ואז לפתוח /dc/setup (רושם פקודות, כתובת והגדרות; אפשר לפתוח שוב). אחר כך `discord_app_id` ב-config/settings.json, ואז נבנים /es/discord ו-/en/discord.
- **מדידה:** subid `<lang>_dc_check`, `<lang>_dc_<topic>`; subid1 קבוע: `dc`, `dc_feed`, `dc_audio`. מדיניות Discord סעיף 17 אוסרת להעביר נתוני API לשירותי מוניטיזציה, לכן אין בקישור שום מזהה שרת/ערוץ/משתמש, גם לא מגובב.
- **לא להפעיל את חשבון ה-Discord של Ash דרך הדפדפן** (אוטומציה של חשבון משתמש = סיכון השעיה). רק הבוט הרשמי.
- Admitad, AliExpress WW: Messengers = Allowed, ברזיל כלולה, רוסיה לא (נבדק בחשבון 25.12).

### אחרי דוח גרוק (22.12 ערב, באישור Ash)
- עמודי מדריכים (DAC, IEM, מקלדות), קופונים ובוט: `page(..., focus=(...))` מציג רק חמים + קופונים + הנישה הרלוונטית, ושאר הקטגוריות (כולל הארון של טליה) בכפתור "כל הקטגוריות". מדריך חדש: להעביר focus=("<niche>",). שאר עמודי האתר לא השתנו.
- קופונים: כפתורי 30/60/100 במחשבון (he/es), ציון מדינה (es ספרד, en ארה"ב), תאריך בדיקה לפי הייצוא של Admitad ב-es/en.
- בוט הבדיקה: כפתור שיתוף (switch_inline_query); כרטיס ששותף: subid1=chk_inl וכפתור חזרה לבוט (start=<lang>_inl).
- rzekl.com הוא דומיין מעקב של Admitad. נבדקו ~23 קובצי חסימה: נמצא רק ב-1Hosts Lite (חסימת DNS), לא ב-EasyList/uBlock/AdGuard/Brave/HaGeZi. s.click.aliexpress.com נמצא ב-StevenBlack. לא משנים עכשיו; הפניה פנימית ב-/go/ לא עוקפת חסימת DNS. האפשרות הרשמית: Admitad Teleport (קריאת שרת, בלי מעבר ב-rzekl).
- Worker: גרסה 155bdead נפרסה 22.12 20:31 (כפתור שיתוף), נבדק בטלגרם.
- רישומים 22.12: TGIndex ו-BotoStore, שני הבוטים, בלי חשבון, ממתינים לבדיקה. TDirectory נפסל (רישומי SCAM בדף הבית). FindMini (https://www.findmini.app): שני הבוטים הוגשו ואושרו בטלגרם של Ash (@findminiappbot) 22.12 20:49, מסלול חינמי, תשובה עד 5.1.2027; לא נרכשה בדיקה מהירה. בוט הבדיקה עם start=en_fm (subid1 chk_en_fm).
- לא מאושר/לא עושים: X, Show HN/OpenAlternative, ברזיל/מקסיקו. העברת הקובץ הזה למקום פרטי: Ash אמר עדיין לא.

### כלי "בנה מערכת" (22.12.2026, באישור Ash)
- עמודים: /es/audio-setup ו-/en/audio-setup (webgen/audio_setup.py). בוחרים מקור, יעד ותקציב; מקבלים עד 3 שרשראות עם כבלים וסכום. 24 שילובים, 18 מוצרים מ-audiophile_picks (כלל העמלה נשמר; מוצר שיוצא מהרשימה יוצא מהכלי, ומתחת ל-18 שילובים פעילים העמוד לא נבנה).
- קישור שיתוף: ?de=<pc|phone|bt|tv|tt|line>&a=<hp|bal|pas|act>&p=<50|100|200|300>&ref=setup_share. בפוסט: אותה כתובת עם ref של הפוסט.
- תמונה לשיתוף נוצרת בדפדפן (Descargar imagen). מדידה: subid <lang>_guide_setup, subid1 setup_share.
- החיבורים אומתו מול דפי יצרן/חנות ב-22.12. מוצר חדש: לאמת כניסות ויציאות לפני שמוסיפים.
- Nobsound P7: אומת ב-22.12 בעמוד המוצר באליאקספרס שהוא MM בלבד; השם ב-settings.json תוקן.

### בדיקת QA של דואט ותיקונים (22.12.2026 לילה)
כל ממצא אומת מול הקוד/האתר לפני תיקון. תוקן:
- מודעת בדיקה של מוכר ("test link, don't place the orders") הוסרה; `_BAD_LISTING_RE` ב-engine/core.py חוסם כאלה.
- Joom/ChicMe: שם החנות האמיתי בכפתור, בפוטר, באודות ובטלגרם (`store_label` ב-webgen/build.py). עמלה: שלוש התוכניות במצב Joined ב-Admitad (Joom 1.30–16.25%, ChicMe 12%, AliExpress), נבדק 22.12.
- Joom: ירידה מעל 60% לא מוצגת כהנחה ולא נבחרת כדיל (`joom_max_discount`), כי המחיר הקודם בפיד לא אמין.
- אירועים שהסתיימו: עמוד "המבצע הסתיים" + קישור לאירוע הפעיל, noindex. דיל שהסתיים: תווית, חלופות למעלה, בלי מחיר ואחוז בכותרת לגוגל.
- פוסט קופונים כפול: ריצה שחיכתה בתור עבדה על commit ישן ולא ראתה את סימון "כבר פורסם". job בשם run עושה עכשיו checkout ל-main.
- תצוגה מקדימה לשיתוף בכל עמוד (webgen/og, נוצר ידנית), כותרת לא דביקה בנייד, ניגודיות כפתורים 4.5+, כפתור "Ver resultado" בכלי האודיו, מחירים בפורמט ספרדי (49,89 €), עברית במדריך ה-DAC מובילה לקטגוריית האודיו.
- לא שונה: אין סינון לפי מחיר/מתנה בקטגוריות; המדריך של בלאק פריידיי לנערות נשאר.

### סריקת מערכת מלאה (22.12.2026, 23:00, לבקשת Ash)
נבדק: כל הדילים ב-3 השפות, 2,785 עמודים וכל הקישורים הפנימיים, 734 תמונות באתר החי, לוגים של 7 ריצות, workflows משבוע, בוט הבדיקה, סודות בריפו ובהיסטוריה (לא נמצאו), 25 עמודי מוצר באליאקספרס. תוקן:
- **הנחה מוגזמת:** "היה" חושב מול חציון ההיסטוריה גם כשהוא גבוה מהמחיר המקורי שהחנות מציגה. עכשיו הוא לעולם לא מעל מחיר החנות (`cap_was`, engine/run.py; evaluate ב-core.py). הנחה מעל 75% לא מוצגת ולא מתפרסמת (`max_shown_discount`, `suspicious_drop`).
- **מוצרים מתים:** `expire_absent_days` היה 36500 (כבוי מ-12.12). עכשיו 4 ימים בלי הופעה בפיד מלא = הסתיים. שינוי מחיר עדיין לא מוציא דיל, ומוצרים ידניים מוגנים.
- **קופונים שפגו** נעלמים מהעמוד לבד בדפדפן ברגע התפוגה (ENDS ב-webgen/coupons.py).
- **healthcheck** מחכה עד 5 דקות לפריסה של Cloudflare. זה הסביר כשלונות מ-13.12, 18.12 ו-21.12.
- **GTA 6:** רק ציוד ל-PS5/Xbox ומשחק; ירדו כרטיסי Raspberry Pi, כיסויי אייפון ומפצלי HDMI.
- **בוט הבדיקה:** לדובר אנגלית הוצג לפעמים שם מוצר בספרדית; תוקן ב-check.json.
- נחסמו זיופים ("replica with logo") ומכשירים עם טענות רפואיות.
- ידוע: לפיד אין מידע למי כל מוצר נשלח (ships_to ריק), לכן מוצר יכול להיות לא זמין במדינה מסוימת.

### מדריך עכברים (24.12.2026)
- /es/guide/attack-shark-r5-ultra-merece-la-pena-alternativas (webgen/mouse_guide.py), מוצרים ב-settings `mouse_guide_picks`, subid `es_guide_mouse`. מוצר מוצג רק כל עוד המזהה שלו ב-`manual_checks`; מחיר מעדכנים ב-`price_usd` ו-`checked`. פחות מ-3 מוצרים = המדריך לא נבנה.
- public/_redirects (נוצר בבנייה): 301 מעמוד הדיל הישן שגוגל מציג לשאילתה.

### מדריך Mirabox N4 Pro / Ajazz AKP05 (28.12.2026)
- /es/guide/ ו-/en/guide/mirabox-n4-pro-ajazz-akp05-stream-deck-plus (webgen/deck_guide.py), מוצרים ב-settings `deck_guide_picks`, subid `es_guide_deck` / `en_guide_deck`. אותם כללים כמו מדריך העכברים (`manual_checks`, `price_usd`, `checked`). בלי N4 Pro ובלי AKP05E המדריך לא נבנה. 1005007809064199 מופיע פעמיים: D200 ו-D200X הן שתי אפשרויות באותה מודעה, כל אחת במחיר שלה.
- public/_redirects נכתב עכשיו מכל המדריכים יחד: 301 גם משני עמודי דיל ישנים של AKP05 שגוגל עדיין מציג.

### בדיקות קבועות (23.12.2026)
הרשימה המלאה ב-CHECKS.md. אוטומטי אחרי כל ריצה: tools/data_check.py. הריצה המלאה הראשונה עם הכללים החדשים (23.12, 00:05) עברה: 897/887/900 דילים פעילים, אפס "היה" מעל מחיר החנות.

### שני מחשבים (23.12.2026)
- **בענן, בלי מחשב:** 4 ריצות הדילים (09:05, 14:05, 19:05, 00:05), רענון קופוני Admitad, שני הבוטים, בדיקות התקינות והתוכן, הבדיקה השבועית (א׳ 08:41).
- **צריך מחשב דלוק עם Chrome, רשום על שניהם:** פייסבוק 10:10/17:10 (מק 10:55/17:55), סרטון 11:37 (מק 12:22), קישורים ידניים 12:23 (מק 12:53), מדריך א/ג/ה 13:19 (מק 14:04), Quora 15:43 (מק 16:28), קופונים א/ב/ה 09:17 (מק 09:47), מדידה שבועית א 10:13 (מק 10:58), רענון אודיו 24.12 20:00 (מק 20:45).
- מנעול נגד כפילות: אוסף `task_runs` בחדר המצב. הכללים ב-CLAUDE.md, סעיף TWO COMPUTERS.

### הצעדים הבאים (לפי תאריך)
| מתי | מה | מי |
|---|---|---|
| 23.12, 22:59 | קודי BDIL/BDES פגים. הסריקה הבאה 24.12 09:17; לוודא שהאתר לא מציג קוד שפג | אוטומטי, Claude בודק |
| 24.12, 20:00 | רענון מחירי אודיו; אחריו Ash מחליט אם לתזמן שוב | אוטומטי + Ash |
| השבוע | Search Console: בקשת אינדוקס ל-/es/audio-setup ול-/en/audio-setup | Claude |
| השבוע | "הורדת תמונה" ושיתוף מהכלי בטלפון אמיתי | Ash |
| 27.12, 10:13 | מדידה שבועית ראשונה: כל הערוצים, הכלי, בוט הבדיקה ובוט הקהילות | אוטומטי |
| עד 5.1.2027 | אישור FindMini (שני הבוטים); באותה בדיקה גם TGIndex ו-BotoStore | Claude |
| 1.1.2027 | סיכום ביניים של פייסבוק | אוטומטי |
| 3.1.2027 | לוודא שהקטגוריות עולות ל-30 דילים (מלאי חג המולד יוצא) | Claude |
| 18.1.2027 | סוף תקופת ההרצה: דיווח ושאלה ל-Ash אם להאריך | אוטומטי + Ash |
| 20.1.2027 | תוצאת ניסוי הבוט לקהילות, יעד 2 קהילות | Claude |
| 31.1.2027 | יעד ינואר: 60 קליקים. לבחור את הערוץ המוביל להכפלה בפברואר | Claude + Ash |
| מרץ 2027 | תוסף דפדפן + התראות מחיר; קודם אישור Toolbar ב-Admitad | Claude + Ash |

**הושלם 21–22.12:** איחוד המשוב של GPT, דואט וגרוק; בדיקת הריצות של 22.12; DirectoryTG ו-TelXplorer באוויר; www עם 301; כלי "בנה מערכת"; כפתור שיתוף בבוט הבדיקה; ניקוי תפריט; תיאורי 3 הערוצים; שם ה-P7.

### פתוח
1. ~~העברת מזהי הבוט לאחסון פרטי~~ בוצע 21.12 (engine/private_store.py; היו 0 מנויי התראות).
2. מרץ: תוסף דפדפן. לבדוק ב-Admitad אישור ל-Toolbar (לפי GPT נדרש אישור, לא אומת). חנות Edge חינמית.
3. ~~www.dealim.net~~ בוצע 22.12: Redirect Rule 301 ב-Cloudflare, אומת כולל שמירת ref.
   YouTube: הסרטון של 21.12 לא הועלה בגלל באנר השעיה של Google Ads; החלטת Ash (21.12): לא להעלות ל-YouTube כל עוד הבאנר מופיע; TikTok ממשיך כרגיל.
4. רעיונות GPT שלא מומשו עכשיו: Worker + D1 למדידה (SubID מספיק), עמוד אודיו בעברית (Ash בחר בחו״ל).

---

## 0. מצב קודם (18.12.2026) — תוכנית חודש 2, עד 17.1.2027

**תוצאות חודש 1 (16.11–18.12, Admitad):** 4,690 קליקים לחנות, 25 מכירות, ‎$14.70 בהמתנה, ‎$0 מאושר. כל המכירות מקהל עברי: he_htmag_power 11, he_site_picks 4 (dtown), he_site_home 3, he_tg_fashion 2, he_site_audio 1. ספרדית/אנגלית: 0. לפי SubID1: dtown 10 קליקים → 4 מכירות; X/LinkedIn/Quora/Bluesky/פינטרסט/YouTube 0 קליקים; TikTok 3.

**הלקח:** מכירה מגיעה מתשובה למי שמחפש מוצר בקהילת התחום (htmag, dtown), לא מפרסום בפיד כללי.

**מטרה:** מכירה ראשונה מקהל ES/EN; 300 ביקורים אנושיים לעמודי העוגן. בלי תשלום, בלי עבודה ידנית של Ash. **יום החלטה: 1.1.2027** (פחות מ-20 ביקורים אנושיים ו-0 קליקים לחנות → מורידים את מסלול הקהילות בחו"ל ונשארים עם SEO).

**מה נבנה:**
- עמודי עוגן: /es|en/guide/aliexpress-dac-amplifier-guide.html (webgen/chifi_guide.py). 14 מוצרים מ-audiophile_picks עם comm_ok, DAC/מגברי אוזניות + מגברים לרמקולים פסיביים, 3 טווחי תקציב. subid es|en_guide_chifi. כתובת קצרה /es|en/guide → העמוד עם ref=tt_guide. קישורים מדף הבית (ref=home) ומעמוד האודיו (ref=niche_audio) ב-es/en. נשלחה בקשת אינדוקס ב-Search Console לשני העמודים (18.12).
- מוצר בלי עמלה = לא מוצג. הנחה לא נדרשת (החלטת Ash 18.12).

**הפצה (כל מקור עם ref משלו, נמדד ב-Admitad SubID1):**
- מנוע ראשי: קבוצות אודיו בפייסבוק ES/EN, משימה מתוזמנת trig_01Cux2AwecyqWUoxdKu5PFWo, 2 פוסטים לסבב, פורמטים 'תשובה' (fba…) ו'פרסומת' (fbb…) לסירוגין, עד 1.1. (לוח הזמנים צריך הארכה ידנית של Ash אחרי 20.12.)
- Quora EN/ES (qa1218, qa1218b, qa1218es), LinkedIn (li1218, li1218b – פוסט בלי קישור בגוף, קישור בתגובה), Bluesky (bs1218), TikTok 2 סרטונים (tt_guide), ערוצי טלגרם ES/EN (tg_es, tg_en).
- מדידה שבועית: trig_01B13jjGUAzWgChh4DhavxS3, ימי א' 10:13.
- נבדק ונסגר: פורומי אודיו ES/EN אוסרים קישורי שותפים (BandaAncha, Mediavida, ElOtroLado, r/BudgetAudiophile). Reddit חסום ל-Claude in Chrome.

**החלטות Ash:** ערוץ הטלגרם הספרדי לא משתנה. עוגן שני (מגברי אוזניות/נגנים) – שבוע הבא, אחרי שנלמד מהראשון. פוסטים נוספים בכל נושא – רק כש-Ash מבקש. דומיין התמונות ae-pic-a1.aliexpress-media.com מאושר בסביבת Claude (18.12).

---

## 1. מטרה

אתר דילים אוטונומי של AliExpress (ו-Joom, ומ-1.12 גם ChicMe, רק בספרדית ובאנגלית) עם קישורי שותפים של Admitad, בשלוש שפות שוות בחשיבותן: עברית, ספרדית ואנגלית.
- **יעד:** מנויים, תנועה והכנסה מעמלות, עם מינימום עבודה ידנית.
- **יעד קרוב:** 50–100 חברים אמיתיים לפחות בערוץ טלגרם אחד.
- **ערוצי טלגרם:**
  - עברית: t.me/mivtzaim_kuponim (כ-12 חברים, רובם הגיעו דרך htmag)
  - ספרדית: t.me/ofertas_descuentos_es
  - אנגלית: t.me/discount_deals_promo
- **הפצה נוספת:**
  - Pinterest (חשבון ashbaruh), דרך פידי RSS
  - Bluesky @dealimdeals.bsky.social
  - פורום htmag.co.il (ראה סעיף 6)
- **מצב (23.11):**
  - Admitad: כ-260 הקלקות מאז 10.11, 3 הזמנות ועמלה של $1.52 בהמתנה לאישור.
  - מבקרים אמיתיים: עשרות עד כ-120 ביום. רוב התעבורה ב-Cloudflare היא בוטים.

---

## 2. ארכיטקטורה — מה רץ איפה ומתי

| רכיב | איפה | מתי | הערות |
|---|---|---|---|
| ריפו | GitHub ashbaruh/deals-system | — | האתר נבנה לתיקייה `public/` ונשמר ב-commit לריפו |
| אירוח האתר | Cloudflare Pages ← `public/` | אחרי כל commit | הדומיין dealim.net נרכש ב-Cloudflare Registrar לשנתיים |
| מתזמן ראשי | Cloudflare Worker `bitter-block-44f2` (קוד: `cloudflare/scheduler-worker.js`) | cron `5 7,12,17,22 * * *` UTC = 4 סבבים ביום: 09:05, 14:05, 19:05, 00:05 בישראל (מ-28.11, Ash אישר; קודם 10 ביום) | שולח workflow_dispatch ל-`run.yml` (ו-cron `*/15` ל-`bot.yml`, מ-21.12). מחזיק את הסוד GH_TOKEN. כל סבב לוקח 35–110 דקות |
| לייב | `live.yml`, רק ידנית עם `manual=true` | — | ה-cron `37 17` נמחק מה-Worker ב-28.11. לייבים רק כש-Ash מבקש |
| גיבוי | `run.yml` schedule `43 1 * * *` UTC | אמור ב-03:43, בפועל GitHub מעכב בשעות (27.11 רץ ב-12:08) | רק גיבוי אחד |
| סבב דילים | `.github/workflows/run.yml` ← `python -m engine.run` | בכל הפעלה | ראה פירוט מתחת |
| תמונות לפינטרסט | שלב "Pinterest images" ב-`run.yml` ← `python -m webgen.pins` | אחרי הבנייה | continue-on-error. אם נכשל, הפיד נשאר עם תמונות המוצר |
| ניתוח תעבורה | Cloudflare Web Analytics, site_tag `2b96eb8e…` | — | מצב lite כבוי מ-23.11, כך שגם מבקרים מאירופה נמדדים |
| Crawler Hints | Cloudflare, הגדרות Caching | מ-23.11 | מודיע ל-Bing ולמנועים אחרים על עמודים חדשים (IndexNow) |
| Bing Webmaster | dealim.net ו-aitoolhd.com, יובאו מ-Search Console | מ-23.11 | sitemap נקרא בהצלחה, כ-1.4K כתובות |
| Search Console | המאפיין `https://dealim.net/` | — | ל-`sc-domain` אין גישה |

**מה עושה סבב דילים (`engine/run.py`):**
1. מושך פידים מ-Admitad.
2. בוחר דילים לפי `engine/core.py`, תוך השוואה להיסטוריית המחיר ב-`data/history.sqlite`, שנשמר ב-Actions cache.
3. מתרגם עם Gemini (`engine/translate.py`).
4. מפרסם לטלגרם (`engine/telegram.py`) ול-Bluesky (`engine/bluesky.py`).
5. בונה את האתר (`webgen/build.py`) ושומר ב-commit.

**קלטים ל-`run.yml` (workflow_dispatch):**
- `retranslate`: בנייה מחדש מהירה עם תרגום של שמות חסרים, בלי פרסום.
- `retranslate_all`: מוחק את מטמון התרגום ומתרגם מחדש את כל השמות.
- `publish_anytime`: מפרסם לטלגרם גם מחוץ ל-08:00–23:00.
- `cleanup`, `seed`, `preview`, `publish_preview`, `delta_hours`, `only_niche`.

**קבוצת concurrency:** GitHub שומר ריצה אחת בלבד בהמתנה. dispatch חדש מבטל את זו שממתינה. ריצה תקועה: `gh api …/runs/{id}/force-cancel`.

**שמות הסודות** (בלי ערכים):
- FEEDS_HE, FEEDS_ES, FEEDS_EN
- TELEGRAM_BOT_TOKEN, TELEGRAM_OWNER_CHAT_ID
- BLUESKY_HANDLE, BLUESKY_APP_PASSWORD
- GEMINI_API_KEY
- YT_STREAM_KEY (לייב)
- GH_TOKEN (ב-Worker)

**משימות מתוזמנות של Claude (נכון ל-24.11):**
- `trig_019BWAJzA5ywcZQ7RzJKXPnL`: "חדר הפיקוד". מעבד בקשות מהדשבורד, כל יום ב-20:17 שעון ישראל.
- `trig_01Q4mcyoRgaDmmCWFwq1WzRo`: רענון מחירי אודיופיל, 25.11 ב-18:00 UTC. בסוף כל ריצה הוא מתזמן את עצמו שוב לעוד 3 ימים.
- `trig_01XNkr5RVaE9h8uWsc6D8gkQ`: סבב אמזון ל-htmag. **כבוי**. רץ רק כש-Ash מבקש.

---

## 3. קבצי הגדרות חשובים

**`config/languages.json`** — לכל שפה:
- מטבע, שער, ערוץ, `post_times`, מחרוזות, ו-`niches`.
- נישות: brands, coffee, audio, nails, shoes, fashion, appliances, dashcam, power, watch, tech, pets, home, tools, car, sports, kids, dollar.
- שדות של נישה: `title`, `keywords`, `categories_exact`, `also` (כללים נוספים), `take_brands` (נישה שגוברת על "brands").

**`config/settings.json`:**
- **מחיר:**
  - `max_price_usd`: 150.
  - `max_price_usd_tools`: 300.
- **מותגים:**
  - `fav_brands`
  - `audio_brands`: 25 מותגים, כולל 16 שנוספו ב-24.11.
  - `audiophile_scout_brands`
  - `audiophile_picks`: 37 מוצרים ידניים, כל אחד עם `store` ו-`checked`.
- **אירועים (`events`):** gta6, black-friday, singles-day.
  - שדות: keywords, exclude, badge, subtitle, hero_css, hashtags, extra_per_run, site_extra.
- **עמלות וקצב:**
  - `commission_by_category`.
  - `max_posts_per_day` / `per_run`: לפי מה ש-Ash ביקש, 20 פוסטים ליום בכל ערוץ.
- **Joom:** `joom_*`.
- **ChicMe (מ-1.12):** `chicme_feed_id` (25178), `chicme_exclude_categories`, `chicme_shoe_categories`, `chicme_showcase*`, עמלה ב-`store_commission_override.chicme`. חנויות בלי מחיר קודם מוגדרות ב-`HIST_STORES` ב-`engine/core.py`.

**`data/`:**
- `deals_{he,es,en}.json`: ארכיון הדילים באתר.
- `history.sqlite`: היסטוריית מחירים ומטמון תרגומים.
- `live_links*.json`: קישורים קצרים `/l/`, `/g/` ו-`/f/` (‏`/f/` מיועד לפורום).

**`webgen/build.py`:**
- **עמודים:** עמוד לכל דיל, עמוד לכל נישה ועמוד לכל אירוע.
- **SEO ו-AI:** JSON-LD למוצר (שם בשפת העמוד מ-23.11), sitemap, robots, `llms.txt`.
- **פיד RSS:** 10 דילים לכל שפה, בשביל פינטרסט.
- **מעקב מקורות:**
  - `?ref=<code>` נשמר ב-localStorage ומתווסף כ-subid1 לקישורי Admitad.
  - דפי הפניה לפי מקור: `/tt`, `/yt`, `/ig`, `/pin`, `/tg`, `/fb`, `/wa`, `/rd`.

**subid ב-Admitad:**
- פורמט כללי: `lang_source_niche`.
- פורום: `he_htmag_<niche>`.
- הגעה מהפורום דרך האתר: subid1=htmag.

**`webgen/pins.py` + `webgen/Rubik.ttf`:** יוצר תמונות פין בגודל 1000×1500 עם תמונת המוצר, אחוז ההנחה, המחיר ולוגו dealim.net. את ה-bidi לעברית עושה הקוד עצמו (Layout.BASIC).

**`cloudflare/scheduler-worker.js`:** עותק של קוד ה-Worker. שינוי ב-cron נעשה בדשבורד של Cloudflare ובקובץ הזה באותו זמן.

---

## 4. החלטות וכללים של Ash

**כללי עבודה:**
- תשובות בעברית, קצרות, עם טבלאות.
- להחליט בשבילו החלטות תפעוליות שמשרתות את המטרה, בלי לשאול על כל צעד.
- לבדוק לפני שמדווחים "בוצע".
- לא מקלידים סיסמאות או טוקנים. Ash מזין סודות בעצמו.
- לא פותרים CAPTCHA, לא פותחים חשבונות ולא מבצעים תשלומים.

**הפצה:**
- **אינסטגרם:** רק מכינים קובץ וכיתוב. Ash מעלה בעצמו.
- **פייסבוק:** בלי עמוד פייסבוק חדש. מכבדים את הכללים של כל קבוצה.
- **קשרים אישיים:** לא משתמשים במכרים אישיים.
- **ספרדית ואנגלית:** מקדמים רק במקומות שמתירים זאת במפורש.
- **קישורים:** כל קישור שמתפרסם חייב להיות לחיץ.

**תוכן:**
- רק הנחות אמיתיות, שנבדקו מול היסטוריית 30 יום. לכל מוצר באתר חייבים להיות מחיר והנחה.
- בלי זיופים של מותגים.
- המותגים האהובים עליו: Zidoo, FiiO, Shanling, Aiyima, SMSL, Topping, Fosi.
- דילים של מותגי האודיו שלו מתפרסמים גם מעבר למכסת 20 ליום.

**כסף:**
- קודם דרכים חינמיות.
- תשלום רק אם בטוח שזה מביא חברים, רק בכרטיס אשראי או PayPal ובלי להתקין אפליקציות.
- אם יש פרסום ממומן, הוא הולך לערוץ הספרדי.

**שפות:** אף ערוץ לא נזנח, כולל העברי.

**Gemini:** רק לתרגום בתוך ה-pipeline ולתמונות. לא לניתוח.

**htmag:** ראה סעיף 6, והסקיל `htmag-amazon-posting`.

---

## 5. מה נכשל ולמה

| נושא | מה קרה | מצב |
|---|---|---|
| לייב יומי ביוטיוב | מ-18.11 ה-workflow דיווח "success" וה-ffmpeg שידר 10 דקות, אבל ב-YouTube Studio הופיע "No data". הסבירות הגבוהה: `YT_STREAM_KEY` לא תואם למפתח הנוכחי, ויוטיוב לא מחזיר שגיאה על מפתח כזה. הודעות "אנחנו בלייב" יצאו לטלגרם ול-Bluesky בלי שהיה לייב. דיווחתי בטעות "בוצע" בלי לאמת | **27.11: עובד.** `live.yml` הופעל מחדש; YouTube, Twitch ו-Kick אומתו בשידור. ההודעות לטלגרם נשלחות רק אחרי בדיקה שהשידור באוויר (`video/announce.py` → `is_live`). ב-27.11 הבדיקה ליוטיוב החזירה False מהשרת של GitHub למרות שהשידור היה באוויר, ולכן לא נשלחה הודעה. נוסף לוג, לבדוק בריצה הבאה |
| פינטרסט | 602 פינים, אבל כחשיפה אחת ב-30 יום. ההערכה: תמונות מוצר משוכפלות מאלי, ונפח ספאמי | 22.11: תמונות פין מקוריות ו-10 דילים בפיד לכל שפה. לבדוק חשיפות בעוד 4–8 שבועות |
| תרגום | Gemini החליף לפעמים בין פריטים בתוך אצווה (למשל פסלון חתול קיבל את השם "כרית ברך לרכב"). בעומס הוא מחזיר 429 או 503 | נוספה בדיקה שהמודל מחזיר את 3 המילים הראשונות של השם המקורי, והפסקה של 8 שניות בין אצוות. שמות שנכשלו נשארים באנגלית עד הרצת `retranslate` הבאה |
| אוטומציית אמזון ל-htmag | Cloudflare של הפורום חוסם בקשות מהענן. בעל האתר סירב לפתוח חריגה ולא מוכן לתת מפתחות | עובד רק דרך Chrome במחשב של Ash, ורק כשהוא מבקש |
| הרצה של המשימה המתוזמנת של htmag | נכשלה כי חשבון Claude הגיע למגבלת השימוש | כבויה |
| שתי שכבות תזמון | ה-schedule של GitHub התעכב עד שעתיים וביטל ריצות של Cloudflare | נשאר רק גיבוי לילי אחד |
| נישת חיות | מעט היצע: כ-18 פריטים באלי, ו-Joom נחסם ב-boot_noold | לא שוחרר. לבדוק שוב ב-1.12 |
| חסימת בוטים מעתיקים (WAF) | הפעולה נחסמה למערכת האוטומטית | לא בוצע. ניקוי נתונים בלבד, בעדיפות נמוכה |
| `index_html` | קרס כש-"off" היה מספר | הערך חייב להיות מחרוזת, למשל "-63%" |

---

## 6. htmag.co.il (פורום phpBB, משתמש claudia5)

**הסתיים 25.12.2026 (החלטת Ash).** מנהל הפורום ביקש רק דילים של אמזון. לא מפרסמים יותר, לא ב-f=107 ולא ב-f=110, אלא אם Ash מבקש במפורש. מה שלמטה הוא היסטוריה.

**אמזון (f=107), העמלה של הפורום:**
- **מבנה:** מוצר אחד בכל פוסט. כותרת `$<סה"כ> עד הבית \ <תיאור עם מותג ודגם>`.
- **גוף הפוסט:**
  - תיאור, הנחה ומחיר מקורי.
  - מחיר, משלוח לישראל, מיסים וסה"כ.
  - מידה וצבע שנבדקו.
  - תמונה `[img]https://m.media-amazon.com/images/I/<id>.jpg[/img]` (חובה לפי Ziv).
  - שורת מחיר: `מחיר: X$ + משלוח לישראל Y$ + מיסי יבוא Z$ = סה"כ T$ עד הבית`.
  - קישור נקי `https://www.amazon.com/dp/ASIN` בשורה נפרדת.
  - שורה ריקה בין חלק לחלק.
- **אסור:** קישורים מקוצרים, קישור נוסף מלבד אמזון.
- **אימות לפני פרסום:** לקרוא בדף המוצר את "Price / AmazonGlobal Shipping / Estimated Import Charges / Total" ואת `#availability`. מחירי וריאציות משתנים (Levi's Ribcage קפץ מ-59.85 ל-140).
- **נפסלים:**
  - מוצר שהמשלוח שלו גדול מ-50% מהמחיר.
  - מוצר חשמלי של 110V בלבד.
  - מוצר שכבר פורסם בפורום (לפי מותג ודגם).
  - יותר מ-2 מוצרים מאותו מותג בסבב.
- **קצב:** 150 שניות בין פוסטים. לשמור את ההתקדמות ב-localStorage, כי הדף עלול להיטען מחדש.
- **הסבבים האחרונים:**
  - 23.11: נושאים 404795–404804.
  - 24.11: נושאים 404812–404821.
  - 27.11: נושאים 404912–404915.
  - 28.11: נושאים 404936–404945 (Corsair RX120, CK Bubble Lamb, CK Cali Mini, Levi's Low Slim Boot, Levi's 541, TH פשתן, TH רבע רוכסן, Columbia Arcadia II, Crocs LEGO, Skechers Glide-Step נשים).
  - 28.11 ערב (כותרות "בלאק פריידיי"): 404948, 404949, 404951–404953 (HyperX Origins 2 65, Razer DeathAdder V3, Razer Kraken Kitty V2, TH Regular Straight, TH צ׳ינו).
  - 29.11 ערב (כותרות "| סייבר מאנדיי"): 404981–404990 (Columbia Ascender, Razer Huntsman V3 Pro TKL, TH Cable Knit, NB 608 V5, Columbia Voodoo Falls, Razer Basilisk V3 35K, Eddie Bauer CirrusLite, Reebok Nano Gym 1.0, Cardo 45mm, UA Charged Valsetz Zip).
  - 30.11 (כותרות "| סייבר מאנדיי"): 404998–405002 (Columbia Powder Lite II, Razer Huntsman Mini, NORTIV 8 Snow Boots, Razer Naga V2 HyperSpeed, MAGCOMSEN Corduroy Sherpa).
  - שיטה מהירה: fetch ל-`/s?k=...&rh=p_n_deal_type%3A23566065011` → פרסור; ובדף מוצר (fetch) הטבלה עם "Import Charges" נותנת Price/Shipping/Imp/Total לישראל.

**HT Deals (f=110), העמלה של Ash:**
- **מה מותר:** קישורי Admitad מלאים וגלויים, בשורה נפרדת: `https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/?ulp=<aliexpress item url encoded>&subid=he_htmag_<niche>`.
- **מה Ash החליט:** להוסיף בסוף כל פוסט שורה אחת שמקשרת לעמוד באתר עם `?ref=htmag`, בשביל לגייס חברים לטלגרם.
- **פוסט סיכום:** רק כש-Ash מחליט.
- **מכסה:** אין מכסה יומית.
- **פוסטים אחרונים (23.11):** 404805 (אודיו) ו-404806 (UGREEN ו-Baseus).
- **28.11:** 404947 (רכזת UGREEN 7-in-2, ₪70.88) ו-404950 (עגינה UGREEN 7-in-1, ₪88.19). מחירים בש"ח כפי שמוצגים ב-he.aliexpress. מתחת ל-₪74 בהזמנת Choice יש משלוח ₪7.49.
- **29.11 ("| סייבר מאנדיי"):** 404991 RK S85 (₪362.22), 404992 BGVP Scale Pro (₪126.46), 404993 AJAZZ AK980MAX V2 (₪290.90), 404994 MHW-3BOMBER (₪124.21). Attack Shark R2 נפסל — לא נשלח לישראל.
- **30.11:** 404996 הארון של טליה (4 פריטים עם תמונה לכל פריט: מגפוני פרווה 22.80$, ג'קט עור סינטטי 35.47$, מכנסיים מחויטים 21.36$, סט שמלה 17.61$; קישור ל-dealim.net/he/talia.html?ref=htmag). 404997 תזכורת "בלאק פריידיי נגמר ב-3.12" (UGREEN KVM 25.89$, רכזת UGREEN 5-in-1 16.15$, Baseus Stylus Lite 16.85$). סדר בכל פריט: שורת שם, קישור Admitad, ואז [img] — כדי שהקישור הראשון יהיה Admitad. המבצע של אליאקספרס נגמר 3.12 23:59 (CET).
- **מה עובד:** הנושא "בלאק פריידיי" הביא הכי הרבה צפיות (94), ואחריו סיכומים מבוססי מותג. פרסום בערב.

---

## 6א. קמפיין סרטון טוויטי בפייסבוק (בלאק פריידיי, 27.11)

**הנכסים:** סרטון קידום של 18.6 שניות עם החתולה טוויטי, בעברית, ספרדית ואנגלית. הקבצים ב-`/home/claude/promo` (סשן זמני):
- `tweety_dealim_{he,en}.mp4`
- גרסאות דחוסות להעלאה (≤3.8MB): `tweety_{he,es,en}_fb.mp4`. הגדרות הדחיסה: crf 27, maxrate 1.4M, aac 96k.

**שיטת הפרסום (דרך החשבון של Ash ב-Chrome):**
1. הסרטון עולה בגוף הפוסט, עם טקסט שונה בכל קבוצה. בטקסט עצמו אין קישור, כי קישור בגוף הפוסט מגדיל את הסיכוי לדחייה.
2. הקישור לאתר נכנס כתגובה ראשונה מיד אחרי הפרסום: `https://dealim.net/<lang>/?ref=fb_tweety`.
3. בין פוסט לפוסט עוברות 3–10 דקות.
4. המצב של כל פוסט נבדק ב-`/groups/<id>/my_posted_content`, ב-`my_pending_content` וב-`my_declined_content`.

**אישור:** ב-27.11 Ash אישר להצטרף לקבוצות, לאשר כללי קבוצה ולפרסם בלי לשאול בכל פעם.

**מצב ב-27.11, 12:55:**

| מצב | קבוצות |
|---|---|
| ✅ פורסם + תגובה עם קישור (12) | EN (נוספו 12:15–12:40): aexpresscouponpromocodedeals (1.9K), aexpresspromoandcouponcodeglobal (11K), 2131451090662594 welcome deals trusted (1.3K). ES: Best Aliexpress, Aliexpress Mexico Dudas y Compras (50K), Cupones Ofertas descuentos Todos los dias (21K). EN: Shopping Discounts Offers (49K), Aliexpress products, Aliexpress Big Sale (31K), Ali express products, Ali Express Products (3.7K), Aliexpress Affiliate marketing 1454095598757208 (8.8K) |
| ⏳ ממתין לאישור מנהל (16, נכון ל-12:35 אף אחד עוד לא אושר; בדיקה מתוזמנת ב-14:37). התגובה עם הקישור תתווסף אחרי האישור | EN: couponsfromchinacom (19K), THE BARGAIN BIN 1032826214055528 (800K), GOOD GOLLY 837612917680653 (384K), blackfridayad (177K), 296804256287111 (107K), 1985465295015321 (44K), 1040511414605438 (61K), 1189744009506598 (26K), 528235004572113 (24K), coupons.coins (18K). ES: chollocupones (78K), comunidad.aliexpress.peru (50K), ofertasmazon (36K), OFERTAPERU (28K), chinaofertasycupones. HE: alioutlet.sale (20K) |
| ❌ נדחה / ⚠️ לא ברור | CHOLLOS Y DESCUENTOS נדחה. ofertastopmexico ו-aliexpressperududas: הדף מחזיר "התוכן לא זמין" |
| 🚫 דולג | AliExpress Chile: הכללים אוסרים קידום |

**לקחים:**
- קבוצות גדולות (מעל 20K) כמעט תמיד בודקות משתתף חדש לפני הפוסט הראשון שלו.
- קבוצות אליאקספרס קטנות-בינוניות מפרסמות מיד.
- יש קבוצות שבהן הפוסטים של Ash נשארים "ממתין" לנצח, ולכן מדלגים עליהן: welcome Deal, COUPONS & PROMO CODES, Group Buy, online shopping group, Aliexpress Online Shopping, Shopping Reviews, Alibaba-AliExpress, 357963973628413.
- **למדידה:** ב-Admitad ובאתר, ההגעה מהקמפיין נספרת לפי `ref=fb_tweety` (subid1).

**28.11:** קבצי הסרטון נמחקו (סשן זמני). ההפצה נעשתה בשיתוף ה-reel הקיים (EN: /reel/1574146414756692, ES: /reel/1673378377533433) לקבוצות חדשות, עם טקסט אנושי בלי אימוג'ים, וקישור `?ref=fb_tweety` בתגובה. פורסם + תגובה: Ofertas Exclusivas de AliExpress Mexico, Aliexpress España (497067964646544). ממתין: Black Friday Steals & Hot Deals (221739400799965, 55K), Black Friday Deals, Coupons & Freebies (finds01, 35K), The Savvy Shopper (76K). הוסר אוטומטית: Online Shopping Deals & Coupons (112067756147507). הצטרפתי גם ל-Black Friday deals (675773572864856, 64K) — עוד לא פורסם שם. Krazy Deals ו-ALIEXPRESS MEXICO DUDAS דורשות שאלון השתתפות.

**29.11 ערב, קמפיין "Cyber Monday" בקבוצות (ref=fb_cyber):** תמונה 1200x630 שנבנתה ב-PIL מתמונות ה-pins שבריפו (`public/pins/en/*.jpg`, חיתוך 100,180–900,980), EN/ES, הועלתה עם file_upload ל-input הקובץ בדיאלוג. ✅ פורסם + תגובה עם קישור: Telegram business (558171136243757), Best Aliexpress, Aliexpress España, AliExpress Coupons Promo Codes & Deals (aexpresscouponpromocodedeals). ⏳ ממתין (אין תגובה עם קישור — להוסיף אחרי אישור): Aliexpress Big Sale, Shopping Discounts Offers, fanpagemarketingchannel (קישורים בגוף), Ofertas Exclusivas Mexico, Aliexpress products 765449285621800, Ali Express Products 1103338497702224, Ali express products 154163604359086, Cupones Ofertas 851028722952212, Aliexpress Affiliate marketing 1454095598757208 (קישורים בגוף). דולג (פוסט ישן עדיין ממתין): Black Friday deals 675773572864856, quechollazos, telegramgroupslinks2, 1021616217165298, 1311441174474358, 1459024054371123, 2131451090662594, aexpresspromoandcouponcodeglobal, 896896249448143, alioutlet.sale. 1014586198597669 = קבוצת קנייה/מכירה בלי "Write something". **לקח:** ב-29.11 רוב קבוצות האליאקספרס באנגלית עברו לאישור ידני.

## 6ב. הארון של טליה (27.11)

- **לייב טליה (28.11):** `live.yml` עם `source=talia` → `LIVE_SOURCE=talia`, קישורים dealim.net/t/N, subid `en_{ytlive|twitch}_talia`. Twitch+Kick עובדים (כותרת [Rerun] Talia's Closet…). YouTube: המפתח ב-`YT_STREAM_KEY` לא תואם ל-Default stream key ב-Studio ("No data") — Ash צריך להדביק מפתח עדכני.

- קטגוריה בשם בתו של Ash: he "הארון של טליה", es "El armario de Talia", en "Talia's Closet". בגדי נערות טרנדיים שטליה בחרה.
- **כללים קשיחים:** רק השם הפרטי שלה מופיע באתר. אין תמונה שלה ואין גיל. פריטים חושפניים (בגדי גוף, חזיות וכו') לא נכנסים לקטגוריה שלה. 7 פריטים כאלה (23–29) הוסרו מהאתר לגמרי לבקשת Ash.
- **נתונים:** `config/settings.json` → `talia_picks`, 22 פריטים. לכל פריט: id, img, name_he/es/en, price_usd, list_usd, store, checked. המחירים נבדקו ב-27.11. מקור הנתונים: `/home/claude/talia/raw.jsonl`.
- **קוד:** `webgen/build.py`: TALIA, talia_cards, talia_rail, talia_page.
- **מה נבנה:**
  - דף `/<lang>/talia`
  - קישור "👗" בתפריט
  - שורת פריטים בדף הבית ובנישת אופנה
  - הדף נכלל ב-sitemap
  - הקישורים הם Admitad עם `subid=<lang>_site_talia`
- **באוויר מ-27.11 12:55.** הבנייה נעשתה מקומית ונדחפה לאוויר (Cloudflare מפרסם בכל commit).
- **מדריך בלאק פריידיי (27.11):** כתבה בכתובת `/<lang>/guide/black-friday-teen-girls`, מכוונת להורים לנערות. 22 הפריטים מחולקים ל-4 קבוצות, עם 4 טיפים (מידות, משלוח, מחיר, לשתף אותה) ו-schema מסוג Article. קישורי השותפים עם `subid=<lang>_site_guide`. באנר בדף הבית עד `GUIDE_UNTIL` (2026-12-01). הקוד ב-`webgen/build.py`: GUIDE ו-guide_page.
- **פרסום בפייסבוק (27.11):**
  - פוסט בפרופיל של Ash עם קולאז' בעברית ו-`?ref=fb_talia`.
  - Best Aliexpress: קולאז' בספרדית.
  - Shopping Discounts Offers ו-Aliexpress Big Sale: נוסח כללי, קולאז' "Black Friday fashion for teen girls", ובתגובה קישור למדריך עם `?ref=fb_bfgirls`.
  - **כלל:** בקבוצות ציבוריות מפרסמים בלי השם של טליה ובלי "הבת שלי". מערכת הבטיחות חסמה פרסום שהציג אותה בשמה.
  - הקולאז'ים ב-`/home/claude/promo/talia/`.
- **פוסטים ב-htmag, HT Deals (f=110), 27.11:**
  - מעילים וג'קטים: https://htmag.co.il/phpbb/viewtopic.php?t=404920 (5 דילים, החל מ-12.02$).
  - כל הקטגוריה: https://htmag.co.il/phpbb/viewtopic.php?t=404922. כולל סט טרנינג חם (16.11$), בומבר ורסיטי (22.54$), סט Y2K נמר (14.92$), מגפי שלג (29.05$) וכיסוי אייפון 17 פרו (13.38$). המחירים כוללים משלוח.
  - שני הפוסטים פורסמו בלי השם של טליה. Ash משנה את הכותרת בעצמו כדי להוסיף את השם, ומוסיף שורה כמו "שטליה בחרה בעצמה".
  - בגוף הפוסט: לכל מוצר קישור Admitad עם `subid=he_htmag`, ובסוף קישור למדריך `dealim.net/he/guide/black-friday-teen-girls.html`.
  - **שיטת פרסום:** בטאב posting.php לוחצים על שדה הכותרת (~1000,442) ועל העורך (~800,580), מקלידים, גוללים 10 למטה ולוחצים "שלח" (~596,229). JS לא מוצא את שדות הטופס.
  - **משלוח בפריטי Choice:** כ-1.02$ כשהסל מתחת ל-12$. להוסיף את זה לסה"כ.
- **טלגרם, טליה בלבד (29.11):** `settings.telegram_talia_only` = טוקן. בסבב הבא שמפרסם בכל ערוץ עולים רק פריטי talia_picks (עד max_posts_per_run, הכי הרבה הנחה קודם, בלי חזרות), subid `<lang>_tg_talia`. סמן `data/talia_tg_<טוקן>_<lang>.done` מונע חזרה. לסבב נוסף: לשנות את הטוקן.
- **בהמשך:** לייב בטיקטוק עם טליה, רק כש-Ash יבקש. לרענן מחירים אחרי בלאק פריידיי. מוצע ולא אושר: קולאז' 4 פריטים עם כיתוב לאינסטגרם, וסדרה שבועית "הבחירה של השבוע".

---

## 6b. כלל העמלה (Ash, 15.12.2026) — מוחלט
כל מוצר באתר וכל מוצר שנוסף ידנית חייב להכניס עמלה. פירוט ומנגנון בקובץ `CLAUDE.md`: שדה `comm_ok` (תאריך בדיקת SiteStripe) בכל בחירה ידנית; הבנייה מסתירה בחירות של טליה/אופנה בלי השדה; `tools/healthcheck.py` נכשל אם חסר או ישן מ-10 ימים. **רענון האודיופילים: אחרי בדיקת SiteStripe מוצלחת לכל פריט (חדש וקיים) מעדכנים `comm_ok` להיום.**

## 6ג. פורומי אודיו בחו"ל (26.12.2026)

**התוכנית המלאה, הכללים המעודכנים של כל פורום והיומן: FORUMS.md (גובר על הטבלאות כאן).**

חשבון: `ashbaruh`, נפתח עם "כניסה עם Google" (ashbaruh@gmail.com), בלי סיסמה. לפי הכללים שנקראו, בכל הארבעה אסור לקשר לאתר מסחרי שלנו: תשובות בלבד, בלי קישורים, בלי חתימה ובלי לטעון לניסיון שלא היה.

| פורום | כלל | תשובה ראשונה |
|---|---|---|
| foro.avpasion.com | בלי קישורים מסחריים שלא אושרו | /t/...8896 (Win+K ב-LG) |
| forums.whathifi.com | אסור לקשר לשירות שיש לך קשר אליו | thread 144029 (סטרימר) |
| hifivision.com | פרסום רק בתשלום, גם לא בחתימה | thread 105904 (כבל רמקולים), מחכה לאישור מנהל |
| community.klipsch.com | תוכן של חדשים עובר אישור | topic 242336 (הגנת טוויטר) |

**סבב שני (26.12, 04:55).** החלטת Ash: להירשם לעוד מקומות, עדיין בלי שום קישור לאתר; תוכנית קידום תיבנה בהמשך. כולם בכניסה עם Google, בלי הודעות עדיין.

| פורום | שם משתמש | כלל שנקרא |
|---|---|---|
| www.avforums.com (חשבון ותיק) | claudia555 | **אסור תוכן שנכתב ב-AI**, אסור לאזכר עסק שלך. לא לפרסם שם תשובות של Claude |
| www.avsforum.com (חשבון ותיק) | ashbaruh | אסורים קישורי שותפים, קוד הפניה ופרסום |
| www.mediavida.com (ES) | ashbaruh | אסורים קישורי קידום |
| forum.headphones.com | ashbaruh | בהנחיות רק איסור ספאם; שייך לחנות |
| www.hispasonic.com (ES) | usuario1257662 (Ash Baruh) | לא נקרא |
| www.diymobileaudio.com | ashbaruh | לא נקרא |
| www.hometheatershack.com | ashbaruh | לא נקרא |
| forums.tomsguide.com | ashbaruh | לא נקרא |
| forums.tomshardware.com | ashbaruh | לא נקרא |

לפני הודעה ראשונה בפורום שכתוב לידו "לא נקרא": לקרוא את הכללים (קידום עצמי ו-AI).

לא נפתח: forosdeelectronica.com (Google login תקול אצלם; AI מותר רק עם גילוי ואימות של המשתמש; קישורי שותפים אסורים). שאר 26 הפורומים דורשים סיסמה: Ash החליט 25.12 לא להמשיך איתם.

## 7. משימות פתוחות לפי עדיפות

0. **קמפיין טוויטי בפייסבוק:** לבדוק את 16 הפוסטים הממתינים ולהוסיף תגובה עם קישור לכל פוסט שאושר (ראה 6א). אחרי יומיים לבדוק קליקים עם `fb_tweety`.

1. **רענון מחירי אודיופיל (כל 3 ימים):** **14.12: בדיקת זכאות לעמלה חובה לכל בחירה, חדשה וקיימת:** בדף המוצר בסרגל SiteStripe לא מופיע "אינו כשיר", והדף לא 404. אחרת מסירים ומוסיפים את המזהה ל-`audiophile_blocked_ids`. ב-14.12 הוסרו 12 (כל 8 של BrightAudio, 3 Shanling, 1 iBasso שנמחק). 27.11 נוספו 12 מוצרים (48 סה"כ). **חובה בכל ריצה** — לא רק רענון מחירים: חיפוש לפי מותג (`aliexpress.com/w/wholesale-<brand>.html?sortType=total_tranpro_desc`) לכל `audiophile_scout_brands`, אימות בדף המוצר (`[class*=price--current]`, `[class*=price--original]`, שם חנות). מוסיפים רק: חנות רשמית או מורשה (HiFiGo, Shenzhenaudio, Linsoul, DD-Audio). **לא BrightAudio**, הנחה 12%–55% (מעל 55% = מחיר מחירון מנופח), לא אביזרים. ב-27.11 לא נמצאו: Sabaj, Loxjie, Ugoos (אין תוצאות); Gustard ו-Tangzu (הנחה 10%); Douk (71%, מנופח); iBasso (חנות לא מורשית או הנחה מנופחת).
2. **מעקב חשיפות:**
   - Bing (Search Performance ו-AI Performance).
   - Admitad לפי subid: he_htmag_*, htmag, es_site.
   - חשיפות בפינטרסט עם תמונות הפין החדשות.
   - הקהל הספרדי ב-Web Analytics, עכשיו שגם אירופה נמדדת.
3. **גידול טלגרם:**
   - לשאול את בעל htmag אם מותר קישור לערוץ או חתימה בפרופיל.
   - פרסום ממומן לערוץ הספרדי נשקל, רק בכרטיס או PayPal.
4. **לייב בטיקטוק עם הבת:** ממתינים שתבחר תחום ותחליט אם היא מופיעה מול המצלמה. אחר כך בונים גלריה של כ-200 תמונות מהמבצעים, היא בוחרת, והלייב נבנה מהבחירות שלה.
5. **Joom:** בדיקה ב-1.12, כולל נישת החיות.
5א. **PatPat — נפסלה (1.12):** ה-checkout שלה מציע 78 מדינות, בלי ישראל. Ash: בלי ישראל לא רוצים. לא לחבר; הבקשה ב-Admitad נשארת פתוחה ולא מטפלים בה. כלל: חנות חדשה רק אם שולחת ל-IL+ES+US (בדיקה: `/cart/<variant>:1` → אפשרויות `countryCode` ב-checkout).
5ב. **ChicMe:** לוודא שהשורה 'חדש ב-ChicMe' עלתה בשלוש השפות אחרי ההרצה של 1.12, ולעקוב אחרי ירידות מחיר אמיתיות.
6. **לייבים רק כש-Ash מבקש (27.11).** ה-cron `37 17` ב-Worker עדיין שולח dispatch, אבל `live.yml` מדלג עליו כי חסר `manual=true`. הפעלה ידנית: `gh api repos/ashbaruh/deals-system/actions/workflows/live.yml/dispatches -f ref=main -f 'inputs[lang]=en' -f 'inputs[target]=youtube|twitch' -F 'inputs[stream]=true' -F 'inputs[manual]=true'` (twitch משדר גם ל-Kick).
7. **`aggregateRating`:** כרגע `reviewCount` מקבל את מספר ההזמנות, שזה לא מספר ביקורות. לשקול להסיר את השדה כדי להימנע מנתונים מטעים.
8. **WAF:** לחסום python-requests, Keenabl, ElevenLabs ו-Reflect. עדיפות נמוכה.

---

## 8. איך מתחילים בשיחה חדשה

- `git clone` של הריפו ו-`gh auth`. הכלי `gh` כבר מחובר דרך הפרוקסי.
- **בנייה מקומית:** `python3 -c "from webgen.build import build; build()"`. אחר כך `git checkout -- public && git clean -fd public` לפני commit, כי ה-CI בונה בעצמו.
- **בנייה מחדש מרחוק:** `gh api repos/ashbaruh/deals-system/actions/workflows/run.yml/dispatches -f ref=main -f 'inputs[retranslate]=true'`
- **Chrome:** הדפדפן המחובר הוא ה-Chrome של Ash. Facebook, Admitad (store.admitad.com), Cloudflare, Bluesky, htmag, Amazon, Pinterest ו-Bing מחוברים בו.
- **דפי אלי:** קוראים בעזרת browser_batch (navigate ואז JS). iframes חסומים.
- **דשבורד חדר הפיקוד:** artifact `fadd4749-2485-4024-a526-9a630dc0c2b0`, הפרויקטים `projects/dealim` ו-`projects/htmag`.

- 27.11 (later): Talia's Closet grew to 45 items (+23: 9 coats, 7 sets/pants, 4 shoes, 3 accessories). GUIDE_GROUPS index ranges 22-31/31-38/38-42/42-45 — new items must be appended in group order. Excluded: sports-bra/yoga sets, backless items, short yoga suit, Juicy Lovers (brand knockoff), Bundle Deals.

## 28.11 Gmail audit (signups not followed up)
- Chollometro (joined 24.11 as Ash_Baruh): rules (chollometro.com/reglas, /normas) forbid affiliate/referral links and shortened links. Not usable for dealim/Admitad links. Do not post there.
- Search Console page indexing (28.11): 1.09K indexed, 2.36K not indexed. "Page with redirect" 950 = old .html deal URLs (site now uses extensionless + canonical) — expected, no action. "Crawled/Discovered - currently not indexed" ~1.2K = normal for a new site.
- Bluesky: posting works (155 posts, 5 followers). Email still unverified — Ash must sign in to bsky.app and verify (Chrome not signed in to Bluesky web).

- 28.11: Telegram daily cap lowered to 10 per channel (`max_posts_per_day`), and audio/event extras now count inside the cap (`_daily_left` in run.py/core.py). Measured before: 22–35 posts/day/channel.

## 28.11 — סיכום להמשך בשיחה חדשה
- **פרסום אוטומטי (מאומת 28.11):** טלגרם עד 10 פוסטים ביום לערוץ, כולל תוספות אודיו/אירועים (`max_posts_per_day: 10`, `_daily_left`). פוסטים רק 08:00–23:00 לפי שעון הקהל (he=ירושלים, es=מדריד, en=ניו יורק). Bluesky: עד 2 בסבב, רק מהאנגלית. לפני השינוי נמדדו 22–35 פוסטים ביום לערוץ ו-7–10 ב-Bluesky.
- **משימות מתוזמנות של Claude פעילות:** `trig_01Q4xkr3uV5Aa48Ypty2ByYp` רענון אודיופיל (כל 3 ימים, דורש MacBook דלוק), `trig_019BWAJzA5ywcZQ7RzJKXPnL` חדר הפיקוד (20:17 יומי). `trig_01FSnNa7fzrPVCCALA7TdyKq` (בדיקת Admitad 29.11) — כבוי לבקשת Ash.
- **לייב טליה 28.11:** יוטיוב עבד (YT_STREAM_KEY עודכן ע"י Ash ב-07:14). ב-`live.yml` יש `sleep 150` לפני ffmpeg — "No data" בדקות הראשונות זה תקין. כותרת/תיאור ביוטיוב לא מתעדכנים אוטומטית: יש לעדכן ב-Studio (תיאור לטליה נבנה מ-`data/live_links_t.json`, קישורים dealim.net/t/N).
- **פייסבוק (סרטון טוויטי EN):** הועלה כקובץ (`promo/tweety_en_fb.mp4`) ל-Black Friday deals (675773572864856) ול-Krazy Deals (krazydealsandsteals) — שניהם ממתינים לאישור. גם ממתינים: Black Friday Steals, finds01, Savvy Shopper. לכל פוסט שאושר להוסיף תגובה `https://dealim.net/en/?ref=fb_tweety`.
- **תעבורה:** 24 שעות עד 28.11 07:50 — 68 ביקורים (34 מפייסבוק, 25 ישיר, 5 אינסטגרם), עמודי טליה מובילים. 28.11 מחצות עד 07:50 — 3 ביקורים.
- **מה Ash מעדיף:** לבדוק ולאמת לפני שהוא מחליט; לא לקבוע בדיקות מתוזמנות בלי שביקש.

## HT Deals 30.11 (2) — coffee roundup
- t=405005: "דילים לחובבי קפה מאליאקספרס – 5 דילים עד 69% הנחה, החל מ-5.71$ כולל משלוח". Items: Nespresso drawer 1005006153605935, tamping station 1005012066217487, Basic 2 scale 1005012304390068, mini scale 1005012822124315, Dolce Gusto capsules 1005005505115269. Ends with dealim.net/he/niche/coffee?ref=htmag.
- Rejected (shipping ≈/> price): manual grinder 1005013478258500, forME2603 1005013055169132, retro espresso 1005013055057838. Not used: French press 1005013613957621, shot cups 1005012873278465, E61 portafilter 1005012845752283.

## Telegram he — the 29.11 jump (checked 30.11 in Channel Statistics)
- 67 followers (+55). Followers by source 29.11 (UTC): Search 47, URL 1, total 48. 30.11: 0. Earlier days 0–4 per day (URL).
- Subscriber list (aggregate only): 49/60 Hebrew names. CORRECTION: 33 accounts were last seen 29.11 between 16:53 and 17:07 (a 14-minute window) and not since; several share the same avatar photo. This is a fake-account farm, not real people. The 52 shares are probably the same farm.
- Our only actions on 29.11 were the htmag posts and the FB EN/ES campaign. TGIL/TeleNavo submissions were 30.11 06:15, after the jump, so they are not the cause. Post 29.11 10:01 (top 5 deals) got 51 views and 52 shares.
- Views per post on 30.11 are only 3–5 (vs ~50 on 29.11).

## 1.12 — סיכום להמשך בשיחה חדשה

- **Google Search Console:** התראת ה-noindex שולית (2 עמודים). הירידה באינדוקס (מ-1.09K ל-692) נבעה מעמודי דילים שנמחקו והחזירו 404. תוקן ב-commit 98e4e1d7: דילים שיוצאים מהארכיון נשמרים ב-`data/retired_<lang>.json` (עד 2000 לשפה) ומוצגים כ"מבצע הסתיים" עם קישור למחיר הנוכחי. הם לא נכנסים ל-sitemap.
- **חנויות ב-Admitad** (Ash ביקש רק חנויות ששולחות לכל שלושת השווקים):
  - ChicMe: אושרה וחוברה (commit 00118c45). **לא שולחת לישראל** (בקופה יש 21 מדינות, בלי ישראל; נבדק 1.12), ולכן מוצגת רק באתר הספרדי והאנגלי. 1,540 מוצרים, מחיר באירו, בלי מחיר קודם, לכן נשמרת להם היסטוריית מחירים כמו ב-Joom. עד 12 מוצרים בכל שפה בשורה "חדש ב-…".
  - PatPat: נפסלה — לא שולחת לישראל.
  - Geekbuying: נפסלה (1.12) — בבורר 'Shipping to' באתר אין ישראל (ספרד יש).
  - נפסלו: Miravia (שולחת רק בתוך ספרד), Vevor (לפי Admitad רק ספרד וארה"ב), DHgate (1.6 ב-Trustpilot).
  - ברזרבה: Geekbuying.
  - Banggood ו-iHerb דחו בעבר.
- **תזמון:** 4 הרצות ביום (ראה סעיף 2). קוד ה-Worker ב-`cloudflare/scheduler-worker.js` מציג בהערות cron ישן של 10 הרצות, אבל ה-cron הפעיל ב-Cloudflare הוא `5 7,12,17,22`.

## 3.12 — סבב קידום
- X (@BaruhAsh): פוסט ES (Redragon M656, status 2128371497312166245) ופוסט EN (AK820). ה-EN עלה פעמיים (2128371810840219854, 2128372369433477536) — למחוק אחד באישור Ash. הפרסום ב-X מתעכב; לבדוק בפרופיל לפני ניסיון חוזר.
- TeleSeeker: ערוצי ES ו-EN הוגשו ("Submission received").
- פייסבוק: aexpresscouponpromocodedeals, פוסט 1667805888360260 + תגובה עם קישור ref=fb.
- אתר: תיבת הצטרפות לטלגרם מתחת למחיר בעמוד דיל (tg_cta ב-webgen/build.py).
- **בעיה פתוחה:** ב-data/deals_*.json כ-99% מהדילים באלי עם הנחה מחושבת מול המחיר המחוק (bootstrap ב-engine/core.py), לא מול חציון 30 יום, בעוד האתר טוען "נבדק מול 30 יום". לא לפרסם את הטענה עד תיקון.
- ChatGPT (3.12) המליץ: X, מדריכי YouTube, כרטיסי השוואה; Quora אוסרת קישורי שותפים.

## 4.12 — קידום: מצב והמשך (Claude)

### בוצע עד עכשיו (3–4.12)
| ערוץ | פעולה | מצב / צפיות ב-4.12 |
|---|---|---|
| TikTok (דילים לאלי אקספרס) | "Adivina el precio" (3.12 08:38), "Guess the price" (3.12 22:00) | 114 (לייק 1) / 79 |
| YouTube Shorts | https://youtube.com/shorts/iaYz6Jr6M2o , https://youtube.com/shorts/rtAvj1HUVr4 | 10 / 19 |
| Pinterest | פין וידאו ES, לוח "Ofertas AliExpress – chollos reales", ref=pin | לא נבדק 4.12 |
| X @BaruhAsh | פוסטים ES/EN + תמונת ניחוש | 2–4 |
| Facebook | פוסט בקבוצה aexpresscouponpromocodedeals | לא נבדק 4.12 |
| TeleSeeker | הגשת ערוצי ES/EN | לא נבדק |
| מייל (החלפת אזכורים) 3.12 | hola@buscazon.es, cvarcas6@gmail.com, canaldechollos@outlook.es | אין תשובה, לא נמצאה החזרה |
| TikTok DM 3.12 | @cosasdealiexpresss, @tecnochollo1 | אין תשובה. @chollosaliexpress: השליחה נכשלה (t.me/chollosadmin) |

מנויי טלגרם: HE 67, ES 3, EN 5 (היה 6).

### סדרת "¿Cuál elegirías?" — מתוזמנת בטיקטוק (4–8.12, 20:00; אומת ב-TikTok Studio)
5 סרטונים ES, 15.5 שנ', 3 מוצרים, בלי מחירים. סקריפט: `tools/promo/which_would_you_pick.py` (תמונות מהיסטוריית git של public/pins, אין צורך בדומיינים חיצוניים; דורש PIL + ffmpeg; בשכפול רדוד ייתכן שחלק מהפינים חסרים).
תאריכי תזמון 20:00 ישראל: 4.12 גיימינג, 5.12 רכב, 6.12 מטבח, 7.12 חיות, 8.12 שולחן.
כיתוב: `¿Cuál elegirías: A, B o C? 👇 [נושא]. Más ofertas en dealim.net/es #publi #aliexpress #chollos`
לא נבדק שכל 15 המוצרים עדיין במבצע.

### עדכון 4.12 צהריים — "תעשה הכל" (אומת ברשימות של כל פלטפורמה)
| ערוץ | מה תוזמן | זמן (ישראל) |
|---|---|---|
| YouTube Shorts ES (5) | גיימינג, רכב, מטבח, חיות, שולחן | 5–9.12 19:00 |
| YouTube Shorts EN (5) | אותו סדר | 4–8.12 23:00 |
| TikTok ES (5) | אותו סדר | 4–8.12 20:00 |
| TikTok EN (5) | אותו סדר | 4–8.12 23:00 |
| Pinterest ES (5 פיני וידאו, ref=pin) | גיימינג פורסם 4.12; שאר 4 מתוזמנים | 5–8.12 12:00 |

מקור EN: `tools/promo/which_would_you_pick_en.py`.
ממתין ל-Ash: ריל אינסטגרם (סרטון החיות) וסרטון "Tweety בוחר".
מעקב צפיות: 5.12 10:17 (משימה מתוזמנת), 9.12 סיכום ראשון.

4.12 אחה״צ: 2 סרטונים ארוכים עם קישורים — ES https://youtu.be/BNY7DDA9RhM , EN https://youtu.be/t0CcCCA8wLs . כל 10 ה-Shorts מקושרים אליהם (Related video). 4 הפינים המתוזמנים מפנים לעמודי car/coffee/pets/home (?ref=pin). בהעלאה ליוטיוב ברירת המחדל היא 'made for kids' — לשנות בכל העלאה. לחיצות קישורים בעמוד הצפייה לא נבדקה.

### להמשך
1. לעקוב אחרי צפיות 5 הסרטונים (מ-9.12 כל הסדרה באוויר).
2. 5.12 10:17 משימה מתוזמנת לבדיקת תוצאות (לא כוללת הודעות טיקטוק).
3. לפי Ash (4.12): בינתיים בלי פניות נוספות (כולל @cholloshopexpress ו-HWzone).
4. Ash: העלאת ריל באינסטגרם ידנית.
5. פתוח: חישוב ההנחות (רובן מול מחיר מחוק, לא 30 יום) — engine/core.py.

### כללים
לא מקלידים סיסמאות, לא פותרים CAPTCHA, אינסטגרם — רק קובץ + כיתוב, בלי עומס על htmag מעבר לשוטף, לינקים והודעה בתוך כל סרטון.

## 4.12 ערב — 5 תיקוני המרה (Claude, commit 5dd2ec5, ריצת retranslate 47371340169 הצליחה)
- ניסוח ההנחות תוקן בקוד: מול מחיר החנות, או מול היסטוריה כשיש מספיק נתונים (אתר, בוט, Bluesky, פינים, וידאו, כותרות אירועים).
- בכותרת האתר כפתור ראשי אחד (Telegram); קישור בוט ההתראות עבר לתחתית.
- תיבת "Join the channel" אחרי הדיל ה-8 ברשימות.
- כותרת תועלת לעמוד האודיו בשלוש השפות (h1/title/description).
- נבדק: האתר החי /en/niche/audio.
- 18:12–18:17, באישור Ash: עודכנו תיאורי 3 הערוצים ופורסם והוצמד פוסט חדש בכל אחד (ref=tg_pin).
- תווית הדילים בטלגרם וב-Bluesky: 'מול היסטוריית המחיר' במקום '30 יום'.
- פתוח: פוסטי פתיחה ישנים עדיין מוצמדים (ב-EN, מ-9.11 ו-13.11, עם טענות היסטוריה); שמות הערוצים HE/ES ושם האתר HE כוללים 'מאומתים/Verificados'.
- נראתה בטלגרם הודעת Dilim Deals Bot (06:02): 'en: crashed' ב-post_deal. לא נבדק.

### 4.12 18:30 (באישור Ash)
- כותרת האתר בעברית: 'מבצעים וקופונים | דילים מאלי אקספרס' (בריפו ובקובץ הבנוי; ריצה 47374564530 הצליחה).
- תקלת en: crashed (ריצה 47252439201, post_deal): פרסום שנדחה כבר לא מפיל את הריצה (commit 729b08cd, נבדק בבדיקה מקומית). טקסט השיתוף בלי 'הנחות שנבדקו'.
- הצמדות ישנות: HE — הוסרו, אומת. ES — בוטלו 2, לא אומת סופית. EN — Unpin All ואז הצמדה מחדש של הפוסט החדש; ההצמדה מחדש לא אומתה.
- לא בוצע: שינוי שמות הערוצים HE/ES — Telegram Web עבר למסך התחברות QR.

### 4.12 21:55 — הושלם (Telegram Web אחרי התחברות מחדש של Ash)
- שמות הערוצים: HE 'דילים מאלי אקספרס 🔥 מבצעים וקופונים' (אומת ב-t.me/s), ES 'Chollos AliExpress 🔥 Ofertas y Descuentos'.
- הצמדות: HE ו-EN — רק הפוסט החדש; ES — הפוסט החדש + '¿Es un chollo de verdad?'.
- פתוח: site_title בספרדית/תצוגה מקדימה ישנה בטלגרם; סיבת הדחייה המקורית ב-post_deal לא זוהתה.

### 5.12 — קריסמס: בחירת Ash מאליאקספרס
- נוספו 17 מוצרים ל-niche christmas ב-he/es/en (מחירים מעמוד הפריט, ILS/3.7). אומת בעמודים החיים.
- 'reborn' נוסף ל-exclude_keywords; הבובות הוסרו. min_price_usd_christmas=0.7 (engine/run.py _still_valid).
- לא נוספו: בלי מחיר קודם 1005006105854379, 1005009831647027, 1005008692024437, 1005013466124642; חלשים/לא מתאימים 1005010207282813, 1005013596789932, 1005013575039751, 1005013539635174, 1005012029547733.

### 5.12 ~12:00 — הגדלת קריסמס (לבקשת Ash)
- רשימת הקטגוריה עד 300 (list_max_christmas), site_extra 150, ARCHIVE_MAX 900. ריצת only_niche=christmas (47501824125) הצליחה: he 197, es 197, en 198.
- פתוח: כ-59 פריטים בכל שפה נכנסו בגלל 'Christmas gift' בכותרת או שהם אבני בנייה; ממתין להחלטת Ash.
- תוקן: מוצר אלי בלי מחיר קודם הציג תגית 'Joom'.
- Ash: האתר נבנה לפי רצונותיו; כשהוא רוצה נישה גדולה יותר מוצאים פתרון. בקרוב כנראה קטגוריה מצחיקה.
