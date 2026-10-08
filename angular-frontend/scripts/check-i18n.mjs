import { readdir, readFile } from 'node:fs/promises';
const root = new URL('../src/app/', import.meta.url);
const vi = JSON.parse(
  await readFile(new URL('../public/i18n/vi-VN.json', import.meta.url), 'utf8'),
);
const extra = JSON.parse(
  await readFile(new URL('../public/i18n/port.json', import.meta.url), 'utf8'),
);
const values = new Set();
for (const path of await readdir(root, { recursive: true })) {
  if (!/\.(html|ts)$/.test(path) || path.includes('.spec.')) continue;
  const source = await readFile(new URL(path.replaceAll('\\', '/'), root), 'utf8');
  for (const match of source.matchAll(/['"]([^'"\n]+)['"]\s*\|\s*translate/g)) {
    const text = match[1]
      .trim()
      .replace(/^[↓⚙▷♥♡★↳‹·\s]+|[›↗·\s]+$/g, '')
      .trim();
    if (text && !['HOT', 'Tiếng Việt', '×'].includes(text)) values.add(text);
  }
}
let errors = [];
for (const [locale, file] of [
  ['en', 'en-US'],
  ['ja', 'ja-JP'],
  ['zh', 'zh-CN'],
]) {
  const target = JSON.parse(
    await readFile(new URL('../public/i18n/' + file + '.json', import.meta.url), 'utf8'),
  );
  const translations = Object.fromEntries(
    Object.entries(vi)
      .filter(([key, value]) => typeof value === 'string' && typeof target[key] === 'string')
      .map(([key, value]) => [value.trim(), target[key]]),
  );
  Object.assign(translations, extra[locale]);
  for (const text of values) if (!translations[text]) errors.push(`${locale}: ${text}`);
  for (const key of Object.keys(extra.en))
    if (!extra[locale][key]) errors.push(`${locale} supplement: ${key}`);
}
if (errors.length) {
  console.error(errors.join('\n'));
  process.exit(1);
}
console.log(`${values.size} static UI labels verified in en, ja and zh.`);
