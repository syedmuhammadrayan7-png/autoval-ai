import express from 'express';
const app = express();
app.disable('x-powered-by');
const upstream = process.env.FASTAPI_URL || 'http://127.0.0.1:8000';
app.get('/health', (_req,res) => res.json({status:'online'}));
app.get('/releases', async (_req,res) => {
  try {
    const result = await fetch(upstream + '/public/releases', {signal:AbortSignal.timeout(5000)});
    if (!result.ok) throw Error('upstream');
    const rows = await result.json();
    res.set('Cache-Control','public, max-age=60').json(rows);
  } catch {
    res.status(503).json({detail:'Release feed temporarily unavailable'});
  }
});
// Cloud hosts need a public container bind; local development keeps loopback by default.
app.listen(Number(process.env.PORT || 4001), process.env.HOST || '127.0.0.1');
