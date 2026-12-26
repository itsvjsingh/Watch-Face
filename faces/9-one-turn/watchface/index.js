// One Turn. Made by tools/turn/build.py from tools/turn/index.template.js: change it there, not here.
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

const SLOTS = 96 // the day in quarters of an hour, once around the edge
const FRAMES = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47], [48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95], [96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143]] // for each season and half hour, the picture of the Earth
const EX = [311, 274, 268, 291] // the four numbers down the planet's edge
const EY = [128, 204, 280, 356]
const RINGX = [210, 196, 182, 168, 154, 141, 127, 115, 102, 91, 79, 69, 59, 49, 41, 33, 26, 19, 14, 9, 6, 3, 1, 0, 0, 1, 3, 6, 9, 14, 19, 26, 33, 41, 49, 59, 69, 79, 91, 102, 115, 127, 141, 154, 168, 182, 196, 210, 224, 238, 252, 266, 280, 293, 307, 319, 332, 343, 355, 365, 375, 385, 393, 401, 408, 415, 420, 425, 428, 431, 433, 434, 434, 433, 431, 428, 425, 420, 415, 408, 401, 393, 385, 375, 365, 355, 343, 332, 319, 307, 293, 280, 266, 252, 238, 224]
const RINGY = [434, 433, 431, 428, 425, 420, 415, 408, 401, 393, 385, 375, 365, 355, 343, 332, 319, 307, 293, 280, 266, 252, 238, 224, 210, 196, 182, 168, 154, 141, 127, 115, 102, 91, 79, 69, 59, 49, 41, 33, 26, 19, 14, 9, 6, 3, 1, 0, 0, 1, 3, 6, 9, 14, 19, 26, 33, 41, 49, 59, 69, 79, 91, 102, 115, 127, 141, 154, 168, 182, 196, 210, 224, 238, 252, 266, 280, 293, 307, 319, 332, 343, 355, 365, 375, 385, 393, 401, 408, 415, 420, 425, 428, 431, 433, 434]
const every = f => Array.from({ length: 29 }, (_, i) => f(i))
const MOVE_FOR = 6000 // milliseconds of movement each time the wrist comes up
let made = []
let moving = null
let stopper = null
let paused = false
let heart = {}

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

// ---------- the day's heart rate, from the watch's own record since midnight ----------
// Zepp says one value a minute; the watch seems to hand over one every five. The length of the record tells which.
const spacing = (count, now) => [1, 5, 10, 30].reduce((a, b) => (Math.abs(count - now / b) < Math.abs(count - now / a) ? b : a))
const LEVELS = 12
const pulse = (all, slot, gap) => {
  try {
    let sum = 0
    let n = 0
    for (let m = Math.ceil((slot * 15) / gap); m * gap < slot * 15 + 15 && m < all.length; m++) {
      if (all[m] > 30 && all[m] < 240) {
        sum += all[m]
        n++
      }
    }
    return n ? sum / n : 0
  } catch (e) {
    return 0
  }
}
const height = bpm => Math.max(0, Math.min(LEVELS - 1, Math.floor((bpm - 45) / 10)))

const SAT = [[319, 125], [303, 151], [292, 179], [287, 209], [288, 239], [296, 268], [308, 295], [327, 319]] // where the still satellite of the dim screen stands
const SHIFT = [[-1, -6, -2, -4, -8, -6, -4], [-1, -5, -1, -4, -8, -6, -4], [-6, -10, -6, -9, -13, -11, -9], [-3, -8, -3, -6, -10, -8, -6], [-5, -9, -5, -8, -12, -10, -8], [-1, -6, -2, -5, -8, -6, -4], [1, -4, 0, -3, -7, -4, -2], [-3, -8, -4, -7, -11, -8, -6], [-1, -6, -2, -5, -9, -6, -4], [-1, -6, -2, -4, -8, -6, -4], [-3, -8, -4, -7, -11, -8, -6], [-1, -6, -1, -4, -8, -6, -4]] // moves the date so that its words stand in the middle, by month and weekday

