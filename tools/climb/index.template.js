// Summit Day. Made by tools/climb/build.py from tools/climb/index.template.js: change it there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)
const D = Math.PI / 180
const GOAL = 10000 // steps from the first camp to the top

// ---------- the sun over the Mumbai region, good to a few minutes ----------
const LAT = 19.2 * D
const LON = 73.1
// the watch's own clock is taken as Indian time, so the sky always fits the time shown
const daysOf = t => (Date.UTC(t.year, t.month - 1, t.day, t.hour, t.minute) - 19800000) / 86400000 - 10957.5
// how high it stands, and whether it still climbs
const place = (d, l, b) => {
  const e = 23.44 * D
  const ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l))
  const dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l))
  const st = (280.16 + 360.9856235 * d + LON) * D
  return { high: Math.asin(Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(st - ra)) / D, rising: Math.sin(st - ra) < 0 }
}
const sunLon = d => {
  const m = (357.5291 + 0.98560028 * d) * D
  return m + (1.9148 * Math.sin(m) + 0.02 * Math.sin(2 * m)) * D + 102.9372 * D + Math.PI
}
const sunAt = d => {
  const p = place(d, sunLon(d), 0)
  return { high: p.high + (p.high < 11.4 ? 0.83 : 0), rising: p.rising } // the air lifts it near the edge
}
// how far the Moon is round: 0 new, 0.5 full
const moonAge = d => {
  const l = (218.316 + 13.176396 * d) * D + 6.289 * D * Math.sin((134.963 + 13.064993 * d) * D)
  const a = ((l - sunLon(d)) / (2 * Math.PI)) % 1
  return a < 0 ? a + 1 : a
}

const PICS = @PICS // for each season, the sun going up and going down: its height and the picture lit by it
const NIGHT = -6.8 // below this the Moon lights the mountain
const DATE = @DATE // where weekday, day and month stand, by month and weekday
const every = f => Array.from({ length: 29 }, (_, i) => f(i))
const MOVE_FOR = 6000 // milliseconds of movement each time the wrist comes up
let made = []
let moving = null
let stopper = null
let paused = false
let steps = {}
let climb = [] // the pictures that follow the steps
let closed = false // the watch has put the face away: change nothing any more
let clock = null
let minute = null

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
const gone = w => {
  try {
    if (w) hmUI.deleteWidget(w)
  } catch (e) {
    console.log('not taken away: ' + e)
  }
}
const climber = (o, n) => climb.push([add(hmUI.widget.IMG, { x: o.x, y: o.y, src: `${o.dir}/${n}.png`, show_level: o.show }), o])
const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })

// how far up: 0 at Camp 1, @LEVELS at the top
const level = () => {
  try {
    const n = Number(steps.current)
    return n > 0 ? Math.min(@LEVELS, Math.floor((n / GOAL) * @LEVELS + 1e-6)) : 0
  } catch (e) {
    return 0
  }
}

