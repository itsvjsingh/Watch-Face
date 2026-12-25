// Live Sky. Made by tools/sky/build.py from tools/sky/index.template.js: change it there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)
const D = Math.PI / 180

// ---------- the sun over the Mumbai region, good to a few minutes ----------
const LAT = 19.2 * D
const LON = 73.1
// the watch's own clock is taken as Indian time, so the sky always fits the time shown
const daysOf = t => (Date.UTC(t.year, t.month - 1, t.day, t.hour, t.minute) - 19800000) / 86400000 - 10957.5
const altitude = (d, l, b) => {
  const e = 23.44 * D
  const ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l))
  const dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l))
  const st = (280.16 + 360.9856235 * d + LON) * D
  return Math.asin(Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(st - ra)) / D
}
const sunLon = d => {
  const m = (357.5291 + 0.98560028 * d) * D
  return m + (1.9148 * Math.sin(m) + 0.02 * Math.sin(2 * m)) * D + 102.9372 * D + Math.PI
}
const sunAlt = d => altitude(d, sunLon(d), 0) + 0.83
// how far the Moon is round: 0 new, 0.5 full
const moonAge = d => {
  const l = (218.316 + 13.176396 * d) * D + 6.289 * D * Math.sin((134.963 + 13.064993 * d) * D)
  const a = ((l - sunLon(d)) / (2 * Math.PI)) % 1
  return a < 0 ? a + 1 : a
}

// how far the day or the night has gone: from the last time the sun crossed the horizon to the next
const progress = d => {
  const up = sunAlt(d) > 0
  const cross = dir => {
    let a = d
    for (let i = 0; i < 150; i++) {
      const b = a + dir / 144
      if (sunAlt(b) > 0 !== up) {
        let p = a
        let q = b
        for (let k = 0; k < 8; k++) {
          const m = (p + q) / 2
          if (sunAlt(m) > 0 === up) p = m
          else q = m
        }
        return p
      }
      a = b
    }
    return a
  }
  const a = cross(-1)
  return (d - a) / (cross(1) - a)
}

// ---------- the skies ----------
const SKIES = ["sunny", "sunrise", "sunset", "cloudy", "rain", "storm", "fog", "snow", "clear-night", "cloudy-night"]
const BOXES = [{"x": 1, "y": 0}, {"x": 1, "y": 0}, {"x": 4, "y": 0}, {"x": 19, "y": 9}, {"x": 1, "y": 0}, {"x": 1, "y": 0}, {"x": 1, "y": 91}, {"x": 4, "y": 0}, {"x": 6, "y": 0}, {"x": 42, "y": 25}] // where each sky's moving part goes
const [SUNNY, SUNRISE, SUNSET, CLOUDY, RAIN, STORM, FOG, SNOW, CLEAR_NIGHT, CLOUDY_NIGHT] = SKIES.map((_, i) => i)
// the watch's own weather numbers, 0 to 28, to a sky; when: day, night, rise or set
const skyOf = (i, when) => {
  if ([15, 20].includes(i)) return STORM
  if ([1, 5, 7, 10, 12, 18, 19, 21, 24, 27].includes(i)) return RAIN
  if ([2, 6, 8, 9, 16].includes(i)) return SNOW
  if ([11, 13, 14, 17, 22, 23].includes(i)) return FOG
  if (when === 'night') return [0, 4, 26].includes(i) ? CLOUDY_NIGHT : CLEAR_NIGHT
  if (i === 4) return CLOUDY
  if (when === 'rise') return SUNRISE
  if (when === 'set') return SUNSET
  return i === 0 || i === 26 ? CLOUDY : SUNNY
}
const every = f => Array.from({ length: 29 }, (_, i) => f(i))
const darken = sky => [RAIN, STORM, FOG, SNOW].includes(sky)

const MOVE_FOR = 6000 // milliseconds of movement each time the wrist comes up
let made = []
let moving = null
let stopper = null
let paused = false
let heart = {}
let weather = {}
let hearts = [] // the heart rate in each of its colours, only one of them shown
let heartIcon = null
let zone = 0
const zoneOf = bpm => (bpm >= 160 ? 4 : bpm >= 140 ? 3 : bpm >= 120 ? 2 : bpm >= 100 ? 1 : 0)
// the weather now; -1 when the watch does not tell: then the still pictures follow it, without movement
const index = () => {
  try {
    const i = weather.curAirIconIndex
    return typeof i === 'number' && i >= 0 && i < 29 ? i : -1
  } catch (e) {
    return -1
  }
}

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    const w = hmUI.createWidget(type, options)
    made.push(w)
    return w
  } catch (e) {
    console.log('item left out: ' + e)
    return null
  }
}
const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })

