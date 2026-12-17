# Uap-web

## [Live View · פתיחת UFO Global](https://nadavmeiri.github.io/Uap-web/)

[מפת התצפיות](https://nadavmeiri.github.io/Uap-web/) · [תצפית חדשה](https://nadavmeiri.github.io/Uap-web/#report) · [ארכיון](https://nadavmeiri.github.io/Uap-web/#archive) · [לוח המחקר](https://nadavmeiri.github.io/Uap-web/#board) · [מעבדה](https://nadavmeiri.github.io/Uap-web/#lab)

פתחו את **Live View** בטלפון או במחשב. אם הדפדפן הפנימי של GitHub מגביל צילום או שיתוף מיקום, פתחו את הקישור ב־Chrome או ב־Safari. אפשר להזין מיקום ידנית.

האתר פתוח לציבור. תצפיות חדשות, קבצים, פרופילים ודיונים נשמרים בדפדפן של המשתמש בלבד. אין סנכרון לחשבון או למכשיר אחר. אם האחסון חסום, יופיע חיווי שהשמירה זמנית. בתפריט הפרופיל אפשר להוריד גיבוי ZIP.

## Development

The site is a standalone HTML file. Open `index.html` in a modern browser or serve the repository root on localhost. Geolocation requires a secure context and permission.

- `main` contains the source and browser tests. [Preview checks](https://github.com/nadavMeiri/Uap-web/actions/workflows/check-preview.yml) run Chrome on five viewport sizes when the app changes.
- GitHub Pages serves the root of `gh-pages`. Release the tested `index.html` to that branch, keeping `.nojekyll` in place.
- [Live checks](https://github.com/nadavMeiri/Uap-web/actions/workflows/check-live.yml) exercise the public URL with temporary browser profiles and simulated location data.

Map data comes from [Natural Earth](https://www.naturalearthdata.com/). The archive links to the source for each case. Historical map markers are approximate.
