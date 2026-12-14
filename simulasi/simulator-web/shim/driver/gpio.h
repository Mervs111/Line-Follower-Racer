// driver/gpio.h tiruan (simulator web).
#pragma once
#include "../esp_err.h"
typedef int gpio_num_t;
inline esp_err_t gpio_pullup_en(gpio_num_t) { return ESP_OK; }
