// driver/gpio.h tiruan (simulator web).
#pragma once
#include "../esp_err.h"
typedef int gpio_num_t;
inline esp_err_t gpio_pullup_en(gpio_num_t) { return ESP_OK; }
// level pin encoder tidak disimulasikan (hanya dipakai uji kabel "enc pin" di robot): selalu HIGH seperti pull-up
inline int gpio_get_level(gpio_num_t) { return 1; }
