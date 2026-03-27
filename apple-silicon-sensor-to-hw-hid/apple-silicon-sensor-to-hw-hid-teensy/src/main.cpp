#include <Arduino.h>

// Tracked absolute position (used for abs command)
int curX = 960;
int curY = 540;

// HID mouse move is capped at -127..127 per report, so chunk large moves
void moveRelative(int dx, int dy) {
  while (dx != 0 || dy != 0) {
    int stepX = constrain(dx, -127, 127);
    int stepY = constrain(dy, -127, 127);
    Mouse.move(stepX, -stepY);
    dx -= stepX;
    dy -= stepY;
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd.startsWith("diff ")) {
      // diff <dx> <dy>  — relative move
      int sp = cmd.indexOf(' ', 5);
      if (sp > 0) {
        int dx = cmd.substring(5, sp).toInt();
        int dy = cmd.substring(sp + 1).toInt();
        moveRelative(dx, dy);
        curX += dx;
        curY += dy;
        digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN)); // blink on command
      }
    } else if (cmd.startsWith("abs ")) {
      // abs <x> <y>  — absolute position
      int sp = cmd.indexOf(' ', 4);
      if (sp > 0) {
        int ax = cmd.substring(4, sp).toInt();
        int ay = cmd.substring(sp + 1).toInt();
        moveRelative(ax - curX, ay - curY);
        curX = ax;
        curY = ay;
        digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN)); // blink on command
      }
    } else if (cmd == "click") {
      // click  — left click at current position
      Mouse.click(MOUSE_LEFT);
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
    } else if (cmd.startsWith("scroll ")) {
      // scroll <lines>  — positive = up, negative = down
      int lines = cmd.substring(7).toInt();
      Mouse.scroll(lines);
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
    }
  }
}
