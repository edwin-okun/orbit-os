#pragma once

#include <stdint.h>

class Bridge {
  // One queue per direction. Only loop() touches these queues.
  struct Queue {
    static constexpr uint32_t capacity = 2048;
    uint8_t bytes[capacity];
    uint32_t head = 0;
    uint32_t count = 0;

    template<class Port>
    void collect(Port& source) {
      // Take at most one full-speed USB packet per poll for fairness.
      for (unsigned i = 0; i < 64 && count < capacity; ++i) {
        const int value = source.read();
        if (value < 0) break;
        bytes[(head + count) % capacity] = static_cast<uint8_t>(value);
        ++count;
      }
    }

    void consume(uint32_t sent) {
      head = (head + sent) % capacity;
      count -= sent;
    }
  };

  Queue toUsb, toUart;

public:
  template<class Usb, class Uart>
  void poll(Usb& usb, Uart& uart) {
    if (!usb.connected()) {
      // Drop queued data and drain the core's receive buffers while idle.
      toUsb.consume(toUsb.count);
      toUart.consume(toUart.count);
      for (unsigned i = 0; i < 64 && usb.read() >= 0; ++i) {}
      for (unsigned i = 0; i < 64 && uart.read() >= 0; ++i) {}
      return;
    }

    toUart.collect(usb);
    toUsb.collect(uart);
    if (toUsb.count) {
      const uint32_t space = Queue::capacity - toUsb.head;
      const uint32_t contiguous = toUsb.count < space ? toUsb.count : space;
      uint32_t sent = 0;
      usb.send_nb(toUsb.bytes + toUsb.head, contiguous, &sent);
      toUsb.consume(sent);
    }

    // The core's bulk UART write reports the requested length even on a
    // short write. Use single-byte writes and bound blocking time per poll.
    for (unsigned i = 0; i < 8 && toUart.count; ++i) {
      if (uart.write(toUart.bytes[toUart.head]) != 1) break;
      toUart.consume(1);
    }
  }
};
