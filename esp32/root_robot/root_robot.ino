#include <Arduino.h>
#include "BluetoothSerial.h"

#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>
#include <DHT.h>
#include <ESP32Servo.h>


// ============================================================
// BLUETOOTH
// ============================================================

BluetoothSerial SerialBT;


// ============================================================
// TFT 1.8" ST7735 128x160
// ============================================================

#define TFT_CS    5
#define TFT_DC    2
#define TFT_RST   4
#define TFT_MOSI  23
#define TFT_SCLK  18

Adafruit_ST7735 tft(
  TFT_CS,
  TFT_DC,
  TFT_MOSI,
  TFT_SCLK,
  TFT_RST
);


// ============================================================
// DHT11
// ============================================================

#define DHT_PIN  19
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);


// ============================================================
// TOUCH SENSOR TTP223
// ============================================================

#define TOUCH_PIN 21

bool lastTouchState = false;


// ============================================================
// MQ-2 GAS SENSOR
// ============================================================

#define MQ2_PIN 34

#define GAS_SAFE_LIMIT 4500


// ============================================================
// HC-SR04
// ============================================================

#define TRIG_PIN 13
#define ECHO_PIN 14


// ============================================================
// SERVOS
// ============================================================

#define SERVO_FL 27
#define SERVO_FR 33
#define SERVO_RL 25
#define SERVO_RR 26

Servo servoFL;
Servo servoFR;
Servo servoRL;
Servo servoRR;


// ============================================================
// SERVO CENTER
// ============================================================

const int CENTER_FL = 90;
const int CENTER_FR = 90;
const int CENTER_RL = 90;
const int CENTER_RR = 90;


// ============================================================
// SENSOR TIMER
// ============================================================

unsigned long lastSensorUpdate = 0;

// KEEP SAME
const unsigned long SENSOR_INTERVAL = 10000;


// ============================================================
// MOTION TIMER
// ============================================================

unsigned long lastMotionTime = 0;

// KEEP SAME
const unsigned long MOTION_INTERVAL = 500;

int motionStep = 0;


// ============================================================
// MOTION ENUM
// ============================================================

enum Motion
{
  MOTION_STOP,
  MOTION_FORWARD,
  MOTION_BACKWARD,
  MOTION_LEFT,
  MOTION_RIGHT,
  MOTION_SIT,
  MOTION_UP,
  MOTION_DOWN,
  MOTION_DANCE,
  MOTION_SHAKE,
  MOTION_HI
};


Motion currentMotion = MOTION_STOP;


// ============================================================
// CLEAR TFT
// ============================================================

void clearFace()
{
  tft.fillScreen(ST77XX_BLACK);
}


// ============================================================
// CENTER SERVOS
// ============================================================

void centerServos()
{
  servoFL.write(CENTER_FL);
  servoFR.write(CENTER_FR);
  servoRL.write(CENTER_RL);
  servoRR.write(CENTER_RR);
}


// ============================================================
// NORMAL FACE
// ============================================================

void drawNormalFace()
{
  clearFace();

  // LEFT EYE
  tft.fillCircle(
    42,
    55,
    15,
    ST77XX_WHITE
  );

  tft.fillCircle(
    42,
    55,
    7,
    ST77XX_BLACK
  );


  // RIGHT EYE
  tft.fillCircle(
    118,
    55,
    15,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    7,
    ST77XX_BLACK
  );


  // MOUTH
  tft.drawLine(
    68,
    95,
    80,
    100,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    100,
    92,
    95,
    ST77XX_WHITE
  );
}


// ============================================================
// HAPPY FACE
// ============================================================

