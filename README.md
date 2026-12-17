# Uap-web

## [Live View · פתיחת UFO Global](https://nadavmeiri.github.io/Uap-web/)

[מפת התצפיות](https://nadavmeiri.github.io/Uap-web/) · [תצפית חדשה](https://nadavmeiri.github.io/Uap-web/#report) · [ארכיון](https://nadavmeiri.github.io/Uap-web/#archive) · [לוח המחקר](https://nadavmeiri.github.io/Uap-web/#board) · [מעבדה](https://nadavmeiri.github.io/Uap-web/#lab)

פתחו את **Live View** בטלפון או במחשב. אם הדפדפן הפנימי של GitHub מגביל צילום או שיתוף מיקום, פתחו את הקישור ב־Chrome או ב־Safari. אפשר להזין מיקום ידנית.

האתר פתוח לציבור. תצפיות חדשות, קבצים, פרופילים ודיונים נשמרים בדפדפן של המשתמש בלבד. אין סנכרון לחשבון או למכשיר אחר. אם האחסון חסום, יופיע חיווי שהשמירה זמנית. בתפריט הפרופיל אפשר להוריד גיבוי ZIP.

## הארכיון העולמי

[ישראל](https://nadavmeiri.github.io/Uap-web/#archive/IL) · [תוכניות מחקר](https://nadavmeiri.github.io/Uap-web/#archive/programs) · [פרסומים](https://nadavmeiri.github.io/Uap-web/#archive/releases) · [כיסוי ומקורות](https://nadavmeiri.github.io/Uap-web/#archive/sources)

הארכיון משלב תקצירים נבחרים עם רשומות היסטוריות, עדויות ותיקי חקירה. ניתן לסנן לפי מדינה, יבשת, תקופה, מקור, מצב הבדיקה וסוג החומר. לחיצה על מספר במפה פותחת את רשומות האזור. הנתונים מגיעים ממאגרים עם כיסוי חלקי וחופף, בעיקר בארצות הברית. הרשומות אינן ספירה של אירועים ייחודיים או תצפיות שאומתו.

## Development

Run `python3 -m http.server 8000` in the repository and open http://localhost:8000/. The static app loads `data/manifest.json` and the same-origin public JSON chunks and checks their size, integrity and row counts. The Profile HTML download embeds these records for offline use. Private reports, files, notes and profiles remain on the device and can be backed up separately. Geolocation requires a secure context and permission.

- `main` contains the source and browser tests. [Preview checks](https://github.com/nadavMeiri/Uap-web/actions/workflows/check-preview.yml) run Chrome on five viewport sizes when the app changes.
- GitHub Pages serves the root of `gh-pages`. Release the tested `index.html` and complete `data/` directory to that branch, keeping `.nojekyll` in place.
- [Live checks](https://github.com/nadavMeiri/Uap-web/actions/workflows/check-live.yml) exercise the public URL with temporary browser profiles and simulated location data.

[Source credits and methodology](data/SOURCES.md) · [Coverage manifest](data/manifest.json)

The archive workflow generates metadata from public datasets on main. Validate the new data with the preview workflow before promoting it to Pages. Editorial case cards and supporting research resources are separate from the imported case counts. Summary text in the programmes and releases catalogue is from Encounter Atlas under CC BY 4.0.

Map data comes from [Natural Earth](https://www.naturalearthdata.com/). The archive links to the source for each case. Historical map markers are approximate.
