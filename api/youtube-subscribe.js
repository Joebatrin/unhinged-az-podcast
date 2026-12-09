/**
 * Keeps the YouTube notice subscription alive.
 *
 * Google's hub only holds a subscription for a lease (it asks for 10 days and
 * may grant less), then stops sending notices without telling anyone. Vercel
 * cron calls this every third day to renew it. It does not look at Chris's
 * channel and starts nothing; it only asks the hub to keep notifying
 * api/youtube-notify. Calling it by hand is harmless and is how the
 * subscription was first made.
 */

import { TOPIC } from './youtube-notify.js';

const HUB = 'https://pubsubhubbub.appspot.com/subscribe';
const CALLBACK = 'https://unhinged-az-podcast.vercel.app/api/youtube-notify';
const LEASE_SECONDS = 10 * 24 * 60 * 60;

export default async function handler(req, res) {
  const form = new URLSearchParams({
    'hub.callback': CALLBACK,
    'hub.topic': TOPIC,
    'hub.mode': 'subscribe',
    'hub.verify': 'sync',
    'hub.lease_seconds': String(LEASE_SECONDS),
  });

  try {
    const r = await fetch(HUB, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form.toString(),
    });
    // 202 means accepted and verifying, 204 means verified on the spot.
    if (r.status !== 202 && r.status !== 204) {
      const t = await r.text();
      console.error('youtube-subscribe: hub refused', r.status, t.slice(0, 300));
      return res.status(502).json({ ok: false, status: r.status });
    }
    return res.status(200).json({ ok: true, status: r.status });
  } catch (e) {
    console.error('youtube-subscribe: unexpected', e && e.message);
    return res.status(500).json({ ok: false });
  }
}