void drawHappyFace()
{
  clearFace();

  // HAPPY LEFT EYE
  tft.drawLine(
    27,
    58,
    42,
    48,
    ST77XX_WHITE
  );

  tft.drawLine(
    42,
    48,
    57,
    58,
    ST77XX_WHITE
  );


  // HAPPY RIGHT EYE
  tft.drawLine(
    103,
    58,
    118,
    48,
    ST77XX_WHITE
  );

  tft.drawLine(
    118,
    48,
    133,
    58,
    ST77XX_WHITE
  );


  // BIG SMILE
  tft.drawLine(
    62,
    88,
    70,
    98,
    ST77XX_WHITE
  );

  tft.drawLine(
    70,
    98,
    80,
    102,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    102,
    90,
    98,
    ST77XX_WHITE
  );

  tft.drawLine(
    90,
    98,
    98,
    88,
    ST77XX_WHITE
  );


  // TEETH
  tft.drawLine(
    70,
    96,
    90,
    96,
    ST77XX_WHITE
  );


  tft.setCursor(
    50,
    120
  );

  tft.setTextColor(
    ST77XX_WHITE
  );

  tft.setTextSize(1);

  tft.print(
    "HAPPY!"
  );
}


// ============================================================
// CUTE FACE
// ============================================================

void drawCuteFace()
{
  clearFace();

  // BIG LEFT EYE
  tft.fillCircle(
    42,
    55,
    18,
    ST77XX_WHITE
  );

  tft.fillCircle(
    42,
    55,
    8,
    ST77XX_BLACK
  );


  // BIG RIGHT EYE
  tft.fillCircle(
    118,
    55,
    18,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    8,
    ST77XX_BLACK
  );


  // BLUSH
  tft.drawCircle(
    25,
    82,
    7,
    ST77XX_RED
  );

  tft.drawCircle(
    135,
    82,
    7,
    ST77XX_RED
  );


  // CUTE MOUTH
  tft.drawLine(
    72,
    92,
    80,
    97,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    97,
    88,
    92,
    ST77XX_WHITE
  );
}


// ============================================================
// SURPRISED FACE
// ============================================================

void drawSurprisedFace()
{
  clearFace();

  // EYES
  tft.fillCircle(
    42,
    55,
    17,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    17,
    ST77XX_WHITE
  );


  tft.fillCircle(
    42,
    55,
    7,
    ST77XX_BLACK
  );

  tft.fillCircle(
    118,
    55,
    7,
    ST77XX_BLACK
  );


  // OPEN MOUTH
  tft.drawCircle(
    80,
    95,
    12,
    ST77XX_WHITE
  );


  tft.setCursor(
    48,
    120
  );

  tft.setTextColor(
    ST77XX_YELLOW
  );

  tft.setTextSize(1);

  tft.print(
    "WOW!"
  );
}


// ============================================================
// WINK FACE
// ============================================================

void drawWinkFace()
{
  clearFace();

  // OPEN LEFT EYE
  tft.fillCircle(
    42,
    55,
    15,
    ST77XX_WHITE
  );

  tft.fillCircle(
    42,
    55,
    7,
    ST77XX_BLACK
  );


  // CLOSED RIGHT EYE
  tft.drawLine(
    103,
    55,
    133,
    55,
    ST77XX_WHITE
  );

  tft.drawLine(
    106,
    59,
    130,
    59,
    ST77XX_WHITE
  );


  // SMILE
  tft.drawLine(
    67,
    88,
    74,
    94,
    ST77XX_WHITE
  );

  tft.drawLine(
    74,
    94,
    80,
    96,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    96,
    86,
    94,
    ST77XX_WHITE
  );

  tft.drawLine(
    86,
    94,
    93,
    88,
    ST77XX_WHITE
  );
}


// ============================================================
// EXCITED FACE
// ============================================================

void drawExcitedFace()
{
  clearFace();

  // BIG EYES
  tft.fillCircle(
    42,
    55,
    18,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    18,
    ST77XX_WHITE
  );


  tft.fillCircle(
    42,
    55,
    8,
    ST77XX_BLACK
  );

  tft.fillCircle(
    118,
    55,
    8,
    ST77XX_BLACK
  );


  // MOUTH
  tft.drawLine(
    60,
    88,
    68,
    98,
    ST77XX_WHITE
  );

  tft.drawLine(
    68,
    98,
    80,
    103,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    103,
    92,
    98,
    ST77XX_WHITE
  );

  tft.drawLine(
    92,
    98,
    100,
    88,
    ST77XX_WHITE
  );


  // EXCITEMENT MARKS
  tft.drawLine(
    18,
    30,
    28,
    20,
    ST77XX_YELLOW
  );

  tft.drawLine(
    142,
    20,
    132,
    30,
    ST77XX_YELLOW
  );


  tft.setCursor(
    48,
    120
  );

  tft.setTextColor(
    ST77XX_YELLOW
  );

  tft.setTextSize(1);

  tft.print(
    "YAY!"
  );
}