// what decides the picture: the sun's height, the season, the Moon, the date
const look = t => {
  const d = daysOf(t)
  const tilt = Math.sin(((d - 79.8) / 365.2422) * 2 * Math.PI) * 23.44
  const sun = sunAt(d)
  const age = moonAge(d)
  const full = (1 - Math.cos(age * 2 * Math.PI)) / 2
  const list = PICS[tilt < -11.7 ? 0 : tilt > 11.7 ? 2 : 1][sun.rising ? 0 : 1]
  const pic = sun.high < NIGHT ? @MOONS + (full < 0.25 ? 0 : full < 0.7 ? 1 : 2) : list.reduce((a, b) => (Math.abs(b[0] - sun.high) < Math.abs(a[0] - sun.high) ? b : a))[1]
  const v = { pic, up: sun.high > 0, phase: Math.round(age * @PHASES) % @PHASES, month: t.month, day: t.day }
  v.key = Object.values(v).join()
  v.x = DATE[t.month - 1][(new Date(Date.UTC(t.year, t.month - 1, t.day)).getUTCDay() + 6) % 7]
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
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })
  const up = level()
  climb = []

  // l: n the normal screen, d the always-on one: the same things in the same places
  const face = (show, l) => {
    const num = (type, x, y, font, more) => {
      if (hmUI.data_type[type] === undefined) return
      return add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: show, ...more })
    }
    const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })

    // the sky, the time in it, and the mountain in front of the time
    if (l === 'n') img(show, 0, 0, `sky/${v.pic}.png`)
    const left = hmUI.align.LEFT
    const seconds = { second_startX: @SX, second_startY: @SY, second_array: seq('sec', 10), second_zero: 1, second_space: 0, second_follow: 0, second_align: left }
    add(hmUI.widget.IMG_TIME, { hour_startX: @HX, hour_startY: @TY, hour_array: seq(`hour_${l}`, 10), hour_zero: 1, hour_space: 0, hour_align: left, minute_startX: @MX, minute_startY: @TY, minute_array: seq(`min_${l}`, 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: left, ...(l === 'n' ? seconds : {}), show_level: show })
    img(show, 0, @TOP, l === 'n' ? `mountain/${v.pic}.png` : 'ridge.png')
    climber({ x: @RX, y: @RY, dir: `route_${l}`, show }, up)
    climber({ x: 158, y: 308, dir: `high_${l}`, show }, up)

    // the same weather with the sun by day and tonight's Moon after dark, whichever of the two the watch names
    const icon = i => {
      const day = { 26: 0, 27: 1, 28: 3 }[i]
      const night = { 0: 26, 1: 27, 3: 28, 26: 26, 27: 27, 28: 28 }[i]
      if (v.up) return `weather_${l}/${day === undefined ? i : day}.png`
      return night ? `moon_${l}/${v.phase}_${night}.png` : `weather_${l}/${i}.png`
    }
    add(hmUI.widget.IMG_LEVEL, { x: 195, y: 9, image_array: every(i => icon(i)), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: show })
    num('WEATHER_CURRENT', 239, 18, 'n23', unit(`n23_${l}/deg.png`))
    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x: v.x[0], y: 44, week_en: week, week_tc: week, week_sc: week, show_level: show })
    const days = seq(`n23_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: v.x[1], day_startY: 44, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: left, day_is_character: false, show_level: show })
    const months = seq(`month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: v.x[2], month_startY: 44, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: left, month_is_character: true, show_level: show })

    img(show, 113, 384, `sign_${l}/heart.png`)
    num('HEART', 144, 386, 'n23')
    img(show, 187, 384, `sign_${l}/boot.png`)
    num('STEP', 214, 386, 'n23')
    add(hmUI.widget.IMG_LEVEL, { x: 285, y: 384, image_array: seq(`bottle_${l}`, 12), image_length: 12, type: hmUI.data_type.BATTERY, show_level: show })
    num('BATTERY', 313, 386, 'n23', unit(`n23_${l}/pct.png`))
    if (l === 'n') {
      img(show, 157, 415, `sign_${l}/${v.up ? 'set' : 'rise'}.png`)
      num(v.up ? 'SUN_SET' : 'SUN_RISE', 184, 417, 'n20', { dot_image: `n20_${l}/colon.png`, padding: true })
      img(show, 245, 415, `sign_${l}/drop.png`)
      num('SPO2', 271, 417, 'n20', unit(`n20_${l}/pct.png`))
    }
  }

  face(N, 'n')
  // the wind on the summit
  moving = add(hmUI.widget.IMG_ANIM, { x: @AX, y: @AY, anim_path: 'move', anim_prefix: 'f', anim_ext: 'png', anim_fps: @FPS, anim_size: @SIZE, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: N })
  face(A, 'd')

  // a touch opens the watch's own page
  const tap = (type, x, y, w, h) => {
    if (hmUI.widget.IMG_CLICK === undefined || hmUI.data_type[type] === undefined) return
    add(hmUI.widget.IMG_CLICK, { x, y, w, h, src: 'none.png', type: hmUI.data_type[type], show_level: N })
  }
  tap('WEATHER_CURRENT', 185, 4, 100, 40)
  tap('HEART', 108, 380, 72, 34)
  tap('STEP', 184, 380, 94, 34)
  tap('SPO2', 243, 414, 80, 32)
  return up
}

WatchFace({
  onInit() {},

  build() {
    closed = false
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    try {
      steps = hmSensor.createSensor(hmSensor.id.STEP)
    } catch (e) {
      console.log('no steps: ' + e)
    }
    let last = look(read(time))
    let at = draw(last)
    start()

    const redraw = v => {
      last = { key: '' } // if the drawing fails, the next look at the watch tries again
      moving = null // another picture: take the old one away and draw the new one
      const old = made
      made = []
      old.forEach(gone)
      paused = false
      at = draw(v)
      last = v
      start()
    }
    // a hundred steps more: only the climber and the height are put in again
    const walk = () => {
      const n = level()
      if (n === at) return
      const old = climb
      climb = []
      old.forEach(([w]) => {
        made = made.filter(x => x !== w)
        gone(w)
      })
      old.forEach(([, o]) => climber(o, n))
      at = n
    }
    // Only by the minute and when the wrist comes up. Never on a step: that call can come while the watch changes from the dim
    // screen to the normal one, the likely reason for the black screen of 1.0.0.
    const update = () => {
      if (closed) return
      try {
        const v = look(read(time))
        if (v.key === last.key) walk()
        else redraw(v)
      } catch (e) {
        console.log('picture not changed: ' + e)
      }
    }
    minute = () => update()
    clock = time
    try {
      time.addEventListener(time.event.MINUTEEND, minute)
      hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {
        resume_call() {
          if (closed) return
          update()
          start()
        }
      })
    } catch (e) {
      console.log('no updates: ' + e)
    }
  },

  onDestroy() {
    closed = true
    try {
      if (stopper) timer.stopTimer(stopper)
      if (clock && clock.removeEventListener) clock.removeEventListener(clock.event.MINUTEEND, minute)
    } catch (e) {
      console.log('' + e)
    }
  }
})
