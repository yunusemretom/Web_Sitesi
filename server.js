const express = require('express');
const path = require('path');
const app = express();
const PORT = process.env.PORT || 3000;

app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));
app.use(express.urlencoded({ extended: false }));
app.use(express.static(path.join(__dirname, 'public'), { maxAge: '1d' }));

const { copy, routeFor } = require('./config/i18n');

// SEO files and redirects for the old single-language URLs, then the bilingual site.
app.use('/', require('./routes/seo'));
app.use('/', require('./routes/site'));

app.use((req, res) => {
  const locale = req.path.startsWith('/en') ? 'en' : 'tr';
  res.status(404).render('404', { locale, t: copy(locale), routeFor, page: 'home', site: {}, profile: {} });
});

app.use((err, req, res, next) => {
  console.error('[server] Unhandled error:', err && err.message ? err.message : err);
  if (res.headersSent) return next(err);
  res.status(500).send('Something went wrong. Please try again later.');
});

if (require.main === module) {
  app.listen(PORT, () => console.log(`Portfolio running at http://localhost:${PORT}`));
}
module.exports = app;