// ============================================================
// SLEEPY FACE
// ============================================================

void drawSleepyFace()
{
  clearFace();

  // CLOSED EYES
  tft.drawLine(
    25,
    60,
    55,
    60,
    ST77XX_WHITE
  );

  tft.drawLine(
    105,
    60,
    135,
    60,
    ST77XX_WHITE
  );


  // SMALL MOUTH
  tft.drawLine(
    70,
    90,
    90,
    90,
    ST77XX_WHITE
  );


  tft.setCursor(
    60,
    115
  );

  tft.setTextColor(
    ST77XX_WHITE
  );

  tft.setTextSize(1);

  tft.print(
    "Zzz..."
  );
}


// ============================================================
// FUNNY FACE
// ============================================================

void drawFunnyFace()
{
  clearFace();

  // EYES
  tft.fillCircle(
    42,
    55,
    17,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    17,
    ST77XX_WHITE
  );


  tft.fillCircle(
    42,
    55,
    6,
    ST77XX_BLACK
  );

  tft.fillCircle(
    118,
    55,
    6,
    ST77XX_BLACK
  );


  // FUNNY MOUTH
  tft.drawLine(
    65,
    90,
    95,
    90,
    ST77XX_WHITE
  );

  tft.drawLine(
    70,
    96,
    90,
    96,
    ST77XX_WHITE
  );


  tft.setCursor(
    48,
    120
  );

  tft.setTextColor(
    ST77XX_YELLOW
  );

  tft.setTextSize(1);

  tft.print(
    "LOL!"
  );
}


// ============================================================
// SAD FACE
// ============================================================

void drawSadFace()
{
  clearFace();

  // SAD EYES
  tft.fillCircle(
    42,
    55,
    14,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    55,
    14,
    ST77XX_WHITE
  );


  tft.fillCircle(
    42,
    60,
    6,
    ST77XX_BLACK
  );

  tft.fillCircle(
    118,
    60,
    6,
    ST77XX_BLACK
  );


  // SAD MOUTH
  tft.drawLine(
    65,
    100,
    75,
    94,
    ST77XX_WHITE
  );

  tft.drawLine(
    75,
    94,
    85,
    94,
    ST77XX_WHITE
  );

  tft.drawLine(
    85,
    94,
    95,
    100,
    ST77XX_WHITE
  );


  tft.setCursor(
    55,
    120
  );

  tft.setTextColor(
    ST77XX_WHITE
  );

  tft.setTextSize(1);

  tft.print(
    ":("
  );
}


// ============================================================
// ANGRY FACE
// ============================================================

void drawAngryFace()
{
  clearFace();

  // ANGRY EYEBROWS
  tft.drawLine(
    25,
    40,
    55,
    50,
    ST77XX_RED
  );

  tft.drawLine(
    105,
    50,
    135,
    40,
    ST77XX_RED
  );


  // EYES
  tft.fillCircle(
    42,
    60,
    12,
    ST77XX_WHITE
  );

  tft.fillCircle(
    118,
    60,
    12,
    ST77XX_WHITE
  );


  tft.fillCircle(
    42,
    60,
    6,
    ST77XX_RED
  );

  tft.fillCircle(
    118,
    60,
    6,
    ST77XX_RED
  );


  // ANGRY MOUTH
  tft.drawLine(
    65,
    95,
    95,
    95,
    ST77XX_RED
  );


  tft.setCursor(
    50,
    120
  );

  tft.setTextColor(
    ST77XX_RED
  );

  tft.setTextSize(1);

  tft.print(
    "GRRR!"
  );
}


// ============================================================
// BLINK
// ============================================================