// what decides the picture: the quarter of an hour, the season, day or night at home, the Moon
const look = t => {
  const d = daysOf(t)
  const season = Math.sin(((d - 79.8) / 365.2422) * 2 * Math.PI) * 23.44
  const v = { slot: Math.floor((t.hour * 60 + t.minute) / 15), date: t.month * 100 + t.day, shift: SHIFT[t.month - 1][(new Date(Date.UTC(t.year, t.month - 1, t.day)).getUTCDay() + 6) % 7], season: season < -11.7 ? 0 : season > 11.7 ? 2 : 1, up: sunAlt(d) > 0, phase: Math.round(moonAge(d) * 16) % 16 }
  v.key = Object.values(v).join()
  v.now = t.hour * 60 + t.minute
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

const draw = v => {
  const N = hmUI.show_level.ONLY_NORMAL
  const A = hmUI.show_level.ONAL_AOD
  let all = [] // the day's record, read once
  try {
    all = heart.today || []
  } catch (e) {
    console.log('no record: ' + e)
  }
  const gap = spacing(all.length, v.now)
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })

  // l: n the normal screen, d the always-on one: the same things in the same places
  const face = (level, l) => {
    const num = (type, x, y, font, more) => {
      if (hmUI.data_type[type] === undefined) return
      return add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: level, ...more })
    }
    const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })


    // the time first, the hours over the minutes: the planet comes in front of both
    const left = hmUI.align.LEFT
    const seconds = { second_startX: 148, second_startY: 348, second_array: seq('sec', 10), second_zero: 1, second_space: -6, second_follow: 0, second_align: left }
    add(hmUI.widget.IMG_TIME, { minute_startX: 50, minute_startY: 206, minute_array: seq(`min_${l}`, 10), minute_zero: 1, minute_space: -22, minute_follow: 0, minute_align: left, ...(l === 'n' ? seconds : {}), show_level: level })
    add(hmUI.widget.IMG_TIME, { hour_startX: 50, hour_startY: 87, hour_array: seq(`hour_${l}`, 10), hour_zero: 1, hour_space: -22, hour_align: left, show_level: level })
    // dim keeps the look of the evening all day: the lit edge and the cities, no bright daylight
    img(level, 176, 0, `earth_${l}/${FRAMES[v.season][l === 'd' && v.up ? 39 : Math.floor(v.slot / 2)]}.png`)
    img(level, 352, 209, `home_${l}.png`)
    if (l === 'd') img(level, SAT[v.slot % 8][0], SAT[v.slot % 8][1], `sat/${v.slot % 8}.png`)
    img(level, 0, 0, `words_${l}.png`)

    // the finished quarters of an hour, around the edge: midnight below, noon on top (not in dim)
    for (let i = 0; l === 'n' && i < v.slot; i++) {
      const p = pulse(all, i, gap)
      if (p) img(level, RINGX[i], RINGY[i], `ring_${l}/${i}_${height(p)}.png`)
    }
    const a = ((v.slot + 0.5) / SLOTS) * 2 * Math.PI
    img(level, Math.round(233 - 217 * Math.sin(a) - 14), Math.round(233 + 217 * Math.cos(a) - 14), v.up ? `now_${l}/sun.png` : `now_${l}/${v.phase}.png`)

    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x: 172 + v.shift, y: 56, week_en: week, week_tc: week, week_sc: week, show_level: level })
    const days = seq(`n19_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: 225 + v.shift, day_startY: 58, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: level })
    const months = seq(`month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: 260 + v.shift, month_startY: 56, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: true, show_level: level })

    // the same weather with the sun by day and tonight's Moon after dark, whichever of the two the watch names
    const icon = i => {
      const day = { 26: 0, 27: 1, 28: 3 }[i]
      const night = { 0: 26, 1: 27, 3: 28, 26: 26, 27: 27, 28: 28 }[i]
      if (v.up) return `weather_${l}/${day === undefined ? i : day}.png`
      return night ? `moon_${l}/${v.phase}_${night}.png` : `weather_${l}/${i}.png`
    }
    add(hmUI.widget.IMG_LEVEL, { x: EX[0] - 23, y: EY[0] - 47, image_array: every(i => icon(i)), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: level })
    // down the planet's edge, each in the middle of its place
    const mid = (type, i, more) => num(type, EX[i] - 45, EY[i] - 9, 'n21', { w: 90, align_h: hmUI.align.CENTER_H, ...more })
    mid('WEATHER_CURRENT', 0, unit(`n21_${l}/deg.png`))
    mid('HEART', 1)
    if (l === 'n') {
      mid('SPO2', 2, unit(`n21_${l}/pct.png`))
      mid('STEP', 3)
    }
    const clock = { dot_image: `n17_${l}/colon.png`, padding: true }
    img(level, 154, 395, `edge_${l}/${v.up ? 'set' : 'rise'}.png`)
    num(v.up ? 'SUN_SET' : 'SUN_RISE', 180, 396, 'n17', clock)
    add(hmUI.widget.IMG_LEVEL, { x: 254, y: 399, image_array: seq(`battery_${l}`, 12), image_length: 12, type: hmUI.data_type.BATTERY, show_level: level })
    num('BATTERY', 269, 396, 'n17', unit(`n17_${l}/pct.png`))
  }

  face(N, 'n')
  // the stars, a satellite going over and the light at home
  moving = add(hmUI.widget.IMG_ANIM, { x: 28, y: 44, anim_path: 'move', anim_prefix: 'f', anim_ext: 'png', anim_fps: 10, anim_size: 20, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: N })
  face(A, 'd')

  // a touch opens the watch's own page
  const tap = (type, x, y, w, h) => {
    if (hmUI.widget.IMG_CLICK === undefined || hmUI.data_type[type] === undefined) return
    add(hmUI.widget.IMG_CLICK, { x, y, w, h, src: 'none.png', type: hmUI.data_type[type], show_level: N })
  }
  ;['WEATHER_CURRENT', 'HEART', 'SPO2', 'STEP'].forEach((type, i) => tap(type, EX[i] - 45, EY[i] - 40, 90, 56))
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
    } catch (e) {
      console.log('no heart: ' + e)
    }
    let last = look(read(time))
    draw(last)
    start()

    const update = () => {
      try {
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
