// driver/pcnt.h tiruan (API PCNT lama, core 2.x) untuk simulator web: hitungan diambil dari putaran roda simulasi.
#pragma once
#include <stdint.h>

#include "../esp_err.h"

typedef enum { PCNT_UNIT_0 = 0, PCNT_UNIT_1 = 1 } pcnt_unit_t;
typedef enum { PCNT_CHANNEL_0 = 0, PCNT_CHANNEL_1 = 1 } pcnt_channel_t;
typedef enum { PCNT_COUNT_DIS = 0, PCNT_COUNT_INC = 1, PCNT_COUNT_DEC = 2 } pcnt_count_mode_t;
typedef enum { PCNT_MODE_KEEP = 0, PCNT_MODE_REVERSE = 1, PCNT_MODE_DISABLE = 2 } pcnt_ctrl_mode_t;
typedef struct {
  int pulse_gpio_num;
  int ctrl_gpio_num;
  pcnt_ctrl_mode_t lctrl_mode;
  pcnt_ctrl_mode_t hctrl_mode;
  pcnt_count_mode_t pos_mode;
  pcnt_count_mode_t neg_mode;
  int16_t counter_h_lim;
  int16_t counter_l_lim;
  pcnt_unit_t unit;
  pcnt_channel_t channel;
} pcnt_config_t;

esp_err_t pcnt_unit_config(const pcnt_config_t* c);
esp_err_t pcnt_set_filter_value(pcnt_unit_t u, uint16_t v);
esp_err_t pcnt_filter_enable(pcnt_unit_t u);
esp_err_t pcnt_counter_pause(pcnt_unit_t u);
esp_err_t pcnt_counter_resume(pcnt_unit_t u);
esp_err_t pcnt_counter_clear(pcnt_unit_t u);
esp_err_t pcnt_get_counter_value(pcnt_unit_t u, int16_t* v);