void blinkEyes()
{
  clearFace();

  // CLOSED EYES
  tft.drawLine(
    25,
    60,
    55,
    60,
    ST77XX_WHITE
  );

  tft.drawLine(
    105,
    60,
    135,
    60,
    ST77XX_WHITE
  );


  // SMALL SMILE
  tft.drawLine(
    72,
    92,
    80,
    97,
    ST77XX_WHITE
  );

  tft.drawLine(
    80,
    97,
    88,
    92,
    ST77XX_WHITE
  );


  delay(180);


  // RESTORE CURRENT EXPRESSION
  switch (currentMotion)
  {
    case MOTION_FORWARD:
      drawHappyFace();
      break;

    case MOTION_BACKWARD:
      drawSurprisedFace();
      break;

    case MOTION_LEFT:
    case MOTION_RIGHT:
      drawWinkFace();
      break;

    case MOTION_SIT:
      drawCuteFace();
      break;

    case MOTION_UP:
      drawExcitedFace();
      break;

    case MOTION_DOWN:
      drawSleepyFace();
      break;

    case MOTION_DANCE:
      drawHappyFace();
      break;

    case MOTION_SHAKE:
      drawFunnyFace();
      break;

    case MOTION_HI:
      drawCuteFace();
      break;

    default:
      drawNormalFace();
      break;
  }
}


// ============================================================
// MOTION EXPRESSION
// ============================================================

void expressionForMotion(Motion motion)
{
  switch (motion)
  {
    case MOTION_STOP:
      drawNormalFace();
      break;

    case MOTION_FORWARD:
      drawHappyFace();
      break;

    case MOTION_BACKWARD:
      drawSurprisedFace();
      break;

    case MOTION_LEFT:
      drawWinkFace();
      break;

    case MOTION_RIGHT:
      drawWinkFace();
      break;

    case MOTION_SIT:
      drawCuteFace();
      break;

    case MOTION_UP:
      drawExcitedFace();
      break;

    case MOTION_DOWN:
      drawSleepyFace();
      break;

    case MOTION_DANCE:
      drawHappyFace();
      break;

    case MOTION_SHAKE:
      drawFunnyFace();
      break;

    case MOTION_HI:
      drawCuteFace();
      break;
  }
}


// ============================================================
// FORWARD
// CHANGED: PHYSICAL DIRECTION REVERSED
// ============================================================
// ============================================================
// FORWARD
// ============================================================

void motionForward()
{
  if (motionStep == 0)
  {
    servoFL.write(115);
    servoFR.write(65);

    servoRL.write(65);
    servoRR.write(115);
  }
  else
  {
    servoFL.write(65);
    servoFR.write(115);

    servoRL.write(115);
    servoRR.write(65);
  }

  motionStep = !motionStep;
}


// ============================================================
// BACKWARD
// ============================================================

void motionBackward()
{
  if (motionStep == 0)
  {
    servoFL.write(65);
    servoFR.write(115);

    servoRL.write(115);
    servoRR.write(65);
  }
  else
  {
    servoFL.write(115);
    servoFR.write(65);

    servoRL.write(65);
    servoRR.write(115);
  }

  motionStep = !motionStep;
}


// ============================================================
// LEFT
// ============================================================

void motionLeft()
{
  servoFL.write(65);
  servoFR.write(65);

  servoRL.write(115);
  servoRR.write(115);
}


// ============================================================
// RIGHT
// ============================================================

void motionRight()
{
  servoFL.write(115);
  servoFR.write(115);

  servoRL.write(65);
  servoRR.write(65);
}


// ============================================================
// SIT
// ============================================================

void motionSit()
{
  servoFL.write(80);
  servoFR.write(100);

  servoRL.write(20);
  servoRR.write(160);
}


// ============================================================
// UP
// ============================================================

void motionUp()
{
  centerServos();
}


// ============================================================
// STRETCH
// ============================================================

void motionDown()
{
  servoFL.write(15);
  servoFR.write(165);

  servoRL.write(165);
  servoRR.write(15);
}


// ============================================================
// DANCE
// ============================================================

void motionDance()
{
  if (motionStep == 0)
  {
    // Cute pose 1
    servoFL.write(55);
    servoFR.write(125);

    servoRL.write(55);
    servoRR.write(125);
  }
  else
  {
    // Cute pose 2
    servoFL.write(125);
    servoFR.write(55);

    servoRL.write(125);
    servoRR.write(55);
  }

  motionStep = !motionStep;
}


// ============================================================
// SHAKE
// ============================================================

