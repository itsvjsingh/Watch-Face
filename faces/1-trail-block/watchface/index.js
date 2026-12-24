// Trail Block. Made by tools/make_faces.py: change the layout there, not here.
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
    add(hmUI.widget.IMG_LEVEL, { x: 0, y: 0, image_array: seq('ring', 10), image_length: 10, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 82, hour_startY: 160, hour_array: seq('hour', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 291, minute_startY: 180, minute_array: seq('minute', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, am_x: 194, am_y: 122, am_sc_path: 'am.png', am_en_path: 'am.png', pm_x: 194, pm_y: 122, pm_sc_path: 'pm.png', pm_en_path: 'pm.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { day_startX: 278, day_startY: 58, day_sc_array: seq('day', 10), day_tc_array: seq('day', 10), day_en_array: seq('day', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_WEEK, { x: 290, y: 108, week_en: seq('week', 7), week_tc: seq('week', 7), week_sc: seq('week', 7), show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 289, y: 306, src: 'icons/normal_shoe.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 323, y: 306, type: hmUI.data_type.STEP, font_array: seq('small', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small/none.png', negative_image: 'small/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 283, y: 344, src: 'icons/normal_flame.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 317, y: 344, type: hmUI.data_type.CAL, font_array: seq('small', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small/none.png', negative_image: 'small/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 276, y: 382, src: 'icons/normal_heart.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 310, y: 382, type: hmUI.data_type.HEART, font_array: seq('small', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small/none.png', negative_image: 'small/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 112, y: 62, image_array: seq('weather_normal', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 168, y: 78, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('dark', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'dark/none.png', negative_image: 'dark/neg.png', unit_sc: 'dark/deg.png', unit_tc: 'dark/deg.png', unit_en: 'dark/deg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 84, y: 300, src: 'icons/normal_sunrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 117, y: 302, type: hmUI.data_type.SUN_RISE, font_array: seq('dark', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'dark/none.png', negative_image: 'dark/neg.png', dot_image: 'dark/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 104, y: 336, src: 'icons/normal_moonrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 137, y: 338, type: hmUI.data_type.SUN_SET, font_array: seq('dark', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'dark/none.png', negative_image: 'dark/neg.png', dot_image: 'dark/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 122, y: 377, src: 'icons/normal_bolt.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 150, y: 378, type: hmUI.data_type.BATTERY, font_array: seq('dark', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'dark/none.png', negative_image: 'dark/neg.png', unit_sc: 'dark/pct.png', unit_tc: 'dark/pct.png', unit_en: 'dark/pct.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 82, hour_startY: 160, hour_array: seq('hour_aod', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 291, minute_startY: 180, minute_array: seq('minute_aod', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { day_startX: 278, day_startY: 58, day_sc_array: seq('day_aod', 10), day_tc_array: seq('day_aod', 10), day_en_array: seq('day_aod', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_WEEK, { x: 290, y: 108, week_en: seq('week_aod', 7), week_tc: seq('week_aod', 7), week_sc: seq('week_aod', 7), show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 0, y: 0, src: 'lines_aod.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 289, y: 306, src: 'icons/aod_shoe.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 323, y: 308, type: hmUI.data_type.STEP, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 283, y: 344, src: 'icons/aod_flame.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 317, y: 346, type: hmUI.data_type.CAL, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 276, y: 382, src: 'icons/aod_heart.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 310, y: 384, type: hmUI.data_type.HEART, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 112, y: 62, image_array: seq('weather_aod', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 168, y: 78, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/deg.png', unit_tc: 'small_aod/deg.png', unit_en: 'small_aod/deg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 84, y: 300, src: 'icons/aod_sunrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 117, y: 302, type: hmUI.data_type.SUN_RISE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 104, y: 336, src: 'icons/aod_moonrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 137, y: 338, type: hmUI.data_type.SUN_SET, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 122, y: 377, src: 'icons/aod_bolt.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 150, y: 378, type: hmUI.data_type.BATTERY, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/pct.png', unit_tc: 'small_aod/pct.png', unit_en: 'small_aod/pct.png', show_level: hmUI.show_level.ONAL_AOD })
  },

  onDestroy() {}
})
