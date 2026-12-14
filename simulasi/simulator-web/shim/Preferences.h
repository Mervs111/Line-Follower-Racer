// Preferences.h tiruan (simulator web): NVS diganti tabel kecil di memori.
#pragma once
#include <stddef.h>
#include <stdint.h>

class Preferences {
 public:
  bool begin(const char* ns, bool readOnly = false);
  void end() { open_ = false; }
  size_t putBytes(const char* key, const void* value, size_t len);
  size_t getBytes(const char* key, void* buf, size_t maxLen);
  size_t getBytesLength(const char* key);

 private:
  char ns_[16] = "";
  bool open_ = false;
  bool ro_ = false;
};