void motionShake()
{
  if (motionStep == 0)
  {
    servoFL.write(75);
    servoFR.write(105);

    servoRL.write(105);
    servoRR.write(75);
  }
  else
  {
    servoFL.write(105);
    servoFR.write(105);

    servoRL.write(75);
    servoRR.write(75);
  }

  motionStep = !motionStep;
}


// ============================================================
// HI
// ============================================================

void motionHi()
{
  if (motionStep == 0)
  {
  // Stable body position
  servoFL.write(0);

  // Raise front-right leg
  servoFR.write(90);

  // Keep rear legs moderately raised
  servoRL.write(55);
  servoRR.write(110);
  }
  else
  {
     servoFL.write(15);

  // Raise front-right leg
  servoFR.write(90);

  // Keep rear legs moderately raised
  servoRL.write(55);
  servoRR.write(110);
  }
}
// ============================================================
// RUN CURRENT MOTION
// ============================================================

void runMotion()
{
  if (
    currentMotion == MOTION_STOP
  )
  {
    return;
  }


  if (
    millis() - lastMotionTime
    < MOTION_INTERVAL
  )
  {
    return;
  }


  lastMotionTime =
    millis();


  switch (currentMotion)
  {
    case MOTION_FORWARD:
      motionForward();
      break;

    case MOTION_BACKWARD:
      motionBackward();
      break;

    case MOTION_LEFT:
      motionLeft();
      break;

    case MOTION_RIGHT:
      motionRight();
      break;

    case MOTION_SIT:
      motionSit();
      break;

    case MOTION_UP:
      motionUp();
      break;

    case MOTION_DOWN:
      motionDown();
      break;

    case MOTION_DANCE:
      motionDance();
      break;

    case MOTION_SHAKE:
      motionShake();
      break;

    case MOTION_HI:
      motionHi();
      break;

    default:
      break;
  }
}


// ============================================================
// SET MOTION
// ============================================================

void setMotion(
  Motion newMotion
)
{
  currentMotion =
    newMotion;

  motionStep =
    0;

  lastMotionTime =
    0;


  expressionForMotion(
    newMotion
  );


  Serial.print(
    "MOTION CHANGED: "
  );

  Serial.println(
    (int)newMotion
  );


  SerialBT.println(
    "OK"
  );
}


// ============================================================
// SHOW SENSORS
// UNCHANGED
// ============================================================

