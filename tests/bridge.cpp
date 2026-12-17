#include "../firmware/nano_uart_bridge/Bridge.h"
#include <algorithm>
#include <cassert>
#include <vector>

using Bytes = std::vector<uint8_t>;

struct Port {
  Bytes input, output;
  unsigned pos = 0, attempts = 0;
  bool open = true;

  bool connected() const { return open; }
  int read() { return pos == input.size() ? -1 : input[pos++]; }

  // Alternate partial USB transfers with busy periods.
  void send_nb(uint8_t* data, uint32_t size, uint32_t* sent) {
    *sent = (++attempts % 5 == 0) ? std::min(size, 19u) : 0;
    output.insert(output.end(), data, data + *sent);
  }

  unsigned write(uint8_t byte) {
    if (++attempts % 7 == 0) return 0;
    output.push_back(byte);
    return 1;
  }
};

int main() {
  Bridge bridge;
  Port usb, uart;
  // Exercise multiple wraps and different binary patterns simultaneously.
  for (unsigned i = 0; i < 16385; ++i) {
    usb.input.push_back(i);
    uart.input.push_back(255 - (i * 73 % 256));
  }
  for (unsigned i = 0; i < 10000; ++i) bridge.poll(usb, uart);
  assert(usb.output == uart.input);
  assert(uart.output == usb.input);

  // Close in the middle of a burst. Reopening must not replay queued data.
  usb.input.insert(usb.input.end(), 100, 42);
  uart.input.insert(uart.input.end(), 100, 43);
  bridge.poll(usb, uart);
  usb.open = false;
  bridge.poll(usb, uart);
  usb.open = true;
  usb.output.clear();
  uart.output.clear();
  usb.input.push_back(0);
  uart.input.push_back(255);
  for (unsigned i = 0; i < 50; ++i) bridge.poll(usb, uart);
  assert(usb.output == Bytes{255});
  assert(uart.output == Bytes{0});
}
