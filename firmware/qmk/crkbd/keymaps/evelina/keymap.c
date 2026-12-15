// Evelina 4.0 — ergonomic Ukrainian layout for Corne (crkbd), 3x6 + 3 thumbs.
// https://github.com/vasyl-tihai/eva-keyboard-layout-ua
//
// Layer _UA sends ЙЦУКЕН host keycodes: keep the OS on the Ukrainian layout.
// Language switch: LANG_UA = Ctrl+0 + layer _UA, LANG_EN = Ctrl+1 + layer _EN.
// Bind Ctrl+0 / Ctrl+1 to the input languages in your OS (or change the macros).

#include QMK_KEYBOARD_H

enum layers { _UA, _EN, _NUM, _SYS };

enum custom_keycodes {
    LANG_UA = SAFE_RANGE,
    LANG_EN,
};

// Ukrainian letters by the ЙЦУКЕН key that produces them
#define U_J    KC_Q     // й
#define U_TS   KC_W     // ц
#define U_U    KC_E     // у
#define U_K    KC_R     // к
#define U_E    KC_T     // е
#define U_N    KC_Y     // н
#define U_G    KC_U     // г
#define U_SH   KC_I     // ш
#define U_SHCH KC_O     // щ
#define U_Z    KC_P     // з
#define U_KH   KC_LBRC  // х
#define U_YI   KC_RBRC  // ї
#define U_F    KC_A     // ф
#define U_I    KC_S     // і
#define U_V    KC_D     // в
#define U_A    KC_F     // а
#define U_P    KC_G     // п
#define U_R    KC_H     // р
#define U_O    KC_J     // о
#define U_L    KC_K     // л
#define U_D    KC_L     // д
#define U_ZH   KC_SCLN  // ж
#define U_YE   KC_QUOT  // є
#define U_YA   KC_Z     // я
#define U_CH   KC_X     // ч
#define U_S    KC_C     // с
#define U_M    KC_V     // м
#define U_Y    KC_B     // и
#define U_T    KC_N     // т
#define U_SOFT KC_M     // ь
#define U_B    KC_COMM  // б
#define U_YU   KC_DOT   // ю
#define U_DOT  KC_SLSH    // .
#define U_COMM S(KC_SLSH) // ,

#define ALT_ESC LALT_T(KC_ESC)
#define CTL_TAB LCTL_T(KC_TAB)

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    // Evelina 4.0 (Ukrainian)
    [_UA] = LAYOUT_split_3x6_3(
        ALT_ESC, U_YA,    U_K,     U_P,     U_G,     U_Z,          U_TS,    U_L,     U_U,     U_I,     U_SHCH,  U_YI,
        U_YE,    U_Y,     U_V,     U_T,     U_S,     U_M,          U_KH,    U_N,     U_O,     U_A,     U_E,     U_YU,
        CTL_TAB, U_ZH,    U_J,     U_D,     U_B,     U_CH,         U_SH,    U_R,     U_COMM,  U_DOT,   U_SOFT,  U_F,
                                   TO(_SYS), KC_SPC, KC_LSFT,      KC_ENT,  KC_BSPC, KC_DEL
    ),
    // Canary (English)
    [_EN] = LAYOUT_split_3x6_3(
        ALT_ESC, KC_W,    KC_L,    KC_Y,    KC_P,    KC_K,         KC_Z,    KC_F,    KC_O,    KC_U,    KC_QUOT, KC_LBRC,
        KC_TAB,  KC_C,    KC_R,    KC_S,    KC_T,    KC_B,         KC_M,    KC_N,    KC_E,    KC_I,    KC_A,    KC_RBRC,
        KC_LCTL, KC_Q,    KC_J,    KC_V,    KC_D,    KC_G,         KC_X,    KC_H,    KC_COMM, KC_DOT,  KC_SLSH, KC_BSLS,
                                   TO(_SYS), KC_SPC, KC_LSFT,      KC_ENT,  KC_BSPC, KC_DEL
    ),
    // Digits and symbols under the left hand (hold У+І on the right hand to reach it)
    [_NUM] = LAYOUT_split_3x6_3(
        KC_5,    KC_4,    KC_3,    KC_2,    KC_1,    KC_EQL,       _______, _______, _______, _______, _______, _______,
        KC_0,    KC_9,    KC_8,    KC_7,    KC_6,    KC_MINS,      _______, _______, _______, _______, _______, _______,
        KC_LSFT, S(KC_0), KC_PEQL, S(KC_2), KC_BSLS, KC_GRV,       _______, _______, _______, _______, _______, _______,
                                   TO(_SYS), KC_SPC, KC_LSFT,      KC_ENT,  _______, _______
    ),
    // Service layer: pick a layer / language
    [_SYS] = LAYOUT_split_3x6_3(
        QK_BOOT, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,      XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, QK_BOOT,
        XXXXXXX, XXXXXXX, TO(_NUM), LANG_EN, LANG_UA, XXXXXXX,     XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,
        XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,      XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,
                                   XXXXXXX, KC_SPC,  XXXXXXX,      KC_ENT,  XXXXXXX, XXXXXXX
    ),
};