void showSensors()
{
  float temperature =
    dht.readTemperature();

  float humidity =
    dht.readHumidity();

  int gas =
    analogRead(
      MQ2_PIN
    );


  // ==========================================================
  // SERIAL MONITOR
  // ==========================================================

  Serial.println();

  Serial.println(
    "=============================="
  );

  Serial.println(
    "       SENSOR UPDATE"
  );

  Serial.println(
    "=============================="
  );


  // TEMPERATURE
  if (
    isnan(temperature)
  )
  {
    Serial.println(
      "Temperature: ERROR"
    );
  }
  else
  {
    Serial.print(
      "Temperature: "
    );

    Serial.print(
      temperature,
      1
    );

    Serial.println(
      " C"
    );
  }


  // HUMIDITY
  if (
    isnan(humidity)
  )
  {
    Serial.println(
      "Humidity: ERROR"
    );
  }
  else
  {
    Serial.print(
      "Humidity: "
    );

    Serial.print(
      humidity,
      0
    );

    Serial.println(
      " %"
    );
  }


  // GAS
  Serial.print(
    "Gas: "
  );

  Serial.println(
    gas
  );


  // GAS STATUS
  if (
    gas < GAS_SAFE_LIMIT
  )
  {
    Serial.println(
      "Gas Status: SAFE"
    );
  }
  else
  {
    Serial.println(
      "Gas Status: ALERT"
    );
  }


  Serial.println(
    "=============================="
  );


  // ==========================================================
  // TFT SENSOR SCREEN
  // ==========================================================

  clearFace();


  // TEMPERATURE
  tft.setTextColor(
    ST77XX_YELLOW
  );

  tft.setTextSize(2);

  tft.setCursor(
    8,
    5
  );

  tft.print(
    "TEMP"
  );

  tft.setCursor(
    8,
    28
  );


  if (
    isnan(temperature)
  )
  {
    tft.print(
      "ERROR"
    );
  }
  else
  {
    tft.print(
      temperature,
      1
    );

    tft.print(
      " C"
    );
  }


  // HUMIDITY
  tft.setTextColor(
    ST77XX_CYAN
  );

  tft.setTextSize(2);

  tft.setCursor(
    8,
    58
  );

  tft.print(
    "HUM"
  );

  tft.setCursor(
    8,
    80
  );


  if (
    isnan(humidity)
  )
  {
    tft.print(
      "ERROR"
    );
  }
  else
  {
    tft.print(
      humidity,
      0
    );

    tft.print(
      "%"
    );
  }


  // GAS
  tft.setTextColor(
    ST77XX_WHITE
  );

  tft.setTextSize(2);

  tft.setCursor(
    8,
    108
  );

  tft.print(
    "GAS "
  );

  tft.print(
    gas
  );


  // SAFE / ALERT
  tft.setTextSize(1);


  if (
    gas < GAS_SAFE_LIMIT
  )
  {
    tft.setTextColor(
      ST77XX_GREEN
    );

    tft.setCursor(
      105,
      112
    );

    tft.print(
      "SAFE"
    );
  }
  else
  {
    tft.setTextColor(
      ST77XX_RED
    );

    tft.setCursor(
      105,
      112
    );

    tft.print(
      "ALERT"
    );
  }


  // ==========================================================
  // BLUETOOTH SENSOR DATA
  // ==========================================================

  SerialBT.print(
    "TEMP:"
  );


  if (
    isnan(temperature)
  )
  {
    SerialBT.print(
      "ERROR"
    );
  }
  else
  {
    SerialBT.print(
      temperature,
      1
    );
  }


  SerialBT.print(
    ",HUMIDITY:"
  );


  if (
    isnan(humidity)
  )
  {
    SerialBT.print(
      "ERROR"
    );
  }
  else
  {
    SerialBT.print(
      humidity,
      0
    );
  }


  SerialBT.print(
    ",GAS:"
  );

  SerialBT.print(
    gas
  );


  SerialBT.print(
    ",STATUS:"
  );


  if (
    gas < GAS_SAFE_LIMIT
  )
  {
    SerialBT.println(
      "SAFE"
    );
  }
  else
  {
    SerialBT.println(
      "ALERT"
    );
  }


  // KEEP ORIGINAL DELAY
  delay(1500);


  // RESTORE CURRENT EXPRESSION
  expressionForMotion(
    currentMotion
  );
}


// ============================================================
// TOUCH SENSOR
// UNCHANGED
// ============================================================

void checkTouch()
{
  bool touched =
    digitalRead(
      TOUCH_PIN
    );


  if (
    touched &&
    !lastTouchState
  )
  {
    Serial.println(
      "TOUCH DETECTED"
    );


    blinkEyes();


    SerialBT.println(
      "BLINK"
    );
  }


  lastTouchState =
    touched;
}


// ============================================================
// PROCESS BLUETOOTH COMMAND
// ============================================================

