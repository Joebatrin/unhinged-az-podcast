/**
 * Unhinged AZ Podcast new upload -> YouTube notice -> Claude routine.
 *
 * Modeled on wheellife-site/api/youtube-notify.js (11/3/2026). YouTube pushes a
 * notice here the moment Chris posts, through Google's WebSub hub. We check it
 * is a real, recent, public video on his channel, then fire the Claude routine
 * that stages the episode on the site. The routine never deploys; Joseph says
 * "deploy". Replaces the hourly Episode Watcher (12/9/2026).
 *
 * GET  is the hub confirming a subscription. Echo the challenge only for
 *      Chris's channel, never confirm an unsubscribe.
 * POST is the notice. Nothing in it is trusted.
 *
 * Env (Vercel project settings):
 *   ROUTINE_FIRE_URL    the routine's API trigger URL
 *   ROUTINE_FIRE_TOKEN  the routine's API trigger token
 */

const CHANNEL_ID = 'UCscmqEEp-ynTBhWZoCHrRhg';
const CHANNEL_HANDLE = '@THEUnhingedAZ';
export const TOPIC = `https://www.youtube.com/xml/feeds/videos.xml?channel_id=${CHANNEL_ID}`;
const MAX_AGE_MS = 2 * 24 * 60 * 60 * 1000;

async function readBody(req) {
  const chunks = [];
  for await (const c of req) chunks.push(typeof c === 'string' ? Buffer.from(c) : c);
  return Buffer.concat(chunks).toString('utf8').slice(0, 200000);
}

function tag(xml, name) {
  const m = xml.match(new RegExp(`<${name}>([^<]*)</${name}>`));
  return m ? m[1].trim() : '';
}

async function isChannelsPublicVideo(videoId) {
  const url = `https://www.youtube.com/oembed?format=json&url=${encodeURIComponent(
    `https://www.youtube.com/watch?v=${videoId}`
  )}`;
  const r = await fetch(url);
  if (!r.ok) return false;
  const data = await r.json();
  return String(data.author_url || '').toLowerCase().endsWith(CHANNEL_HANDLE.toLowerCase());
}

export default async function handler(req, res) {
  if (req.method === 'GET') {
    const q = req.query || {};
    if (q['hub.mode'] === 'subscribe' && q['hub.topic'] === TOPIC && q['hub.challenge']) {
      res.setHeader('Content-Type', 'text/plain');
      return res.status(200).send(String(q['hub.challenge']));
    }
    return res.status(404).send('');
  }
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).send('');
  }

  const xml = await readBody(req);
  if (!xml.includes('<entry>')) return res.status(204).send('');

  const videoId = tag(xml, 'yt:videoId');
  const channelId = tag(xml, 'yt:channelId');
  const published = Date.parse(tag(xml, 'published'));
  if (!/^[A-Za-z0-9_-]{11}$/.test(videoId) || channelId !== CHANNEL_ID) return res.status(204).send('');
  if (!Number.isFinite(published) || Date.now() - published > MAX_AGE_MS) {
    console.log('youtube-notify: edit to an older video, ignored', videoId);
    return res.status(204).send('');
  }

  try {
    if (!(await isChannelsPublicVideo(videoId))) {
      console.log('youtube-notify: not public on the channel, ignored', videoId);
      return res.status(204).send('');
    }
  } catch (e) {
    console.error('youtube-notify: oembed check failed', e && e.message);
    return res.status(503).send('');
  }

  const url = process.env.ROUTINE_FIRE_URL;
  const token = process.env.ROUTINE_FIRE_TOKEN;
  if (!url || !token) {
    console.error('youtube-notify: routine URL or token missing');
    return res.status(500).send('');
  }

  const r = await fetch(url, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'anthropic-beta': 'experimental-cc-routine-2026-04-01',
      'anthropic-version': '2023-06-01',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ text: `New YouTube upload on THE Unhinged AZ channel. video_id=${videoId} https://www.youtube.com/watch?v=${videoId}` }),
  });
  if (!r.ok) {
    console.error('youtube-notify: routine fire failed', r.status, (await r.text()).slice(0, 300));
    return res.status(502).send('');
  }
  console.log('youtube-notify: routine fired for', videoId);
  return res.status(204).send('');
}