// what decides the picture: the time of day, the weather, the sun's way, the Moon, and the quiet screen at night
const look = t => {
  const d = daysOf(t)
  const alt = sunAlt(d)
  const when = alt < -5 ? 'night' : alt > 8 ? 'day' : t.hour < 12 ? 'rise' : 'set'
  const v = { when, up: alt > 0, step: Math.min(24, Math.floor(progress(d) * 25)), phase: Math.round(moonAge(d) * 16) % 16, index: index(), quiet: t.hour >= 22 || t.hour < 6 }
  v.key = [v.when, v.up, v.step, v.phase, v.index, v.quiet].join()
  return v
}

// The watch wants this order: start, pause, resume, pause ... (never start after pause)
const stopped = () => {
  try {
    return !!moving.getProperty(hmUI.prop.ANIM_IS_STOP)
  } catch (e) {
    return false
  }
}
const isOn = () => {
  try {
    return !!moving.getProperty(hmUI.prop.ANIM_IS_RUNINNG)
  } catch (e) {
    return !paused
  }
}
const tell = what => {
  try {
    moving.setProperty(hmUI.prop.ANIM_STATUS, hmUI.anim_status[what])
  } catch (e) {
    console.log('movement: ' + e)
  }
}
const start = () => {
  try {
    if (stopper) timer.stopTimer(stopper)
    stopper = null
    if (!moving) return
    if (paused && !stopped()) tell('RESUME')
    paused = false
    if (!isOn()) tell('START') // the watch itself stopped it while the screen was off
    stopper = timer.createTimer(MOVE_FOR, 0, () => {
      timer.stopTimer(stopper)
      stopper = null
      if (moving && isOn()) tell('PAUSE')
      paused = true
    })
  } catch (e) {
    console.log('movement: ' + e)
  }
}

const colour = () => {
  const z = zoneOf(heart.last || 0)
  if (z === zone) return
  try {
    hearts[z].setProperty(hmUI.prop.VISIBLE, true)
    hearts[zone].setProperty(hmUI.prop.VISIBLE, false)
    heartIcon.setProperty(hmUI.prop.MORE, { src: `heart/${z}.png` })
    zone = z
  } catch (e) {
    console.log('heart colour: ' + e)
  }
}