void processCommand(
  String cmd
)
{
  cmd.trim();

  cmd.toUpperCase();


  if (
    cmd.length() == 0
  )
  {
    return;
  }


  Serial.print(
    "BT RX: ["
  );

  Serial.print(
    cmd
  );

  Serial.println(
    "]"
  );


  // ==========================================================
  // PING
  // ==========================================================

  if (
    cmd == "PING"
  )
  {
    SerialBT.println(
      "PONG"
    );

    Serial.println(
      "BT TX: PONG"
    );

    return;
  }


  // ==========================================================
  // FORWARD
  // ==========================================================

  if (
    cmd == "F" ||
    cmd == "FORWARD"
  )
  {
    setMotion(
      MOTION_FORWARD
    );
  }


  // ==========================================================
  // BACKWARD
  // ==========================================================

  else if (
    cmd == "B" ||
    cmd == "BACKWARD"
  )
  {
    setMotion(
      MOTION_BACKWARD
    );
  }


  // ==========================================================
  // LEFT
  // ==========================================================

  else if (
    cmd == "L" ||
    cmd == "LEFT"
  )
  {
    setMotion(
      MOTION_LEFT
    );
  }


  // ==========================================================
  // RIGHT
  // ==========================================================

  else if (
    cmd == "R" ||
    cmd == "RIGHT"
  )
  {
    setMotion(
      MOTION_RIGHT
    );
  }


  // ==========================================================
  // STOP
  // ==========================================================

  else if (
    cmd == "S" ||
    cmd == "STOP"
  )
  {
    currentMotion =
      MOTION_STOP;


    centerServos();


    drawNormalFace();


    Serial.println(
      "ROBOT STOPPED"
    );


    SerialBT.println(
      "STOPPED"
    );
  }


  // ==========================================================
  // SIT
  // ==========================================================

  else if (
    cmd == "SIT"
  )
  {
    setMotion(
      MOTION_SIT
    );
  }


  // ==========================================================
  // UP / STAND
  // ==========================================================

  else if (
    cmd == "UP" ||
    cmd == "STAND"
  )
  {
    setMotion(
      MOTION_UP
    );
  }


  // ==========================================================
  // STRETCH
  // ==========================================================

  else if (
    cmd == "DOWN"
  )
  {
    setMotion(
      MOTION_DOWN
    );
  }


  // ==========================================================
  // DANCE
  // ==========================================================

  else if (
    cmd == "DANCE"
  )
  {
    setMotion(
      MOTION_DANCE
    );
  }


  // ==========================================================
  // SHAKE
  // ==========================================================

  else if (
    cmd == "SHAKE"
  )
  {
    setMotion(
      MOTION_SHAKE
    );
  }


  // ==========================================================
  // HI
  // NEW COMMAND
  // ==========================================================

  else if (
    cmd == "HI" ||
    cmd == "HELLO" ||
    cmd == "WAVE"
  )
  {
    setMotion(
      MOTION_HI
    );
  }


  // ==========================================================
  // TEMPERATURE
  // ==========================================================

  else if (
    cmd == "TEMP" ||
    cmd == "TEMPERATURE"
  )
  {
    showSensors();

    SerialBT.println(
      "TEMP_UPDATED"
    );
  }


  // ==========================================================
  // HUMIDITY
  // ==========================================================

  else if (
    cmd == "HUMIDITY" ||
    cmd == "MOISTURE"
  )
  {
    float humidity =
      dht.readHumidity();


    Serial.print(
      "Humidity: "
    );


    if (
      isnan(humidity)
    )
    {
      Serial.println(
        "ERROR"
      );
    }
    else
    {
      Serial.print(
        humidity
      );

      Serial.println(
        " %"
      );
    }


    SerialBT.println(
      "HUMIDITY_UPDATED"
    );
  }


  // ==========================================================
  // GAS
  // ==========================================================

  else if (
    cmd == "GAS" ||
    cmd == "SMOKE"
  )
  {
    int gas =
      analogRead(
        MQ2_PIN
      );


    Serial.print(
      "Gas: "
    );

    Serial.println(
      gas
    );


    if (
      gas < GAS_SAFE_LIMIT
    )
    {
      Serial.println(
        "Gas Status: SAFE"
      );
    }
    else
    {
      Serial.println(
        "Gas Status: ALERT"
      );
    }


    SerialBT.println(
      "GAS_UPDATED"
    );
  }


  // ==========================================================
  // SENSOR / STATUS
  // ==========================================================

  else if (
    cmd == "SENSOR" ||
    cmd == "SENSORS" ||
    cmd == "STATUS"
  )
  {
    showSensors();

    SerialBT.println(
      "SENSORS_UPDATED"
    );
  }


  // ==========================================================
  // UNKNOWN
  // ==========================================================

  else
  {
    Serial.print(
      "UNKNOWN COMMAND: "
    );

    Serial.println(
      cmd
    );


    SerialBT.println(
      "UNKNOWN"
    );
  }
}


// ============================================================
// SETUP
// ============================================================

