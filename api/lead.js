// Inquiries from the Get Unhinged form (be a guest, nominate someone, advertise) on THE Unhinged AZ Podcast site.
// Each one is saved in the Expand AI CRM (our GHL sub-account), tagged "unhinged az" plus its kind, with
// everything entered as a note, and emailed right away to the show and Chris, with a copy to Joseph
// (Joseph, 11/10/2026). Secrets live in the Vercel project's environment, never in this file.

const API = 'https://services.leadconnectorhq.com';
const VERSION = '2021-07-28';
const env = (k) => String(process.env[k] || '').replace(/[﻿​]/g, '').trim();
const clean = (v, n = 1000) => String(v == null ? '' : v).replace(/[\u0000-\u0008\u000b-\u001f]/g, ' ').trim().slice(0, n);

const KINDS = {
  guest: { tag: 'ua guest', label: 'wants to be a guest', subject: 'Guest pitch for the show' },
  nominate: { tag: 'ua nomination', label: 'nominated someone for the show', subject: 'Guest nomination for the show' },
  advertise: { tag: 'ua advertiser', label: 'wants to advertise on the show', subject: 'A business wants to advertise on the show' },
};
const NOTIFY = [
  { email: 'theunhingedaz@gmail.com', firstName: 'THE Unhinged AZ', lastName: 'Podcast' },
  { email: 'chris@modernteam.com', firstName: 'Chris', lastName: 'Decker' },
  { email: 'joe@expandaisolutions.com', firstName: 'Joseph', lastName: 'Batrin' },
];

async function ghl(path, body) {
  const r = await fetch(API + path, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + env('GHL_API_TOKEN'), Version: VERSION, 'Content-Type': 'application/json',
      Accept: 'application/json', 'User-Agent': 'unhinged az lead capture' },
    body: JSON.stringify(body),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error('GHL ' + path + ' ' + r.status);
  return j;
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ ok: false });
  const b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
  const f = b.fields && typeof b.fields === 'object' ? b.fields : {};
  const kind = KINDS[f.kind] || KINDS.guest;
  const email = clean(f.email, 200), phone = clean(f.phone, 40);
  if (!email && !phone) return res.status(400).json({ ok: false });
  const [first, ...rest] = clean(f.name, 120).split(/\s+/);
  const lines = Object.entries(f).map(([k, v]) => '  ' + clean(k, 40) + ': ' + clean(v)).join('\n');
  const who = clean(f.name, 120) || email || phone;
  const check = /^eai check$/i.test(clean(f.name));
  try {
    const up = await ghl('/contacts/upsert', {
      locationId: env('GHL_LOCATION_ID'), firstName: first || undefined, lastName: rest.join(' ') || undefined,
      email: email || undefined, phone: phone || undefined, companyName: clean(f.business, 120) || undefined,
      tags: ['unhinged az', kind.tag], source: 'THE Unhinged AZ Podcast site',
    });
    const id = up && up.contact && up.contact.id;
    const note = 'From THE Unhinged AZ Podcast site, Get Unhinged form, ' + new Date().toISOString() + '\n' + lines;
    if (id) await ghl('/contacts/' + id + '/notes', { body: note });
    const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const text = 'Chris,\n\n' + who + ' ' + kind.label + '.\n\nName: ' + who + '\nEmail: ' + (email || 'none') +
      '\nPhone: ' + (phone || 'none') + (f.business ? '\nBusiness: ' + clean(f.business) : '') +
      '\n\nEverything they entered:\n' + lines + '\n\nThis came from the Get Unhinged form on the show\'s website.';
    const html = '<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.5;white-space:pre-wrap">' + esc(text) + '</div>';
    for (const p of (check ? NOTIFY.slice(2) : NOTIFY)) {
      try {
        const c = await ghl('/contacts/upsert', { locationId: env('GHL_LOCATION_ID'), ...p, tags: ['ua lead alerts'] });
        const cid = c && c.contact && c.contact.id;
        if (cid) await ghl('/conversations/messages', { type: 'Email', contactId: cid, subject: kind.subject + ': ' + who, html });
      } catch (e) { console.error('notify ' + p.email + ' ' + e.message); }
    }
    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error(e.message);
    return res.status(502).json({ ok: false });
  }
};