const draw = v => {
  const N = hmUI.show_level.ONLY_NORMAL
  const A = hmUI.show_level.ONAL_AOD
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })
  // a picture that follows the watch's own weather
  const byWeather = (level, x, y, f) => add(hmUI.widget.IMG_LEVEL, { x, y, image_array: every(f), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: level })
  const sky = i => skyOf(i, v.when)
  const name = i => (sky(i) === SUNRISE ? 'rise' : sky(i) === SUNSET ? 'set' : v.when !== 'night' ? i : i === 0 || i === 4 ? 26 : i === 1 ? 27 : i === 3 ? 28 : i)

  // l: n the normal screen, d the dim one, q the dim one at night: time, date, weather, heart rate and battery
  const face = (level, l) => {
    // a live number; left out when the watch does not know its type
    const num = (type, x, y, font, more) => {
      if (hmUI.data_type[type] === undefined) return
      return add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: level, ...more })
    }
    const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })
    const deg = font => unit(`${font}_${l}/deg.png`)
    const pct = font => unit(`${font}_${l}/pct.png`)

    img(level, 0, 0, `words_${l}.png`)
    const hours = seq('time_n', 10)
    const minutes = seq(l === 'n' ? 'min_n' : 'time_n', 10)
    add(hmUI.widget.IMG_TIME, { hour_startX: 323, hour_startY: 113, hour_array: hours, hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 323, minute_startY: 253, minute_array: minutes, minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: level })
    add(hmUI.widget.IMG_LEVEL, { x: 189, y: 424, image_array: seq(`battery_${l}`, 16), image_length: 16, type: hmUI.data_type.BATTERY, show_level: level })
    num('BATTERY', 238, 418, 'n21', pct('n21'))
    const p = l === 'n' ? 'n' : 'd'

    // the weather, with the Moon as it is tonight; after dark the sun pictures give way to the Moon
    byWeather(level, 11, 137, i => {
      const k = v.when !== 'night' ? i : i === 0 ? 26 : i === 1 ? 27 : i === 3 ? 28 : i
      return k > 25 ? `moon_${p}/${v.phase}_${k}.png` : `weather_${p}/${k}.png`
    })
    byWeather(level, 133, 0, i => `name_${p}/${name(i)}.png`)
    num('WEATHER_CURRENT', 111, 207, 'n38', deg('n38'))
    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x: 308, y: 218, week_en: week, week_tc: week, week_sc: week, show_level: level })
    const days = seq(`n21_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: 354, day_startY: 219, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: level })
    const months = seq(`month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: 380, month_startY: 219, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: true, show_level: level })

    if (l === 'q') {
      num('HEART', 176, 365, 'n23')
      return
    }
    num('WEATHER_HIGH', 187, 205, 'n20', deg('n20'))
    num('WEATHER_LOW', 187, 230, 'n20', deg('n20'))
    num('UVI', 249, 206, 'n17')
    if (num('HUMIDITY', 249, 231, 'n17', pct('n17'))) img(level, 225, 235, `hum_${l}.png`)

    // the sun's way by day, the night's way after dark
    img(level, 40, 264, `arc_${l}/${v.up ? 'day' : 'night'}_${v.step}.png`)
    img(level, 101, 331, `arc_${l}/${v.up ? 'day' : 'night'}.png`)
    const clock = { dot_image: `n16_${l}/colon.png`, padding: true }
    num(v.up ? 'SUN_RISE' : 'SUN_SET', 47, 330, 'n16', clock)
    num(v.up ? 'SUN_SET' : 'SUN_RISE', 221, 330, 'n16', clock)

    num('STEP', 81, 365, 'n23')
    num('CAL', 262, 365, 'n23')
    num('SPO2', 348, 365, 'n23', pct('n23'))
    if (l === 'd') num('HEART', 176, 365, 'n23')
    else {
      zone = zoneOf(heart.last || 0)
      heartIcon = img(level, 153, 367, `heart/${zone}.png`)
      hearts = [0, 1, 2, 3, 4].map(i => {
        const w = num('HEART', 176, 365, 'n23', { font_array: seq(`heart/${i}`, 10), invalid_image: `heart/${i}/none.png`, negative_image: `heart/${i}/neg.png` })
        if (w && i !== zone) w.setProperty(hmUI.prop.VISIBLE, false)
        return w
      })
    }
  }

  const now = v.index < 0 ? -1 : sky(v.index)
  img(N, 0, 0, `sky_n/${now < 0 ? sky(3) : now}.png`) // there even when the watch has no weather yet
  byWeather(N, 0, 0, i => `sky_n/${sky(i)}.png`)
  if (now >= 0) moving = add(hmUI.widget.IMG_ANIM, { ...BOXES[now], anim_path: `move/${now}`, anim_prefix: 'f', anim_ext: 'png', anim_fps: 10, anim_size: 20, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: N })
  if (v.when === 'night') byWeather(N, 0, 0, i => (darken(sky(i)) ? 'night.png' : 'none.png')) // these photos were taken by day
  face(N, 'n')

  const l = v.quiet ? 'q' : 'd'
  img(A, 0, 0, `sky_${l}/${now < 0 ? sky(3) : now}.png`)
  byWeather(A, 0, 0, i => `sky_${l}/${sky(i)}.png`)
  face(A, l)

  // a touch opens the watch's own page
  const tap = (type, x, y, w, h) => {
    if (hmUI.widget.IMG_CLICK === undefined || hmUI.data_type[type] === undefined) return
    add(hmUI.widget.IMG_CLICK, { x, y, w, h, src: 'none.png', type: hmUI.data_type[type], show_level: N })
  }
  tap('WEATHER_CURRENT', 14, 150, 268, 106)
  tap('STEP', 58, 362, 88, 48)
  tap('HEART', 149, 362, 82, 48)
}

WatchFace({
  onInit() {},

  build() {
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    try {
      heart = hmSensor.createSensor(hmSensor.id.HEART)
      heart.addEventListener(heart.event.LAST, colour)
    } catch (e) {
      console.log('no heart: ' + e)
    }
    try {
      weather = hmSensor.createSensor(hmSensor.id.WEATHER)
    } catch (e) {
      console.log('no weather: ' + e)
    }
    let last = look(read(time))
    draw(last)
    start()

    const update = () => {
      try {
        colour()
        const v = look(read(time))
        if (v.key === last.key) return
        last = v
        moving = null // another picture: take the old one away and draw the new one
        made.forEach(x => x && hmUI.deleteWidget(x))
        made = []
        paused = false
        draw(v)
        start()
      } catch (e) {
        console.log('picture not changed: ' + e)
      }
    }
    try {
      time.addEventListener(time.event.MINUTEEND, update)
      hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {
        resume_call() {
          update()
          start()
        }
      })
    } catch (e) {
      console.log('no updates: ' + e)
    }
  },

  onDestroy() {
    try {
      if (stopper) timer.stopTimer(stopper)
    } catch (e) {
      console.log('' + e)
    }
  }
})