void setup()
{
  // ==========================================================
  // SERIAL
  // ==========================================================

  Serial.begin(
    115200
  );

  delay(500);


  // ==========================================================
  // BLUETOOTH
  // ==========================================================

  SerialBT.begin(
    "ESP32-CONTROLLER"
  );


  // ==========================================================
  // TFT
  // ==========================================================

  tft.initR(
    INITR_BLACKTAB
  );

  tft.setRotation(
    1
  );

  tft.fillScreen(
    ST77XX_BLACK
  );


  // ==========================================================
  // DHT
  // ==========================================================

  dht.begin();


  // ==========================================================
  // TOUCH
  // ==========================================================

  pinMode(
    TOUCH_PIN,
    INPUT
  );


  // ==========================================================
  // MQ2
  // ==========================================================

  pinMode(
    MQ2_PIN,
    INPUT
  );


  // ==========================================================
  // HC-SR04
  // ==========================================================

  pinMode(
    TRIG_PIN,
    OUTPUT
  );

  pinMode(
    ECHO_PIN,
    INPUT
  );


  // ==========================================================
  // SERVOS
  // ==========================================================

  servoFL.setPeriodHertz(
    50
  );

  servoFR.setPeriodHertz(
    50
  );

  servoRL.setPeriodHertz(
    50
  );

  servoRR.setPeriodHertz(
    50
  );


  servoFL.attach(
    SERVO_FL,
    500,
    2500
  );

  servoFR.attach(
    SERVO_FR,
    500,
    2500
  );

  servoRL.attach(
    SERVO_RL,
    500,
    2500
  );

  servoRR.attach(
    SERVO_RR,
    500,
    2500
  );


  centerServos();


  // ==========================================================
  // START FACE
  // KEEP ORIGINAL
  // ==========================================================

  drawCuteFace();


  // ==========================================================
  // STARTUP SERIAL
  // ==========================================================

  Serial.println();

  Serial.println(
    "================================"
  );

  Serial.println(
    "       ROOT ROBOT ONLINE"
  );

  Serial.println(
    "================================"
  );


  Serial.println(
    "Bluetooth: ESP32-CONTROLLER"
  );

  Serial.println(
    "TFT: OK"
  );

  Serial.println(
    "DHT11: OK"
  );

  Serial.println(
    "Touch: GPIO21"
  );

  Serial.println(
    "MQ-2: GPIO34"
  );

  Serial.println(
    "Servos: OK"
  );


  Serial.println(
    "--------------------------------"
  );


  Serial.println(
    "VOICE COMMANDS:"
  );

  Serial.println(
    "FORWARD"
  );

  Serial.println(
    "BACKWARD"
  );

  Serial.println(
    "LEFT"
  );

  Serial.println(
    "RIGHT"
  );

  Serial.println(
    "STOP"
  );

  Serial.println(
    "SIT"
  );

  Serial.println(
    "UP"
  );

  Serial.println(
    "STRETCH"
  );

  Serial.println(
    "DANCE"
  );

  Serial.println(
    "SHAKE"
  );

  Serial.println(
    "HI"
  );

  Serial.println(
    "TEMP"
  );

  Serial.println(
    "HUMIDITY"
  );

  Serial.println(
    "GAS"
  );

  Serial.println(
    "STATUS"
  );


  Serial.println(
    "--------------------------------"
  );


  Serial.println(
    "SENSOR SCREEN: EVERY 10 SECONDS"
  );

  Serial.println(
    "GAS < 4500 = SAFE"
  );

  Serial.println(
    "GAS >= 4500 = ALERT"
  );


  Serial.println(
    "--------------------------------"
  );


  SerialBT.println(
    "ESP32-CONTROLLER READY"
  );
}


// ============================================================
// LOOP
// ============================================================

void loop()
{
  // ==========================================================
  // BLUETOOTH
  // ==========================================================

  if (
    SerialBT.available()
  )
  {
    String cmd =
      SerialBT.readStringUntil(
        '\n'
      );


    processCommand(
      cmd
    );
  }


  // ==========================================================
  // TOUCH
  // ==========================================================

  checkTouch();


  // ==========================================================
  // MOTION
  // ==========================================================

  runMotion();


  // ==========================================================
  // AUTOMATIC SENSOR UPDATE
  // KEEP ORIGINAL 10 SECOND TIMING
  // ==========================================================

  if (
    millis() - lastSensorUpdate
    >= SENSOR_INTERVAL
  )
  {
    lastSensorUpdate =
      millis();


    showSensors();
  }
}
