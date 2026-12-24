// Neon Line. Made by tools/make_faces.py: change the layout there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    return hmUI.createWidget(type, options)
  } catch (e) {
    console.log('item left out: ' + e)
  }
}

WatchFace({
  onInit() {},

  build() {
    add(hmUI.widget.IMG, { x: 0, y: 0, src: 'bg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 126, hour_startY: 82, hour_array: seq('hour_normal', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 250, minute_startY: 240, minute_array: seq('minute_normal', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 180, y: 46, image_array: seq('battery_normal', 10), image_length: 10, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 226, y: 44, type: hmUI.data_type.BATTERY, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/pct.png', unit_tc: 'small_normal/pct.png', unit_en: 'small_normal/pct.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 358, y: 118, image_array: seq('weather_normal', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 362, y: 172, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/deg.png', unit_tc: 'small_normal/deg.png', unit_en: 'small_normal/deg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 200, y: 240, src: 'line_normal.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 72, y: 246, src: 'icons/normal_shoe.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 107, y: 247, type: hmUI.data_type.STEP, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 78, y: 286, src: 'icons/normal_flame.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 113, y: 287, type: hmUI.data_type.CAL, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 92, y: 326, src: 'icons/normal_heart.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 127, y: 327, type: hmUI.data_type.HEART, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_WEEK, { x: 302, y: 334, week_en: seq('week_normal', 7), week_tc: seq('week_normal', 7), week_sc: seq('week_normal', 7), show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { day_startX: 252, day_startY: 334, day_sc_array: seq('day_normal', 10), day_tc_array: seq('day_normal', 10), day_en_array: seq('day_normal', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 118, y: 382, src: 'icons/normal_sunrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 151, y: 384, type: hmUI.data_type.SUN_RISE, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 246, y: 382, src: 'icons/normal_moonrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 279, y: 384, type: hmUI.data_type.SUN_SET, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 0, y: 0, src: 'frame.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 126, hour_startY: 82, hour_array: seq('hour_aod', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 250, minute_startY: 240, minute_array: seq('minute_aod', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 180, y: 46, image_array: seq('battery_aod', 10), image_length: 10, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 226, y: 44, type: hmUI.data_type.BATTERY, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/pct.png', unit_tc: 'small_aod/pct.png', unit_en: 'small_aod/pct.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 358, y: 118, image_array: seq('weather_aod', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 362, y: 172, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/deg.png', unit_tc: 'small_aod/deg.png', unit_en: 'small_aod/deg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 200, y: 240, src: 'line_aod.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 72, y: 246, src: 'icons/aod_shoe.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 107, y: 247, type: hmUI.data_type.STEP, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 78, y: 286, src: 'icons/aod_flame.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 113, y: 287, type: hmUI.data_type.CAL, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 92, y: 326, src: 'icons/aod_heart.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 127, y: 327, type: hmUI.data_type.HEART, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_WEEK, { x: 302, y: 334, week_en: seq('week_aod', 7), week_tc: seq('week_aod', 7), week_sc: seq('week_aod', 7), show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { day_startX: 252, day_startY: 334, day_sc_array: seq('day_aod', 10), day_tc_array: seq('day_aod', 10), day_en_array: seq('day_aod', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 118, y: 382, src: 'icons/aod_sunrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 151, y: 384, type: hmUI.data_type.SUN_RISE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 246, y: 382, src: 'icons/aod_moonrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 279, y: 384, type: hmUI.data_type.SUN_SET, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
  },

  onDestroy() {}
})