// ---------------------------------------------------------------------------
// Combos (two neighbouring keys pressed together), Ukrainian layer only.
// Outputs are host keycodes of the Ukrainian layout: S(KC_6) is ":" and so on.
// ---------------------------------------------------------------------------
enum combos {
    CB_LPRN, CB_RPRN, CB_APOS, CB_QUES, CB_EXLM, CB_GHE, CB_COLN, CB_DASH, CB_DQUO, CB_SCLN,
    CB_SLSH, CB_PERC, CB_NUMERO, CB_NUM,
};

const uint16_t PROGMEM cb_lprn[]   = {U_YA, U_K, COMBO_END};   // я+к  (
const uint16_t PROGMEM cb_rprn[]   = {U_P, U_G, COMBO_END};    // п+г  )
const uint16_t PROGMEM cb_apos[]   = {U_Y, U_V, COMBO_END};    // и+в  '
const uint16_t PROGMEM cb_ques[]   = {U_T, U_S, COMBO_END};    // т+с  ?
const uint16_t PROGMEM cb_exlm[]   = {U_D, U_B, COMBO_END};    // д+б  !
const uint16_t PROGMEM cb_ghe[]    = {U_G, U_Z, COMBO_END};    // г+з  ґ
const uint16_t PROGMEM cb_coln[]   = {U_L, U_U, COMBO_END};    // л+у  :
const uint16_t PROGMEM cb_dash[]   = {U_N, U_O, COMBO_END};    // н+о  -
const uint16_t PROGMEM cb_dquo[]   = {U_A, U_E, COMBO_END};    // а+е  "
const uint16_t PROGMEM cb_scln[]   = {U_I, U_SHCH, COMBO_END}; // і+щ  ;
const uint16_t PROGMEM cb_slsh[]   = {U_K, U_P, COMBO_END};    // к+п  /
const uint16_t PROGMEM cb_perc[]   = {U_J, U_B, COMBO_END};    // й+б  %
const uint16_t PROGMEM cb_numero[] = {U_K, U_G, COMBO_END};    // к+г  №
const uint16_t PROGMEM cb_num[]    = {U_U, U_I, COMBO_END};    // у+і  hold = digits layer

combo_t key_combos[] = {
    [CB_LPRN]   = COMBO(cb_lprn, S(KC_9)),
    [CB_RPRN]   = COMBO(cb_rprn, S(KC_0)),
    [CB_APOS]   = COMBO(cb_apos, KC_GRV),
    [CB_QUES]   = COMBO(cb_ques, S(KC_7)),
    [CB_EXLM]   = COMBO(cb_exlm, S(KC_1)),
    [CB_GHE]    = COMBO(cb_ghe, KC_NUBS),
    [CB_COLN]   = COMBO(cb_coln, S(KC_6)),
    [CB_DASH]   = COMBO(cb_dash, KC_MINS),
    [CB_DQUO]   = COMBO(cb_dquo, S(KC_2)),
    [CB_SCLN]   = COMBO(cb_scln, S(KC_4)),
    [CB_SLSH]   = COMBO(cb_slsh, S(KC_BSLS)),
    [CB_PERC]   = COMBO(cb_perc, S(KC_5)),
    [CB_NUMERO] = COMBO(cb_numero, S(KC_3)),
    [CB_NUM]    = COMBO(cb_num, MO(_NUM)),
};

bool combo_should_trigger(uint16_t combo_index, combo_t *combo, uint16_t keycode, keyrecord_t *record) {
    return get_highest_layer(layer_state | default_layer_state) == _UA;
}

bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    if (!record->event.pressed) {
        return true;
    }
    switch (keycode) {
        case LANG_UA:
            tap_code16(C(KC_0));
            layer_move(_UA);
            return false;
        case LANG_EN:
            tap_code16(C(KC_1));
            layer_move(_EN);
            return false;
    }
    return true;
}
