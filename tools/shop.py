"""Builds shop.html and shop-en.html from BOOKS, reusing the header, footer and styles of index.html / en.html.
Add a book: put its photo in img/, add an entry to BOOKS, run `python3 tools/shop.py`.
price: number in shekels, or None while unknown. last=True shows a "last copies" label. img: (file, width, height), or None. more: inside pages, (file, width, height, Hebrew alt, English alt)."""
import re, pathlib, sys, json, html
LAYOUT = 'shelf'   # 'grid' = wall of covers, 'shelf' = covers standing on blue shelves
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://bneidavid.avihaydigital.com/'
BOOKS = [
    dict(id='tzinorot', price=200, img=('book-esther.webp', 815, 1490),
         more=[('book-esther-1.webp', 933, 1400, 'הפתיחה: ויהי בימי אחשורוש, מעל ארמון של צינורות', 'The opening page, above a palace of pipes'),
               ('book-esther-2.webp', 790, 978, 'עמוד עם פסוקי המגילה ושני ציורי ארמונות', 'A page of verses with two palace paintings'),
               ('book-esther-3.webp', 1077, 1400, 'כפולת עמודים עם כתב המגילה וציורים בתחתית', 'A spread of the scroll text with paintings below'),
               ('book-esther-4.webp', 1240, 1230, 'כפולת ציורים על עמודים מלאים', 'A spread of full-page paintings')],
         he=('מגילת הצינורות', 'ספר מגילת אסתר עם ציורים של אברהם גיא', 'הוצאת הַמֶּעֵבֵר'),
         en=('The Scroll of Pipes', 'The Book of Esther with paintings by Avraham Guy (Megillat HaTzinorot)', 'HaMe’ever Publishing')),
    dict(id='bereshit', price=200, img=('book-bereshit.webp', 1153, 1500),
         more=[('book-bereshit-1.webp', 1017, 1400, 'בני ציה יושבים ליד אגם, בין עצים מפותלים', 'People of Tziah by a lake, among twisted trees'),
               ('book-bereshit-2.webp', 1000, 1400, 'חומות וכיפות של ירושלים, ודמות קטנה מאירה למרגלותיהן', 'The walls and domes of Jerusalem, with a small glowing figure below'),
               ('book-bereshit-3.webp', 1006, 1400, 'עמוד קומיקס: שלמה המלך ובניהו בן יהוידע', 'A comic page: King Solomon and Benayahu ben Yehoyada'),
               ('book-bereshit-4.webp', 983, 1400, 'עמוד קומיקס: רבי יוסי, דמות שראשה נורה מאירה', 'A comic page: Rabbi Yosi, a figure with a light bulb for a head'),
               ('book-bereshit-5.webp', 1062, 1400, 'שלוש דמויות שראשיהן אור, על מדרגות אדמה', 'Three figures with heads of light, on steps of earth'),
               ('book-bereshit-6.webp', 855, 1400, 'סיפור קין, שגורש מאדמה אל ארץ', 'The story of Cain, banished from Adamah to Eretz'),
               ('book-bereshit-7.webp', 1005, 1400, 'דמויות סביב מדורה, אחת מהן מנגנת', 'Figures around a bonfire, one of them playing music'),
               ('book-bereshit-8.webp', 1026, 1400, 'תושבי ארקא, צאצאי קין, בעלי שני ראשים', 'The people of Arka, two-headed descendants of Cain')],
         he=('מעשה בראשית', 'נובלה גרפית של אברהם גיא: חמישה סיפורים מספר הזוהר', 'יצא לאור בשנת 2006, ללא שום שימוש בבינה מלאכותית'),
         en=('Ma’aseh Bereshit', 'The Work of Creation: a graphic novella by Avraham Guy, with five stories from the Zohar', 'First published in 2006, with no use of AI'),
         desc=dict(he='סיפור על גירוש אדם הראשון מגן עדן ועל המציאות של שבע הארצות, בהמון טכניקות של יצירה, ובהן אקריליק וקולאז׳.</p><p class="desc">מארצות הנמוכות יותר מגיהנם ועד הרקיע השביעי. טביעתו של חכם קדמון באוקיינוס, מפגשים מן הסוג השלישי שערכו חכמי המשנה, הגות פילוסופית על אחדות היקום, ניסויים מדעיים של שלמה המלך ויחסיו עם שדים: כל אלה מצטרפים לאפוס רחב יריעה השולח אותנו לעולמות ותודעות רחוקים, כפי שהם מתוארים בספרות הקבלית. הספר נכתב בשפת הקומיקס והנובלה הגראפית העכשווים, ומשלב טכניקות רבות ומגוונות כגון ציור, פיסול, קולאז׳ וגרפיקת מחשב.',
                   en='A story of Adam’s expulsion from the Garden of Eden and the reality of the seven lands, made with many techniques, acrylics and collage among them.</p><p class="desc">From lands lower than Gehinnom up to the seventh heaven. An ancient sage drowning in the ocean, close encounters of the third kind held by the sages of the Mishnah, philosophical thought on the unity of the universe, King Solomon’s scientific experiments and his dealings with demons: all join in a sweeping epic that sends us to distant worlds and states of mind, as described in Kabbalistic literature. Told in the language of contemporary comics and the graphic novella, it combines painting, sculpture, collage and computer graphics.')),
    dict(id='yetzurim', price=100, img=('book-yetzurim.webp', 1076, 1500),
         more=[('book-yetzurim-1.webp', 1026, 1400, 'מפה מצוירת של שבע הארצות: תבל, ציה, נשיה, גיא, ארקא, אדמה וארץ', 'An illustrated map of the seven lands: Tevel, Tziah, Neshiyah, Gei, Arka, Adamah and Eretz'),
               ('book-yetzurim-2.webp', 972, 1400, 'הפיל האדמתי, מארץ אדמה', 'The Adamah elephant, from the land of Adamah'),
               ('book-yetzurim-3.webp', 987, 1400, 'זבוב המים, מארץ ארקא', 'The water fly, from the land of Arka'),
               ('book-yetzurim-4.webp', 976, 1400, 'עצטלמוג, ממדבריות ארץ ציה', 'The Atztalmug, from the deserts of Tziah')],
         he=('יצורי שבע ארצות', 'ספר המשך ל״מעשה בראשית״: מבט על היצורים של שבע הארצות', 'כתב וצייר: אברהם גיא'),
         en=('Creatures of the Seven Lands', 'The sequel to Ma’aseh Bereshit: a look at the creatures of the seven lands', 'Written and drawn by Avraham Guy'),
         desc=dict(he='״חוזר גיא אל הארצות המסתוריות והמקסימות האלו וחושף לפני הקורא פרטים חדשים ומדהימים עליהם שהם פרי דמיונו היצירתי והופך אותן לחיות ולמרשימות לא פחות מהעולם שבו חי הקורא. הוא מתאר את החיות המאכלסות את העולמות האלו חיות כמו ׳המרבראש׳, ׳הפרפר הארקאי׳, ׳חתולי גיא׳, ׳שבלולי נשיה׳, ׳הפיל האדמתי׳, ׳יצורי ארץ ציה׳, ורבים אחרים מוזרים ומקסימים.</p><p class="desc">אברהם גיא אינו רק ׳צייר׳, הוא נוסע לעולמות רחוקים ובספר זה יוצר גיא מעין אנציקלופדיה – לקסיקון – ספר מסע בעולמות האחרים המתוארים במקורותינו שהיא בגדר יחידה במינה בספרות הישראלית העכשווית ומשאירה את הקורא מוקסם ונרגש.״</p><p class="desc"><b>אלי אשד, מתוך גב הספר</b>',
                   en='“Guy returns to these mysterious, enchanting lands and reveals new and astonishing details about them, the fruit of his creative imagination, making them as alive and impressive as the reader’s own world. He describes the animals that inhabit these worlds, such as the ‘Marbarosh’, the ‘Arka butterfly’, the ‘cats of Gei’, the ‘snails of Neshiyah’, the ‘Adamah elephant’, the ‘creatures of Tziah’ and many others, strange and charming.</p><p class="desc">Avraham Guy is not only a ‘painter’. He is a traveler to distant worlds, and in this book he creates a kind of encyclopedia, a lexicon, a travel book of the other worlds described in our sources, one of a kind in contemporary Israeli literature, that leaves the reader enchanted and moved.”</p><p class="desc"><b>Eli Eshed, from the back cover (translated)</b>')),
    dict(id='metzoraim', price=150, img=('book-metzoraim.webp', 1057, 1500),
         more=[('book-metzoraim-1.webp', 900, 1290, 'פתיחת הסיפור: רבי יצחק היה הולך לגינת ביתן של אביו', 'The story opens: Rabbi Yitzchak was walking to his father’s estate'),
               ('book-metzoraim-2.webp', 900, 1290, 'רבי יצחק רואה אדם שסר לצד הדרך לנוח', 'Rabbi Yitzchak sees a man who has turned aside to rest'),
               ('book-metzoraim-3.webp', 946, 1400, 'דמויות בגלימות נשענות על מקלות, וכתב יד אדום', 'Robed figures leaning on staffs, with red handwriting'),
               ('book-metzoraim-4.webp', 957, 1400, 'דמויות בברדסים, סימנים אדומים וכתב יד', 'Hooded figures, red signs and handwriting'),
               ('book-metzoraim-5.webp', 969, 1400, 'גרגרת, שד מארץ גיא', 'Gargeret, a demon from the land of Gei'),
               ('book-metzoraim-6.webp', 946, 1400, 'צללית של יצור מתחת לכתב יד אדום', 'The shadow of a creature below red handwriting'),
               ('book-metzoraim-7.webp', 992, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה המצורעים', 'מעשה המצורעים מעיר סרוניא: נובלה גרפית, מעשה מופלא מספר הזוהר', 'הוצאת הַמֶּעֵבֵר'),
         en=('The Tale of the Lepers', 'The lepers from the city of Sarunia: a graphic novella, a wondrous tale from the Zohar (Ma’aseh HaMetzoraim)', 'HaMe’ever Publishing'),
         desc=dict(he='״רבי יצחק היה הולך לגינת ביתן של אביו. ראה אדם אחד שסר לצד הדרך לנוח מעט במשא הקשור על כתפיו.״ כך נפתח הסיפור, על פי זוהר תזריע, דף נ״א.</p><p class="desc">הספר הוא חלק מסדרת חוברות קומיקס של הוצאת הַמֶּעֵבֵר ״לכל מה שהוא מוזר מפחיד מעל הטבע המתוארים במקורותינו״.',
                   en='“Rabbi Yitzchak was walking to his father’s estate. He saw a man who had turned aside from the road to rest a little with the load tied to his shoulders.” So the story opens, following Zohar Tazria, page 51.</p><p class="desc">The book is part of a comic book series from HaMe’ever Publishing, for everything strange, frightening and supernatural described in our sources.')),
    dict(id='talsam', price=150, img=('book-talsam.webp', 1057, 1500),
         more=[('book-talsam-1.webp', 968, 1400, 'עמוד השער: טאלסאם, ספר החזיונות', 'The title page: Talsam, the Book of Visions'),
               ('book-talsam-2.webp', 910, 1350, 'פתיחת החלום: חלמתי חלום גדול ושכחתיו', 'The dream begins: “I dreamed a great dream and forgot it”'),
               ('book-talsam-3.webp', 910, 1350, 'רבי חיים ויטל, עיניו עצומות', 'Rabbi Chaim Vital, his eyes closed'),
               ('book-talsam-4.webp', 930, 1350, 'רבי חיים ויטל ובנו שמואל יושבים על שפת הים', 'Rabbi Chaim Vital and his son Shmuel sitting by the sea'),
               ('book-talsam-5.webp', 930, 1350, 'ההר הגבוה וכותל האבנים על שפת הים', 'The high mountain and the stone wall by the sea'),
               ('book-talsam-6.webp', 920, 1400, 'הקרב עם המפלצת', 'The battle with the monster'),
               ('book-talsam-7.webp', 920, 1400, 'המפלצות באות לעזור זו לזו', 'The monsters come to help one another'),
               ('book-talsam-8.webp', 992, 1400, 'גב הספר', 'The back cover')],
         he=('טאלסאם', 'נובלה גרפית של אברהם גיא, מבוססת על אחד החזיונות שראה רבי חיים ויטל זצ״ל בספרו ״ספר החזיונות״', 'הוצאת הַמֶּעֵבֵר'),
         en=('Talsam', 'A graphic novella by Avraham Guy, based on one of the visions Rabbi Chaim Vital recorded in his Book of Visions (Sefer HaChezyonot)', 'HaMe’ever Publishing'),
         desc=dict(he='חלום בלהות שחלם רבי חיים ויטל על אבן אחת שנהפכה למפלצת מצמררת שבאה להילחם איתו...</p><p class="desc">חלום זה משקף את מלחמות הס״מ וגונדא (פמליה) דיליה (שלו) יחד עם כוח הקדושה, שכל אחד מנסה להכניע את שכנגדו, וכמה חלומות מסוג זה מצויים בספר ״החזיונות״ של רבי חיים ויטל זצ״ל.</p><p class="desc">חזיון הטאלסאם נמצא בספר החזיונות, דף קס״ז, אות מ״ד.',
                   en='A nightmare dreamed by Rabbi Chaim Vital, about a stone that turned into a chilling monster and came to fight him...</p><p class="desc">The dream reflects the wars of Samael and his host with the power of holiness, each trying to subdue the other. Several dreams of this kind appear in Rabbi Chaim Vital’s Book of Visions.</p><p class="desc">The vision of the Talsam is found in the Book of Visions, page 167, section 44.')),
    dict(id='arka', price=150, img=('book-arka.webp', 1056, 1500),
         more=[('book-arka-1.webp', 953, 1400, 'האיש מתעורר בארץ ארקא, מוקף בדמויות שקוראות לו אבא', 'The man wakes in the land of Arka, surrounded by figures who call him father'),
               ('book-arka-2.webp', 944, 1400, 'האיש נמלט אל ההר', 'The man flees to the mountain'),
               ('book-arka-3.webp', 908, 1400, 'עמוד קומיקס: הגעת לארץ ארקא', 'A comic page: “You have reached the land of Arka”'),
               ('book-arka-4.webp', 1150, 1100, 'עמוד מתוך החוברת: סדרת חוברות קומיקס של הוצאת הַמֶּעֵבֵר', 'A page from the book: the HaMe’ever comic book series'),
               ('book-arka-5.webp', 981, 1400, 'גב החוברת', 'The back cover')],
         he=('הנפילה לארץ ארקא', 'מעשיות משבע ארצות: חוברת קומיקס של אברהם גיא', 'הוצאת הַמֶּעֵבֵר, 2022'),
         en=('The Fall to the Land of Arka', 'Tales from the Seven Lands: a comic book by Avraham Guy', 'HaMe’ever Publishing, 2022'),
         desc=dict(he='מעשה באדם שנפל לארץ ארקא ועובר שם הרפתקה.</p><p class="desc"><b>ספר בהמשכים, חלק ראשון.</b> חכו לחלק השני, עובדים עליו עכשיו.</p><p class="desc">״הַמֶּעֵבֵר היא הוצאה לאור של קומיקס, שאוב כל כולו מעולם המדרשים, התלמוד וספר הזוהר.״',
                   en='The story of a man who fell to the land of Arka, and the adventure he goes through there.</p><p class="desc"><b>A continuing story, part one.</b> Part two is in the works.</p><p class="desc">“HaMe’ever is a publisher of comics drawn entirely from the world of the Midrash, the Talmud and the Zohar.”')),
    dict(id='raba', price=100, img=('book-raba.webp', 1048, 1500),
         more=[('book-raba-1.webp', 912, 1400, 'רבה בר בר חנה רואה צפרדע גדולה כמו כרך של שישים בתים', 'Rabbah bar bar Hana sees a frog as big as a town of sixty houses'),
               ('book-raba-2.webp', 965, 1400, 'הצפרדע הענקית בתוך העיר', 'The giant frog in the city'),
               ('book-raba-3.webp', 941, 1400, 'התנין והצפרדע', 'The crocodile and the frog'),
               ('book-raba-4.webp', 884, 1400, 'בא תנין ובלע לאותו צפרדע', 'A crocodile came and swallowed the frog'),
               ('book-raba-5.webp', 951, 1400, 'אסטרונאוט עם ציצית בחלל, ודברי רב פפא בר שמואל', 'An astronaut wearing tzitzit in space, with the words of Rav Pappa bar Shmuel'),
               ('book-raba-6.webp', 996, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה מרבה בר בר חנה', 'אגדות חז״ל בקומיקס של אברהם גיא', 'הוצאת הַמֶּעֵבֵר'),
         en=('The Tale of Rabbah bar bar Hana', 'Legends of the Sages in a comic book by Avraham Guy', 'HaMe’ever Publishing'),
         desc=dict(he='אגדות מופלאות משנים קדמוניות.</p><p class="desc">״שלא כשאר האגדות הרבות הקדמוניות שונים הם אגדות של רבה בר בר חנה במוזרותם, ועל כן הציתו את סקרנותם של רבים וגם מבין אומות העולם.״</p><p class="desc"><b>מתוך גב הספר</b>',
                   en='Wondrous legends from ancient times.</p><p class="desc">“Unlike the many other ancient legends, those of Rabbah bar bar Hana stand apart in their strangeness, and so they have sparked the curiosity of many, among the nations of the world as well.”</p><p class="desc"><b>From the back cover (translated)</b>')),
    dict(id='rashbi', price=150, img=('book-rashbi.webp', 1182, 1500),
         more=[('book-rashbi-1.webp', 880, 1130, 'פתיחת הסיפור: גדולי ישראל יושבים ודנים בימי השלטון הרומי', 'The story opens: the sages in discussion under Roman rule'),
               ('book-rashbi-2.webp', 900, 1130, 'רשב״י מעז לומר את דעתו על הרומאים', 'Rashbi dares to speak his mind about the Romans'),
               ('book-rashbi-3.webp', 1108, 1400, 'רשב״י מזדעזע: איך עוזבים את התורה הנצחית?', 'Rashbi is shaken: how can they leave the eternal Torah?'),
               ('book-rashbi-4.webp', 1088, 1400, 'רשב״י מדבר אל המלאך', 'Rashbi speaks to the angel'),
               ('book-rashbi-5.webp', 930, 1230, 'אליהו הנביא יורד אל פתח המערה', 'Elijah the Prophet comes down to the mouth of the cave'),
               ('book-rashbi-6.webp', 930, 1220, 'רבי פנחס יוצא לחפש את רשב״י וחוצה את הכינרת', 'Rabbi Pinchas sets out to find Rashbi and crosses the Kinneret'),
               ('book-rashbi-7.webp', 930, 1180, 'לימוד בספר, עם דברי הזוהר על אילן החיים', 'Studying a book, with words of the Zohar on the Tree of Life'),
               ('book-rashbi-8.webp', 1127, 1400, 'גב הספר', 'The back cover')],
         he=('מעשה מרבי שמעון במערה', 'נובלה גרפית של אברהם גיא על רבי שמעון בר יוחאי', 'הוצאת הַמֶּעֵבֵר'),
         en=('The Tale of Rabbi Shimon in the Cave', 'A graphic novella by Avraham Guy about Rabbi Shimon bar Yochai', 'HaMe’ever Publishing'),
         desc=dict(he='סיפורו של רבי שמעון בר יוחאי במערה, שמורכב מכמה סיפורים יחד, מספר הזוהר ומהתלמוד.</p><p class="desc">״נובלה גראפית על ימיו של התנא רבי שמעון בר יוחאי זיע״א במערה, במחבואו מהשלטונות הרומיים. הסיפור התלמודי מסתעף לכיוונים בלתי צפויים, ומתוך העלילה אנו מציצים אל מחוזות המיסתורין של היהדות, בערש היוולדו של ספר הזוהר.״</p><p class="desc"><b>מתוך גב הספר</b>',
                   en='The story of Rabbi Shimon bar Yochai in the cave, woven from several stories in the Zohar and the Talmud.</p><p class="desc">“A graphic novella about the days of the sage Rabbi Shimon bar Yochai in the cave, in hiding from the Roman authorities. The Talmudic story branches in unexpected directions, and through the plot we glimpse the mystical realms of Judaism, at the cradle of the Zohar.”</p><p class="desc"><b>From the back cover (translated)</b>')),
    dict(id='mazik', price=100, img=('book-mazik.webp', 1057, 1500),
         more=[('book-mazik-1.webp', 980, 1000, 'עמוד השער: מעשה המזיק ששכן בבית מדרשו של אביי', 'The title page'),
               ('book-mazik-2.webp', 950, 1360, 'דמות עם ספר בבית המדרש, וקטע משער שבירת הכלים', 'A figure with a book in the study hall, with a passage from the Gate of the Breaking of the Vessels'),
               ('book-mazik-3.webp', 900, 1280, 'פתיחת הסיפור: נס שקרה לרב אחא בר יעקב', 'The story opens: a miracle that happened to Rav Acha bar Yaakov'),
               ('book-mazik-4.webp', 910, 1290, 'דמות בגלימה הולכת ברחוב העיר', 'A cloaked figure walking down a city street'),
               ('book-mazik-5.webp', 987, 1400, 'המזיק בעל שבע הגולגולות', 'The demon with seven skulls'),
               ('book-mazik-6.webp', 983, 1400, 'רב אחא מתפלל, וראשי המזיק נופלים', 'Rav Acha prays, and the demon’s heads fall')],
         he=('מעשה המזיק ששכן בבית מדרשו של אביי', 'חוברת מצוירת על פי מסכת קידושין, דף כ״ט ע״ב', 'כתב וצייר: אברהם גיא · הוצאת הַמֶּעֵבֵר, 2024'),
         en=('The Demon in Abaye’s Study Hall', 'An illustrated book based on the Talmud, tractate Kiddushin 29b', 'Written and drawn by Avraham Guy · HaMe’ever Publishing, 2024'),
         desc=dict(he='סיפור תלמודי על מלחמתו של אחד החכמים עם שד בעל שבעה ראשים.</p><p class="desc">״מסופר על נס שקרה לו לרב אחא בר יעקב כששלח את בנו רב יעקב ללמוד אצל חכם אביי. לאחר שהבן לא סיפק את רצון אביו הלך רב אחא ללמוד במקומו.״</p><p class="desc"><b>מתוך פתיחת הסיפור</b>',
                   en='A Talmudic story of one sage’s battle with a seven-headed demon.</p><p class="desc">“It is told of a miracle that happened to Rav Acha bar Yaakov when he sent his son, Rav Yaakov, to study with the sage Abaye. When the son did not satisfy his father, Rav Acha went to study in his place.”</p><p class="desc"><b>From the opening of the story (translated)</b>')),
    dict(id='tzelem', price=200, last=True, img=('book-tzelem.webp', 1039, 1500),
         more=[('book-tzelem-1.webp', 960, 1400, 'עמוד השער: ספר הצלם', 'The title page: The Book of the Tzelem'),
               ('book-tzelem-2.webp', 933, 1400, 'אנשים מרובעים ואופניים עם גלגלים מרובעים', 'Square people, and bicycles with square wheels'),
               ('book-tzelem-3.webp', 949, 1400, 'דמות מרובעת, ובבועה: היא צהובה ועגולה', 'A square figure, and a speech bubble: “It is yellow and round”'),
               ('book-tzelem-4.webp', 936, 1400, 'רוכב אופנוע עם גלגלים מרובעים בעיר', 'A motorcyclist on square wheels in the city'),
               ('book-tzelem-5.webp', 930, 1370, 'ילדים ברחוב, וילד בפתח כיתה א׳', 'Children in the street, and a child at the door of first grade'),
               ('book-tzelem-6.webp', 948, 1400, 'דמות יושבת וקוראת', 'A figure sitting and reading'),
               ('book-tzelem-7.webp', 933, 1400, 'דמות רכונה בחדר אפל', 'A figure bent over in a dark room'),
               ('book-tzelem-8.webp', 927, 1400, 'קשת של קווים ישרים בשחור־לבן', 'A rainbow of straight lines in black and white')],
         he=('הצֶּלֶם', 'נובלה גרפית יהודית של אברהם גיא, כמעט ללא מילים', ''),
         en=('HaTzelem', 'The Image: a Jewish graphic novella by Avraham Guy, almost without words', ''),
         desc=dict(he='עולם מרובע בשחור־לבן, שבו אנשים מרובעים חיים לפי דת הנימוסים. דור אחרי דור הם מגדלים את ילדיהם על אותה טעות, שאין במציאות דבר מחוץ למרובע, עד שכולם משועבדים להיגיון של השכל האנושי.',
                   en='A square world in black and white, where square people live by the religion of manners. Generation after generation they raise their children on the same mistake, that nothing exists outside the square, until everyone is enslaved to the logic of the human mind.')),
    dict(id='tzelem-special', price=300, tag=dict(he='מהדורה מיוחדת', en='Special edition'), img=('book-tzelem-special.webp', 1025, 1500),
         more=[('book-tzelem-special-1.webp', 936, 1400, 'עמוד השער: הצלם, נובלה גראפית מאת אברהם גיא', 'The title page'),
               ('book-tzelem-special-2.webp', 912, 1400, 'תרנגול וחיה בעלת גוף מרובע', 'A rooster and an animal, built of flat planes'),
               ('book-tzelem-special-3.webp', 913, 1400, 'מגן דוד בשכבות צבע', 'A Star of David in layers of paint'),
               ('book-tzelem-special-4.webp', 919, 1400, 'עמוד טקסט: האריז״ל על עיגולים ויושר', 'A text page: the Arizal on circles and straightness')],
         he=('הצֶּלֶם, מהדורה מיוחדת', 'נובלה גרפית של אברהם גיא, עם ג׳קט בחיתוך לייזר ודפים ייחודיים', 'הוצאת אמנות לעם, 2005'),
         en=('HaTzelem, special edition', 'A graphic novella by Avraham Guy, with a laser-cut jacket and unique pages', 'Omanut La’am, 2005'),
         desc=dict(he='המהדורה המיוחדת של הנובלה הגרפית על העולם המרובע: ג׳קט עם חיתוך לייזר, ובפנים דפים ייחודיים שאינם במהדורה הרגילה.',
                   en='The special edition of the graphic novella about a square world: a laser-cut jacket, and unique pages inside that are not in the regular edition.')),
    dict(id='haggadah', price=100, img=('book-haggadah.webp', 1108, 1500),
         more=[('book-haggadah-1.webp', 982, 1400, 'קדש, סדר כוונת כוס א׳', 'Kadesh, with the intentions for the first cup'),
               ('book-haggadah-2.webp', 953, 1400, 'מגיד: הא לחמא עניא', 'Maggid: Ha Lachma Anya'),
               ('book-haggadah-3.webp', 900, 1360, 'עבדים היינו לפרעה במצרים', 'Avadim Hayinu: We were slaves to Pharaoh in Egypt'),
               ('book-haggadah-4.webp', 930, 1370, 'אנו ובנינו ובני בנינו', 'The continuation of Avadim Hayinu'),
               ('book-haggadah-5.webp', 931, 1400, 'ארבעת הבנים, כנגד ארבע הכוסות וארבעת העולמות', 'The Four Sons, set against the four cups and the four worlds'),
               ('book-haggadah-6.webp', 880, 1330, 'ברוך שומר הבטחתו לישראל', 'Baruch Shomer Havtachato'),
               ('book-haggadah-7.webp', 920, 1390, 'והיא שעמדה לאבותינו ולנו', 'Vehi She’amda')],
         he=('הגדה של פסח', 'מצוירת כולה בעיפרון על ידי אברהם גיא, עם פרשנות קבלית', 'הוצאת הַמֶּעֵבֵר'),
         en=('Passover Haggadah', 'Drawn entirely in pencil by Avraham Guy, with Kabbalistic commentary', 'HaMe’ever Publishing'),
         desc=dict(he='הפרשנות מפי המקובל רבי יעקב קאפיל ליפשיץ ז״ל ממעזיריטש, מחבר הספר ״שערי גן עדן״.',
                   en='The commentary is by the Kabbalist Rabbi Yaakov Koppel Lifshitz of Mezeritch, author of Sha’arei Gan Eden (The Gates of the Garden of Eden).')),
]
TXT = {
 'he': dict(src='index.html', out='shop.html', other='shop-en.html', title='הוצאת המעבר | נובלות גרפיות | בני דוד פלורנטין', h='הוצאת הַמֶּעֵבֵר', kind='נובלות גרפיות',
    desc='הוצאת הַמֶּעֵבֵר: נובלות גרפיות וספרי קומיקס של אברהם גיא, עם סיפורים מהזוהר ומהתלמוד. הקטלוג המלא והמחירים, בית הכנסת בני דוד בפלורנטין.',
    buy='להזמנה בוואטסאפ', last='עותקים אחרונים', ask='המחיר יתווסף בקרוב', photo='תמונת הספר תתווסף כאן', inside='הצצה פנימה', about='על אברהם גיא', bio='עושר הביטוי של האמנות הפלסטית והקולנוע הן תבנית נוף מולדתו של אברהם גיא, בסביבת אמנים ביפו בה גדל ובלימודיו בבית ספר אבני. בגיל 22 פילס את דרכו אל היהדות וגילה עולם הפוך. עולם מילולי, מצומצם בויזואליות ועשיר בתכניו המופשטים. לדבריו, תיקון העולם על פי הקבלה הוא חיבור העליונים עם התחתונים. בשנים האחרונות הוא רואה אתגר לבטא את פנימיות התכנים אותם הוא לומד בכלים החיצוניים אותם ספג מינקותו. מרחב הפעולה של אברהם גיא הוא עולם הקומיקס האוונגארדי, המדע הבדיוני והנובלה הגראפית האפילה של שני העשורים האחרונים – אל תוכו הוא יוצק תוכן מפתיע.', zoom='הגדלה', close='סגירה', how='איך מזמינים?', back='לכל הספרים', prev='הספר הקודם', next='הספר הבא', all='כל הספרים', steps='לוחצים על ״להזמנה בוואטסאפ״ ליד הספר, ואנחנו חוזרים אליכם לתאם תשלום ומסירה.', cover='כריכת הספר'),
 'en': dict(src='en.html', out='shop-en.html', other='shop.html', title='HaMe’ever Publishing | Graphic novellas | Bnei David Florentin', h='HaMe’ever Publishing', kind='Graphic novellas',
    desc='HaMe’ever Publishing: graphic novellas and comic books by Avraham Guy, with stories from the Zohar and the Talmud. Full catalogue and prices, Bnei David synagogue, Florentin.',
    buy='Order on WhatsApp', last='Last copies', ask='Price coming soon', photo='Book photo goes here', inside='A look inside', about='About Avraham Guy', bio='The rich expression of visual art and cinema is Avraham Guy’s native landscape, from the artists’ surroundings in Jaffa where he grew up to his studies at the Avni school. At 22 he made his way to Judaism and discovered an opposite world: verbal, sparse in images and rich in abstract ideas. In his words, repairing the world according to Kabbalah means joining the upper with the lower. In recent years he has taken on the challenge of expressing the inner meaning of what he studies with the outward tools he absorbed since infancy. He works in the world of avant-garde comics, science fiction and the dark graphic novella of the last two decades, and pours surprising content into it.', zoom='Enlarge', close='Close', how='How do I order?', back='All books', prev='Previous book', next='Next book', all='All books', steps='Tap “Order on WhatsApp” next to the book and we’ll get back to you to arrange payment and delivery.', cover='Cover of'),
}
CSS = """<style>
#shop{padding-top:clamp(40px,5vw,72px)}
#shop .lead{margin-top:22px;font-size:1.375rem}
#shop h1{margin:0;font:900 clamp(3rem,8.4vw,7.25rem)/1.12 Dfus,Ruhl,serif}html[lang=en] #shop h1{font-size:clamp(2.75rem,7vw,6rem)}
#shop .kind{font:900 clamp(1.875rem,4vw,3.25rem)/1.1 Dfus,Ruhl,serif;color:var(--red);margin-top:12px}
.books{display:grid;gap:clamp(80px,9vw,130px);margin:64px 0 0;padding:0;list-style:none}
.book{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:36px clamp(32px,6vw,90px);align-items:center}
.book h2{font-size:clamp(2.5rem,5vw,4.25rem)}.book .sub{font-size:1.375rem;margin-top:14px}.book .pub{margin-top:4px}
.book .desc{margin-top:18px;max-width:40em}
.last{display:inline-block;margin-top:24px;background:var(--red);color:#fff;font:1.8125rem/1 Hand,cursive;padding:8px 18px 6px;transform:rotate(-2deg)}.last+.price{margin-top:14px}
html.hc .last{background:#FFE14D;color:#000!important}html.plain .last{font-family:Heebo,Arial,sans-serif;font-size:1.25rem}
.price{font:900 3.25rem/1 Dfus,Ruhl,serif;font-variant-numeric:lining-nums;margin:26px 0 24px}.price.soon{font-size:1.75rem;color:var(--red)}
.book .pic{width:fit-content;max-width:min(100%,380px);margin-inline:auto}
.book button{display:block;border:0;padding:0;background:none;cursor:zoom-in;width:100%}
.peek{margin-top:40px}.peek ul{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:12px 0 0;padding:0;list-style:none}.peek img{aspect-ratio:3/4;object-fit:cover;box-shadow:0 4px 12px rgba(18,33,63,.25);transition:transform .2s}.peek button:hover img{transform:translateY(-4px)}
#zoom{border:0;padding:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:#081022}
#zoom img{position:absolute;inset:16px 16px 84px;width:calc(100% - 32px);height:calc(100% - 100px);object-fit:contain}
#zoom button{position:absolute;bottom:16px;left:50%;transform:translateX(-50%);min-height:52px;padding:0 28px;border:2px solid #fff;border-radius:4px;background:none;color:#fff;font:700 1.125rem Heebo,Arial,sans-serif;cursor:pointer}#zoom button:hover{background:#fff;color:#0D1830}
/* כל הספרים / all books */
.cat{margin:44px 0 0;padding:0;list-style:none;display:grid}
.cat a{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);height:100%}.cat a:hover{color:var(--ink)}
.cat img{filter:drop-shadow(0 8px 12px rgba(18,33,63,.34));transition:transform .25s}
.cat .tag{position:absolute;background:var(--red);color:#fff;font:1.375rem/1 Hand,cursive;padding:6px 12px 4px;transform:rotate(-4deg);z-index:2}
.cat li{position:relative}
.pager{display:flex;justify-content:space-between;gap:14px;margin-top:64px;padding-top:26px;border-top:2px solid var(--ink)}
.js .book:not(.on){display:none}.js .books{gap:0}
html:not(.js) .pager,html:not(.js) .back{display:none}
.grid .cat{grid-template-columns:repeat(4,minmax(0,1fr));gap:52px 34px}
.grid .cat img{aspect-ratio:5/7;object-fit:contain;object-position:50% 100%}
.grid .cat a:hover img{transform:translateY(-8px) rotate(-1.2deg)}
.grid .cat b{font:900 1.625rem/1.12 Dfus,Ruhl,serif;margin-top:20px;text-wrap:balance}
.grid .cat i{font:900 1.875rem/1 Dfus,Ruhl,serif;font-variant-numeric:lining-nums;color:var(--red);margin-top:auto;padding-top:10px}
.grid .cat .tag{top:16px;inset-inline-start:-6px}
.grid:not(.one) :is(.books,.back,.pager){display:none}.grid.one :is(.cat,#shop h1,#shop .lead){display:none}
.grid.one .books{margin-top:44px}.grid.one #shop{padding-top:34px}
html:not(.js) .books{display:grid!important}
.shelf .cat{grid-template-columns:repeat(6,minmax(0,1fr));gap:0;padding-top:24px}
.shelf .cat li{padding:0 11px 106px}
.shelf .cat li::after{content:"";position:absolute;inset:auto 0 76px;height:30px;background:linear-gradient(#6CCBEE 0 9px,#2E93BF 9px);box-shadow:0 12px 14px -6px rgba(18,33,63,.35)}
.shelf .cat{overflow-x:clip}.shelf .cat li:last-child::after{inset-inline-end:-100vw}
.shelf .cat a{justify-content:flex-end}
.shelf .cat img{position:relative;z-index:1;width:auto;max-width:100%;max-height:250px;margin-inline:auto;transform-origin:50% 100%}
.shelf .cat a:hover img{transform:translateY(-12px)}.shelf .cat a[aria-current] img{transform:translateY(-20px) scale(1.07)}
.shelf .cat b{position:absolute;inset-inline:4px;top:calc(100% - 58px);text-align:center;font:700 1.0625rem/1.2 Heebo,Arial,sans-serif;text-wrap:balance}.shelf .cat a[aria-current] b{color:var(--red)}
.shelf .cat i{position:absolute;z-index:2;bottom:66px;left:50%;transform:translateX(-50%) rotate(-2deg);background:var(--sun);font:900 1.375rem/1 Dfus,Ruhl,serif;padding:7px 13px 6px;box-shadow:0 3px 6px rgba(18,33,63,.3)}
.shelf .cat a[aria-current] i{background:var(--red);color:#fff}
.shelf .cat .tag{bottom:120px;inset-inline-start:0}
.shelf .back{display:none}.shelf .books{margin-top:44px;scroll-margin-top:96px}
.shelf #shop h1{font-size:clamp(3rem,7vw,5.5rem)}.shelf #shop .kind{font-size:clamp(1.75rem,3.4vw,2.5rem);margin-top:6px}.shelf #shop .lead{margin-top:10px}
@media(max-width:900px){.grid .cat{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 20px}.grid .cat b{font-size:1.3125rem;margin-top:14px}.grid .cat i{font-size:1.5rem}
.shelf .cat{grid-template-columns:repeat(3,minmax(0,1fr));margin-top:20px}.shelf .cat li{padding:0 6px 104px}.shelf .cat img{max-height:158px}.shelf .cat li::after{bottom:78px;height:28px}.shelf .cat i{bottom:71px;font-size:1.125rem;padding:5px 9px 4px}.shelf .cat b{top:calc(100% - 64px);font-size:.9375rem}.shelf .cat .tag{bottom:114px;font-size:1.0625rem;padding:5px 8px 3px}.shelf .cat a[aria-current] img{transform:translateY(-10px) scale(1.04)}}
@media(max-width:480px){.pager .btn{padding:10px 14px;font-size:1rem}}
.empty{aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:20px;border:2px dashed var(--ink)}
.how{background:var(--sun)}
@media(max-width:760px){.book{grid-template-columns:minmax(0,1fr)}}
</style>
"""
ZOOM = """/* הגדלת תמונה / enlarge */
document.querySelectorAll('.z').forEach(b=>b.onclick=()=>{const i=b.querySelector('img'),o=$('zoom').querySelector('img');o.src=i.src;o.alt=i.alt;$('zoom').showModal()});
$('zoom').onclick=()=>$('zoom').close();
"""
PICK = """/* בחירת ספר / choosing a book */
const books=[...document.querySelectorAll('.book')],cat=document.querySelector('.cat');let from=0;
function pick(first){
  const grid=root.classList.contains('grid');let i=books.findIndex(b=>b.id===location.hash.slice(1));const asked=i>=0;
  if(!asked&&!grid)i=0;
  if(asked&&grid&&!root.classList.contains('one'))from=scrollY;
  root.classList.toggle('one',grid&&asked);
  books.forEach((b,n)=>b.classList.toggle('on',n===i));
  cat.querySelectorAll('a').forEach((a,n)=>n===i?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
  const at=(i+books.length)%books.length;
  $('prev').href='#'+books[(at+books.length-1)%books.length].id;$('next').href='#'+books[(at+1)%books.length].id;
  if(asked)scrollTo({top:grid?0:document.querySelector('.books').getBoundingClientRect().top+scrollY-96,behavior:grid?'instant':'smooth'});
  else if(!first)scrollTo({top:from,behavior:'instant'});
}
$('all').onclick=e=>{e.preventDefault();history.pushState(null,'',location.pathname+location.search);pick()};
addEventListener('hashchange',()=>pick());addEventListener('popstate',()=>pick());pick(true);
"""
def label(b, l, t): return b['tag'][l] if b.get('tag') else t['last'] if b.get('last') else ''
def catalog(l, t):
    li = ''
    for b in BOOKS:
        f, w, h = b['img']; tag = f'<span class="tag">{label(b, l, t)}</span>' if label(b, l, t) else ''
        li += f'<li><a href="#{b["id"]}">{tag}<img src="img/{f}?v=2" width="{w}" height="{h}" alt=""><b>{b[l][0]}</b><i>' + (f'₪{b["price"]}' if b['price'] else t['ask']) + '</i></a></li>\n'
    return f'<ul class="cat" aria-label="{t["all"]}">\n{li}</ul>'
def one(pat, s):
    m = re.search(pat, s, re.S); assert m, pat; return m.group(0)
def zoom(f, w, h, alt, t, lazy=' loading="lazy"'):
    return f'<button type="button" class="z" aria-label="{t["zoom"]}: {alt}"><img src="img/{f}?v=2" width="{w}" height="{h}"{lazy} alt="{alt}"></button>'
def peek(b, l, t):
    if not b.get('more'): return ''
    lis = ''.join('<li>'+zoom(f, w, h, he if l == 'he' else en, t)+'</li>' for f, w, h, he, en in b['more'])
    return f'<div class="peek"><p class="hand">{t["inside"]}</p><ul>{lis}</ul></div>'
def book(b, l, t, i):
    name, sub, pub = b[l]
    pub = pub and f'<p class="pub">{pub}</p>'
    desc = f'<p class="desc">{b["desc"][l]}</p>' if b.get('desc') else ''
    if b['img']:
        f, w, h = b['img']; pic = zoom(f, w, h, f'{t["cover"]} {name}', t, '')
    else: pic = f'<div class="empty hand">{t["photo"]}</div>'
    price = f'<p class="price">₪{b["price"]}</p>' if b['price'] else f'<p class="price soon">{t["ask"]}</p>'
    if label(b, l, t): price = f'<p class="last">{label(b, l, t)}</p>' + price
    col = ('var(--blue)', 'var(--red)', 'var(--sun)')[i % 3]
    return f'''<li class="book" id="{b['id']}"><div class="layer"><div class="scrap" style="background:{col};width:62%;height:70%;top:-26px;left:-20px;transform:rotate(-5deg)"></div><div class="scrap dots" style="width:32%;height:34%;bottom:-24px;right:-14px;transform:rotate(6deg)"></div><figure class="pic" style="--r:1.4deg">{pic}</figure></div>
<div><h2>{name}</h2><p class="sub">{sub}</p>{pub}{desc}{price}<a class="btn wa" data-he="היי, אשמח להזמין את הספר ״{b['he'][0]}״" data-en="Hi, I’d like to order the book “{b['en'][0]}”" href="https://wa.me/972587943647">{t["buy"]}</a>{peek(b, l, t)}</div></li>'''
def plain(x): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x))).strip()
def data(l, t):
    """Book list for search engines (schema.org), always the same names and prices as the page."""
    items = []
    for i, b in enumerate(BOOKS, 1):
        p = {'@type': ['Product', 'Book'], 'name': re.sub('[\u0591-\u05c7]', '', b[l][0]), 'url': f'{SITE}{t["out"]}#{b["id"]}', 'inLanguage': 'he',
             'image': f'{SITE}img/{b["img"][0]}?v=2', 'description': plain(b[l][1] + '. ' + (b['desc'][l] if b.get('desc') else ''))[:600]}
        if b['price']: p['offers'] = {'@type': 'Offer', 'price': b['price'], 'priceCurrency': 'ILS', 'availability': 'https://schema.org/' + ('LimitedAvailability' if b.get('last') else 'InStock'), 'url': p['url']}
        items.append({'@type': 'ListItem', 'position': i, 'item': p})
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'ItemList', 'name': t['title'], 'itemListElement': items}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n'
for l, t in TXT.items():
    s = (ROOT/t['src']).read_text('utf8')
    head = s[:s.index('<header>')]
    head = re.sub(r'<title>.*?</title>', f'<title>{t["title"]}</title>', head)
    head = re.sub(r'<meta name="(claude:search|google-site-verification)"[^>]*>\n', '', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1]+t['desc'], head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1]+t['desc'], head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1]+t['title'], head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1]+SITE+t['out'], head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1]+SITE+t['out'], head)
    head = re.sub(r'<link rel="alternate".*?\n', f'<link rel="alternate" hreflang="he" href="{SITE}shop.html"><link rel="alternate" hreflang="en" href="{SITE}shop-en.html">\n', head)
    home = t['src']
    def fix(x): return re.sub(r'href="#(?!main)', f'href="{home}#', x)
    header = fix(one(r'<header>.*?</header>', s))
    header = re.sub(r'(<a class="lang" href=")[^"]*', lambda m: m[1]+t['other'], header)
    header = header.replace(f'class="shop" href="{t["out"]}"', f'class="shop" aria-current="page" href="{t["out"]}"')
    foot = one(r'<style>\s*footer\{.*?</style>', s) if re.search(r'<style>\s*footer\{', s) else '<style>'+one(r'footer\{display:flex[^\n]*', s)+'</style>'
    foot += ''.join('<style>'+x+'</style>' for x in re.findall(r'^(?:@media[^\n]*)?\.bar\{[^\n]*', s, re.M) if x not in foot)
    tail = fix(s[s.index('<footer>'):s.index('<script>', s.index('<footer>'))])
    js = one(r"document\.querySelectorAll\('\.wa'\)[^\n]*", s)
    menu = s[s.index('/* תפריט / menu */'):s.index('times(); wall();')]
    main = f'''<main id="main" tabindex="-1">
{CSS}<section id="shop"><div class="in"><h1>{t["h"]}</h1><p class="kind">{t["kind"]}</p>
{catalog(l, t)}
<a class="btn line back" id="all" href="{t["out"]}">{t["back"]}</a>
<ul class="books">
{chr(10).join(book(b, l, t, i) for i, b in enumerate(BOOKS))}
</ul>
<div class="pager"><a class="btn line" id="prev" href="#">{t["prev"]}</a><a class="btn line" id="next" href="#">{t["next"]}</a></div></div></section>
<section id="author" style="padding-top:0"><div class="in two" style="align-items:start"><h2>{t["about"]}</h2><p>{t["bio"]}</p></div></section>
<section class="how t b" style="--tear:url(img/tear-paper.svg);--flip:1"><div class="in two"><h2>{t["how"]}</h2><p style="font-size:1.25rem">{t["steps"]}</p></div></section>
</main>
<dialog id="zoom"><img src="img/{BOOKS[0]['img'][0]}?v=2" alt=""><button type="button">{t["close"]}</button></dialog>
'''
    head = head.replace('<html ', f'<html class="{LAYOUT}" ', 1).replace('<style>', '<script>document.documentElement.classList.add("js")</script>\n<style>', 1)
    head = head.replace('<meta property="og:url"', data(l, t)+'<meta property="og:url"', 1)
    page = head+header+'\n'+main+foot+'\n'+tail+f"<script>\n{{\nconst $=i=>document.getElementById(i), root=document.documentElement;\n{js}\n{ZOOM}{PICK}{menu}}}\n</script>\n</body>\n</html>\n"
    (ROOT/t['out']).write_text(page, 'utf8'); print(t['out'], len(page))
