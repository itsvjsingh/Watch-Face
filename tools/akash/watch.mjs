// A stand-in watch: runs the face's real code at given times and prints what is on the screen.
//   node tools/akash/watch.mjs '["2026-12-25T21:45", ...]' [walk]      walk = one face left running through all the times
import fs from 'node:fs'
import vm from 'node:vm'
const times = JSON.parse(process.argv[2]); const walk = process.argv[3] === 'walk'
const names = p => new Proxy({}, { get: (_, k) => `${p}.${String(k)}` })
const read = s => { const [d, h] = s.split('T'); const [year, month, day] = d.split('-').map(Number); const [hour, minute] = h.split(':').map(Number); return { year, month, day, hour, minute, week: new Date(Date.UTC(year, month - 1, day)).getUTCDay() || 7 } }
const code = fs.readFileSync(`faces/${process.env.FACE || '5-akash'}/watchface/index.js`, 'utf8')
function watch(s) {
  const said = []; let made = []; let on = {}; let resume = null; const timers = new Map(); let id = 0
  const clock = { ...read(s), event: names('event'), last: Number(process.env.HEART || 72), current: Number(process.env.STEPS || 8034), curAirIconIndex: process.env.WEATHER ? Number(process.env.WEATHER) : undefined, addEventListener(e, f) { on[e] = f } }
  if (process.env.TODAY) Object.defineProperty(clock, 'today', { get: () => Array.from({ length: clock.hour * 60 + clock.minute }, (_, m) => { const h = m / 60; const b = (c, w, a) => a * Math.exp(-(((h - c) / w) ** 2)); return m % 97 === 0 ? 0 : Math.round(52 + (h > 6.2 && h < 23 ? 17 : 0) + b(7.1, 0.35, 78) + b(9.2, 0.5, 18) + b(13.4, 0.5, 22) + b(18.7, 0.42, 58) + 5 * Math.sin(m / 13) + 4 * Math.sin(m / 31)) }) })
  const hmUI = { widget: names('widget'), align: names('align'), show_level: names('show'), prop: names('prop'), data_type: names('type'), anim_status: names('anim'),
    createWidget(type, o) {
      if (type === 'widget.WIDGET_DELEGATE') { resume = o.resume_call; return {} }
      const w = { type, o: { ...o }, on: true, anim: o.anim_status, getProperty(p) { return p === 'prop.ANIM_IS_STOP' ? w.anim === 'anim.STOP' : w.anim === 'anim.START' || w.anim === 'anim.RESUME' }, setProperty(p, v) { if (!made.includes(w)) throw new Error('changed after it was taken away'); if (p === 'prop.MORE') Object.assign(w.o, v); else if (p === 'prop.VISIBLE') w.on = v; else if (p === 'prop.ANIM_STATUS') { const ok = { 'anim.START': [undefined, 'anim.STOP'], 'anim.PAUSE': ['anim.START', 'anim.RESUME'], 'anim.RESUME': ['anim.PAUSE'], 'anim.STOP': ['anim.START', 'anim.RESUME'] }[v]; if (!ok.includes(w.anim)) throw new Error(v + ' after ' + w.anim); w.anim = v } else throw new Error('prop ' + p) } }
      made.push(w); return w
    },
    deleteWidget(w) { if (!made.includes(w)) throw new Error('taken away twice'); made = made.filter(x => x !== w) } }
  const timer = { createTimer(d, r, f) { f.every = r; timers.set(++id, f); return id }, stopTimer(i) { timers.delete(i) } }
  let face; vm.runInNewContext(code, { hmUI, timer, hmSensor: { id: names('id'), event: names('event'), createSensor: () => clock }, console: { log: m => said.push(m) }, WatchFace: f => { face = f } })
  face.onInit(); face.build()
  const shot = () => ({ time: { ...clock, today: undefined }, said: [...said], widgets: made.filter(w => w.on).map(w => ({ type: w.type, o: { ...w.o }, anim: w.anim })), all: made.length })
  return { sleep() { made.forEach(w => { if (w.anim) w.anim = 'anim.STOP' }) }, late(s) { const n = made.length; const was = JSON.stringify(made); Object.assign(clock, read(s)); clock.current = 99999; const threw = []; for (const f of Object.values(on)) try { f() } catch (e) { threw.push('' + e) } return { touched: JSON.stringify(made) !== was || made.length !== n, threw } }, shot, go(s) { Object.assign(clock, read(s)); if (process.env.WALK) { clock.current = Math.round(Math.max(0, clock.hour * 60 + clock.minute - 360) * 11.5); on['event.CHANGE']?.() } if (process.env.VARY) { clock.last = 60 + (clock.hour * 37 + clock.minute * 3) % 130; clock.curAirIconIndex = (clock.day + clock.hour) % 29; on['event.LAST']?.() } on['event.MINUTEEND'](); resume() }, tick() { [...timers.values()].filter(f => f.every).forEach(f => f()) }, rest() { [...timers.values()].forEach(f => f()) }, end() { face.onDestroy() } }
}
const out = []
if (walk) { const w = watch(times[0]); for (const t of times) { w.go(t); out.push(w.shot()); if (out.length % 3) w.rest(); if (out.length % 7 === 0) w.sleep() } w.rest(); out.push(w.shot()); w.end(); if (process.env.LATE) out.push(w.late('2027-06-30T12:00')) } else for (const t of times) { const w = watch(t); out.push(w.shot()); for (let i = 0; i < Number(process.env.TICKS || 0); i++) { w.tick(); out.push(w.shot()) } w.end() }
console.log(JSON.stringify(out))
